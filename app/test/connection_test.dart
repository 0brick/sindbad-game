import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:sindbad/model.dart';
import 'package:sindbad/net/connection.dart';
import 'package:web_socket_channel/web_socket_channel.dart';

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
  /// Eine tote Leitung bestätigt auch das Schließen nie.
  @override
  Future<void> close([int? code, String? reason]) => Completer<void>().future;
  @override
  dynamic noSuchMethod(Invocation invocation) => null;
}

void main() {
  final view = (((jsonDecode(File('test/ansichten.json').readAsStringSync()) as Json)['views'] as Json).values.first) as Json;

  (Connection, List<_Wire>) dial() {
    final wires = <_Wire>[];
    final c = Connection.watch(Uri.parse('http://10.0.0.2:8080'), 'K7MP4XQT', connect: (_, _) => (wires..add(_Wire())).last);
    addTearDown(c.dispose);
    return (c, wires);
  }

  testWidgets('bleibt die Antwort auf eine Aktion aus, verbindet sich die App neu', (tester) async {
    final (c, wires) = dial();
    await tester.pump();
    wires.single.say(view);
    await tester.pump();
    expect(c.act({'type': 'rollMove'}), isTrue);
    expect(c.act({'type': 'rollMove'}), isFalse, reason: 'die erste wartet noch');
    await tester.pump(const Duration(seconds: 7));
    expect(wires, hasLength(1));
    await tester.pump(const Duration(seconds: 2));
    expect(wires, hasLength(2));
    expect((c.link, c.waiting), (Link.open, false));

    // Was die alte Leitung noch nachreicht, gilt nicht mehr
    var seen = 0;
    c.onSnapshot = (_) => seen++;
    wires.first.say(view);
    await tester.pump();
    expect(seen, 0);
    wires.last.say(view);
    await tester.pump();
    expect(seen, 1);
  });

  testWidgets('eine beantwortete Aktion trennt nichts', (tester) async {
    final (c, wires) = dial();
    await tester.pump();
    wires.single.say(view);
    await tester.pump();
    c.act({'type': 'rollMove'});
    wires.single.say({'type': 'rejected', 'id': '1', 'reason': 'stale'});
    await tester.pump(const Duration(minutes: 1));
    expect((wires.length, c.link), (1, Link.open));
  });
}
