import 'dart:convert';
import 'dart:io';

import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:sindbad/app.dart';
import 'package:sindbad/model.dart';
import 'package:sindbad/rules.dart';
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

  Future<void> show(WidgetTester tester, Json view, {required double width, double height = 420, double text = 1, bool dense = false, required void Function(Json) act, VoidCallback? onFold}) => tester.pumpWidget(
    App(
      state: app,
      child: MaterialApp(
        home: MediaQuery(
          data: MediaQueryData(textScaler: TextScaler.linear(text)),
          child: Scaffold(
            body: Align(
              alignment: Alignment.topLeft,
              child: switch (ActionPanel(Snapshot(view), plan: plan, from: Offset.zero, act: act, enabled: true, onFold: onFold)) {
                final panel when dense => Dense(width: width, height: height, child: panel),
                final panel => ConstrainedBox(constraints: BoxConstraints.loose(Size(width, height)), child: panel),
              },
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
    await tester.pumpAndSettle();
    expect(find.byType(RoundButton), findsNothing);
  });

  testWidgets('nach einem Kauf bleibt die Tafel stehen und behält die Auswahl', (tester) async {
    final view = views.values.firstWhere((v) => (v['options'] as List).any((o) => (o as Json)['type'] == 'buy' && (o['max'] as int) > 2));
    final buy = (view['options'] as List).cast<Json>().firstWhere((o) => o['type'] == 'buy' && (o['max'] as int) > 2), label = goodText[Good.values.byName(buy['good'] as String)]!.$2;
    Json after(int max) => {...view, 'version': (view['version'] as int) + 1, 'options': [for (final o in view['options'] as List) identical(o, buy) ? {...buy, 'max': max} : o]};
    final amount = find.byWidgetPredicate((w) => w is Amount && w.label == label);
    int chosen() => tester.widget<Amount>(amount.first).value;
    tester.view
      ..physicalSize = const Size(900, 2600)
      ..devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    await show(tester, view, width: 396, height: 2500, act: (_) {});
    final board = tester.element(find.byType(Panel)), max = buy['max'] as int;
    expect(chosen(), max);
    await tester.tap(find.byWidgetPredicate((w) => w is Press && w.label == '$label: weniger').first);
    await tester.pump();
    // Weniger als alles bleibt gewählt, solange es noch geht
    await show(tester, after(max + 1), width: 396, height: 2500, act: (_) {});
    expect(chosen(), max - 1);
    await show(tester, after(1), width: 396, height: 2500, act: (_) {});
    expect(chosen(), 1);
    // „Alles“ wächst mit
    await show(tester, after(2), width: 396, height: 2500, act: (_) {});
    expect(chosen(), 2);
    expect(tester.element(find.byType(Panel)), same(board));
  });

  testWidgets('am kleinen Handy steht jede Ware samt Knöpfen in einer Zeile', (tester) async {
    final view = views.values.firstWhere((v) => (v['options'] as List).any((o) => (o as Json)['type'] == 'sell') && !(v['options'] as List).any((o) => (o as Json)['type'] == 'deposit'));
    final sell = (view['options'] as List).cast<Json>().firstWhere((o) => o['type'] == 'sell');
    final full = {...view, 'options': [for (final o in view['options'] as List) identical(o, sell) ? {...sell, 'max': {for (final g in Good.values) g.name: 12}, 'prices': {for (final g in Good.values) g.name: 20000}} : o]};
    await show(tester, full, width: 295, height: 330, dense: true, act: (_) {});
    final rows = find.byType(Amount);
    expect(rows.evaluate().length, greaterThanOrEqualTo(Good.values.length));
    for (var i = 0; i < Good.values.length; i++) {
      expect(tester.getSize(rows.at(i)).height, lessThan(56), reason: tester.widget<Amount>(rows.at(i)).label);
    }
  });

  testWidgets('beim Umblenden nehmen nur die neuen Knöpfe Klicks an, und die Größe gleitet', (tester) async {
    final hits = <String>[];
    Widget page(String? name, double height) => App(
      state: app,
      child: MaterialApp(home: Align(alignment: Alignment.bottomCenter, child: Morph(child: name == null ? null : SizedBox(key: ValueKey(name), width: 300, height: height, child: GameButton(name, onPressed: () => hits.add(name)))))),
    );
    double height() => tester.getSize(find.byType(Morph)).height;
    await tester.pumpWidget(page('alt', 100));
    await tester.pumpAndSettle();
    await tester.pumpWidget(page('neu', 200));
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 140));
    expect(find.text('alt'), findsOneWidget);
    expect(height(), allOf(greaterThan(110), lessThan(190)));
    await tester.tapAt(tester.getCenter(find.byType(Morph)));
    expect(hits, ['neu']);
    await tester.pumpAndSettle();
    expect((find.text('alt').evaluate().length, height()), (0, 200));
    await tester.pumpWidget(page(null, 0));
    await tester.pumpAndSettle();
    expect(height(), 0);

    // „Weniger Bewegung“ wechselt sofort
    app.systemCalm = true;
    addTearDown(() => app.systemCalm = false);
    await tester.pumpWidget(page('alt', 100));
    await tester.pump();
    await tester.pumpWidget(page('neu', 200));
    expect((find.text('alt').evaluate().length, height()), (0, 200));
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
      // Kleines Handy im Querformat, einmal ganz und einmal unter der Würfelschale
      for (final height in const [330.0, 200.0]) {
        await show(tester, view, width: 295, height: height, dense: true, act: (_) {});
      }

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
