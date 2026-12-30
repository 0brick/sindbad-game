import 'dart:convert';
import 'dart:io';

import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:sindbad/app.dart';
import 'package:sindbad/model.dart';
import 'package:sindbad/texts.dart';
import 'package:sindbad/ui/kit.dart';
import 'package:sindbad/ui/panels.dart';
import 'package:sindbad/world/plan.dart';

/// Baut für jede Lage, die in echten Partien vorkommt, die Tafel des Spielers auf und drückt jeden Knopf.
/// `ansichten.json` stammt aus den Regeln des Servers: node tool/ansichten.ts > test/ansichten.json
void main() {
  final book = jsonDecode(File('test/ansichten.json').readAsStringSync()) as Json;
  final plan = Plan(book['plan'] as Json), views = (book['views'] as Json).map((k, v) => MapEntry(k, v as Json));
  final sent = <Json>[];
  late AppState app;

  setUpAll(() async {
    TestWidgetsFlutterBinding.ensureInitialized();
    SharedPreferences.setMockInitialValues({});
    app = await AppState.open();
    for (final (family, files) in [('Alegreya Sans', ['AlegreyaSans-Regular', 'AlegreyaSans-Medium', 'AlegreyaSans-Bold']), ('Aref Ruqaa', ['ArefRuqaa-Regular', 'ArefRuqaa-Bold'])]) {
      final loader = FontLoader(family);
      for (final f in files) {
        loader.addFont(rootBundle.load('assets/schriften/$f.ttf'));
      }
      await loader.load();
    }
  });

  Future<void> show(WidgetTester tester, Json view, {required double width, double height = 420, double text = 1, required void Function(Json) act, VoidCallback? onFold}) => tester.pumpWidget(
    App(
      state: app,
      child: MaterialApp(
        home: MediaQuery(
          data: MediaQueryData(textScaler: TextScaler.linear(text)),
          child: Scaffold(
            body: Align(
              alignment: Alignment.topLeft,
              child: ConstrainedBox(constraints: BoxConstraints.loose(Size(width, height)), child: ActionPanel(Snapshot(view), plan: plan, from: Offset.zero, act: act, enabled: true, onFold: onFold)),
            ),
          ),
        ),
      ),
    ),
  );

  testWidgets('Knöpfe gehen mit Eingabe- und Leertaste, auch mit der Belegung im Browser', (tester) async {
    var hits = 0;
    Widget page(Map<ShortcutActivator, Intent>? keys) => App(state: app, child: MaterialApp(shortcuts: keys, home: GameButton('Los', autofocus: true, onPressed: () => hits++)));
    await tester.pumpWidget(page(null));
    await tester.pump();
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
    await tester.sendKeyEvent(LogicalKeyboardKey.space);
    expect(hits, 2);
    await tester.pumpWidget(page(const {SingleActivator(LogicalKeyboardKey.enter): ButtonActivateIntent()}));
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
    expect(hits, 3);
  });

  testWidgets('die Tafel an der Gabelung lässt sich einklappen, auch mit der Tastatur', (tester) async {
    var folds = 0;
    // Schmal und mit großer Schrift muss der Knopf neben die Überschrift passen
    await show(tester, views['route']!, width: 308, text: 1.4, act: (_) {}, onFold: () => folds++);
    await tester.pump();
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
    await tester.tap(find.byType(RoundButton));
    expect(folds, 2);
    await show(tester, views['turn']!, width: 308, act: (_) {});
    expect(find.byType(RoundButton), findsNothing);
  });

  for (final MapEntry(key: name, value: view) in views.entries) {
    if ((view['options'] as List).isEmpty) continue;
    testWidgets('$name passt in schmale Fenster und bietet alles an', (tester) async {
      tester.view
        ..physicalSize = const Size(900, 2600)
        ..devicePixelRatio = 1;
      addTearDown(tester.view.reset);
      await show(tester, view, width: 308, text: 1.4, act: (_) {});
      await show(tester, view, width: 396, act: (_) {});

      final got = <Json>[];
      await show(tester, view, width: 396, height: 2500, act: got.add);
      final buttons = find.descendant(of: find.byType(ActionPanel), matching: find.byWidgetPredicate((w) => w is Press && w.onPressed != null));
      final all = find.descendant(of: find.byType(ActionPanel), matching: find.byWidgetPredicate((w) => w is Press && w.onPressed != null && (w.label ?? '').endsWith(': alles')));
      // Einmal so, wie die Tafel aufgeht, einmal mit vollen Mengen
      for (final fill in [false, if (all.evaluate().isNotEmpty) true]) {
        Future<void> fresh() async {
          await tester.pumpWidget(const SizedBox());
          await show(tester, view, width: 396, height: 2500, act: got.add);
          while (fill && all.evaluate().isNotEmpty) {
            await tester.tap(all.first);
            await tester.pump();
          }
        }

        await fresh();
        final count = buttons.evaluate().length;
        for (var i = 0; i < count; i++) {
          await fresh();
          await tester.tap(buttons.at(i));
          await tester.pump();
          if (find.text('Angebot machen').evaluate().isNotEmpty) {
            got.add({'type': 'offerTrade'});
            Navigator.of(tester.element(find.text('Angebot machen'))).pop();
            await tester.pumpAndSettle();
          }
        }
      }
      final offered = {for (final o in view['options'] as List) (o as Json)['type'] as String};
      // Gewürfelt wird mit der Hand, gezogen mit einer Handkarte
      expect(got.map((a) => a['type']).toSet().union({'rollMove', 'rollRisk', 'playMoveCard'}.intersection(offered)), offered);
      sent.addAll(got.where((a) => a.length > 1 || a['type'] != 'offerTrade'));
    });
  }

  test('der Server versteht jede Aktion', () async {
    final file = File('${Directory.systemTemp.createTempSync('sindbad').path}/aktionen.json')..writeAsStringSync(jsonEncode(sent));
    addTearDown(() => file.parent.deleteSync(recursive: true));
    final js = await Process.run('node', ['-e', "import('../backend/src/rules/actions.ts').then(async m => { for (const a of JSON.parse(require('fs').readFileSync('${file.path}'))) m.actionSchema.parse(a) })"]);
    expect(js.exitCode, 0, reason: '${js.stderr}');
    expect(sent.length, greaterThan(90));
  });

  test('jedes Ereignis hat einen Satz oder schweigt mit Absicht', () {
    final silent = <String>{};
    for (final MapEntry(key: name, value: e) in (book['events'] as Json).entries) {
      final text = eventText(e as Json, (seat) => 'Mara', (node) => plan.nodes[node]?.kind);
      if (text == null) {
        silent.add(name);
      } else {
        expect(text, isNot(contains('null')), reason: name);
        expect(text.trim(), isNotEmpty, reason: name);
      }
    }
    expect(silent.difference({'accepted', 'turn', 'started', 'prizeChosen'}), isEmpty);
  });
}
