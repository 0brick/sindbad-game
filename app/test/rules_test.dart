import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:sindbad/rules.dart';
import 'package:sindbad/texts.dart';

/// Vergleicht die Kartentabelle der App mit der des Servers, damit beide nie auseinanderlaufen.
void main() {
  test('Karten stimmen mit dem Server überein', () async {
    final js = await Process.run('node', ['-e', "import('../backend/src/rules/cards.ts').then(m => console.log(JSON.stringify(m.cards)))"]);
    expect(js.exitCode, 0, reason: '${js.stderr}');
    final theirs = jsonDecode(js.stdout as String) as List;
    expect(theirs, hasLength(cards.length));
    for (final (i, t) in theirs.indexed) {
      final c = cards[i];
      expect({'id': c.id, 'color': c.green ? 'green' : 'yellow', 'type': c.type.type, 'value': c.value, 'dove': c.dove}, t);
    }
  });

  test('jede Karte hat ein Bildrezept, und alle Bilder gibt es', () {
    final book = jsonDecode(File('assets/bilder/karten.json').readAsStringSync())['karten'] as Map;
    for (final c in cards) {
      final recipe = book[c.art] as Map;
      expect(File('assets/bilder/karten/felder/${recipe['feld']}.webp').existsSync(), isTrue, reason: c.art);
      for (final m in recipe['motive'] as List) {
        expect(File('assets/bilder/karten/motive/$m.webp').existsSync(), isTrue, reason: '$m');
      }
    }
  });

  test('Zahlen und Beute lesen sich deutsch', () {
    expect(number(1234567), '1.234.567');
    expect(number(0), '0');
    expect(hoardText({'money': 12000, 'goods': {'pearl': 3, 'diamond': 1}, 'trophies': ['giant']}), '12.000 Miskhals, 3 Perlen, 1 Diamant und 1 Trophäe');
    expect(hoardText({'money': 0}), 'nichts');
    expect(eventText({'type': 'bought', 'seat': 0, 'good': 'pearl', 'amount': 1, 'money': 4000}, (_) => 'Mara', (_) => null), 'Mara kauft 1 Perle für 4.000');
  });
}
