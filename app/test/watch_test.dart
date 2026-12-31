import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:sindbad/app.dart';
import 'package:sindbad/model.dart';
import 'package:sindbad/net/connection.dart';
import 'package:sindbad/ui/game_screen.dart';
import 'package:sindbad/ui/watch.dart';
import 'package:web_socket_channel/web_socket_channel.dart';

/// Leitung zum Server, die der Test in der Hand hat
class _Wire implements WebSocketChannel {
  final incoming = StreamController<dynamic>();
  @override
  Future<void> get ready async {}
  @override
  Stream<dynamic> get stream => incoming.stream;
  @override
  WebSocketSink get sink => _Sink();
  @override
  dynamic noSuchMethod(Invocation invocation) => null;

  void say(Json message) => incoming.add(jsonEncode(message));
}

class _Sink implements WebSocketSink {
  @override
  Future<void> close([int? code, String? reason]) async {}
  @override
  dynamic noSuchMethod(Invocation invocation) => null;
}

void main() {
  final views = ((jsonDecode(File('test/ansichten.json').readAsStringSync()) as Json)['views'] as Json).map((k, v) => MapEntry(k, v as Json));
  Json seen(Json view) => {...view, 'you': null, 'options': <Json>[], if (view['game'] != null) 'game': {...view['game'] as Json, 'hand': null}};
  late AppState app;

  setUpAll(() async {
    TestWidgetsFlutterBinding.ensureInitialized();
    SharedPreferences.setMockInitialValues({'zuschauercode': 'K7MP4XQT'});
    app = await AppState.open();
    for (final (family, file) in [('Alegreya Sans', 'AlegreyaSans-Bold'), ('Aref Ruqaa', 'ArefRuqaa-Bold')]) {
      await (FontLoader(family)..addFont(rootBundle.load('assets/schriften/$file.ttf'))).load();
    }
  });

  (Connection, List<(Uri, List<String>)>, List<_Wire>) dial(String base) {
    final calls = <(Uri, List<String>)>[], wires = <_Wire>[];
    final c = Connection.watch(Uri.parse(base), 'K7MP4XQT', connect: (uri, protocols) {
      calls.add((uri, protocols));
      return (wires..add(_Wire())).last;
    });
    addTearDown(c.dispose);
    return (c, calls, wires);
  }

  testWidgets('Zuschauen nennt den Code nur im Unterprotokoll und versteht jede Lage ohne eigenen Platz', (tester) async {
    final (c, calls, wires) = dial('https://spiel.example.org');
    await tester.pump();
    expect('${calls.single.$1}', 'wss://spiel.example.org/api/watch/ws');
    expect(calls.single.$2, ['sindbad', 'K7MP4XQT']);
    for (final MapEntry(key: name, value: view) in views.entries) {
      wires.single.say(seen(view));
      await tester.pump();
      expect((c.snapshot!.you, c.snapshot!.myDecision, c.snapshot!.version), (null, false, view['version']), reason: name);
    }
  });

  testWidgets('ein falscher Code beendet die Versuche, ein Netzausfall nicht', (tester) async {
    final (wrong, calls, wires) = dial('http://10.0.0.2:8080');
    await tester.pump();
    wires.single.say({'type': 'closed', 'reason': 'code_invalid'});
    await wires.single.incoming.close();
    await tester.pump(const Duration(minutes: 1));
    expect((wrong.link, wrong.endedBecause, calls.length), (Link.ended, 'code_invalid', 1));
    expect(watchFailure(wrong.endedBecause), contains('Zu diesem Code'));

    final (_, again, lines) = dial('http://10.0.0.2:8080');
    await tester.pump();
    lines.single.say(seen(views.values.first));
    await lines.single.incoming.close();
    await tester.pump(const Duration(seconds: 2));
    expect(again.length, 2);
  });

  testWidgets('nach dem Ende bleibt der Endstand stehen, auch wenn die Leitung abreißt', (tester) async {
    final (c, calls, wires) = dial('http://10.0.0.2:8080');
    await tester.pump();
    wires.single.say({...seen(views.values.first), 'status': 'finished'});
    await wires.single.incoming.close();
    await tester.pump(const Duration(minutes: 1));
    expect((c.link, calls.length), (Link.open, 1));
  });

  Future<void> show(WidgetTester tester, Widget child, Size size) async {
    tester.view
      ..physicalSize = size
      ..devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    await tester.pumpWidget(App(state: app, child: MaterialApp(home: Scaffold(body: Enlarged(child: child)))));
    await tester.pump();
  }

  testWidgets('auf dem Fernseher wächst alles, auf dem Handy bleibt die Größe', (tester) async {
    for (final (size, factor) in const [(Size(3840, 2160), 3.25), (Size(1920, 1080), 1.62), (Size(960, 540), .81), (Size(412, 850), 1.0)]) {
      expect(Enlarged.factor(size), closeTo(factor, .01), reason: '$size');
      await show(tester, const Align(alignment: Alignment.bottomRight, child: SizedBox.square(key: ValueKey('x'), dimension: 100)), size);
      final box = find.byKey(const ValueKey('x')), end = tester.getBottomRight(box);
      expect(end.dx - tester.getTopLeft(box).dx, closeTo(100 * factor, 1), reason: '$size');
      expect(end, within(distance: 1.0, from: size.bottomRight(Offset.zero)));
    }
  });

  testWidgets('Eingabe: merkt sich den Code, lehnt kurze ab und bleibt im Feld', (tester) async {
    await show(tester, WatchForm(app), const Size(1920, 1080));
    expect(tester.widget<EditableText>(find.byType(EditableText)).controller.text, 'K7MP-4XQT');
    await tester.enterText(find.byType(EditableText), 'k7m');
    await tester.testTextInput.receiveAction(TextInputAction.done);
    await tester.pump();
    expect(find.text('Der Code hat acht Zeichen.'), findsOneWidget);
    expect(tester.widget<EditableText>(find.byType(EditableText)).focusNode.hasFocus, isTrue);
  });

  testWidgets('fünf Spieler mit vollem Laderaum passen neben die Karte, der Endstand ganz ins Bild', (tester) async {
    final view = seen(views.values.firstWhere((v) => ((v['game'] as Json?)?['phase'] as Json?)?['seat'] != null)), game = view['game'] as Json, one = (game['players'] as List).first as Json;
    const colors = ['rot', 'blau', 'gelb', 'gruen', 'weiss'];
    final s = Snapshot({
      ...view,
      'seats': [for (final (i, c) in colors.indexed) {'seat': i, 'name': 'Bartholomäus der ${i}te', 'color': c, 'ready': true, 'connected': i != 2, 'released': false, 'removed': false}],
      'game': {...game, 'players': [for (var i = 0; i < 5; i++) {...one, 'seat': i, 'money': 888888, 'vault': 888888, 'cards': 12, 'goods': {'pearl': 12, 'diamond': 12, 'ivory': 12, 'ambergris': 12}, 'trophies': ['spider', 'giant'], 'skip': 0, 'dead': false, 'out': false}]},
    });
    await show(tester, Align(alignment: Alignment.bottomLeft, child: SizedBox(width: 250, child: Column(mainAxisSize: MainAxisSize.min, spacing: 7, children: [for (final x in s.seats) Plaque(s, x, road: true, connected: x.connected, onTap: () {})]))), const Size(1920, 1080));
    expect(tester.takeException(), isNull);
    // Darüber stehen noch die Knöpfe
    expect(tester.getTopLeft(find.byType(Plaque).first).dy, greaterThan(76 * 1.62));

    final end = {...view, 'seats': [for (final x in s.seats) {'seat': x.seat, 'name': x.name, 'color': x.color}], 'game': {...game, 'phase': {'type': 'over', 'seat': null, 'winner': 1}, 'players': [for (var i = 0; i < 5; i++) {...one, 'seat': i}]}}, over = Snapshot(end);
    await show(tester, Result(over, onClose: () {}, onLeave: () {}), const Size(1920, 1080));
    expect(find.text('Bartholomäus der 1te ist die Legende von Basra!'), findsOneWidget);
    expect(tester.getBottomLeft(find.text('Karte ansehen')).dy, lessThan(1080 - 40));
    // Wer am Handy mitspielt, sieht Rangliste und Knöpfe nebeneinander
    await show(tester, Result(Snapshot({...end, 'you': 1}), onClose: () {}, onLeave: () {}), const Size(667, 340));
    expect(tester.getBottomLeft(find.text('Karte ansehen')).dy, lessThan(340));
    expect(tester.getTopLeft(find.text('Karte ansehen')).dx, lessThan(tester.getTopLeft(find.text('1.')).dx));
  });
}
