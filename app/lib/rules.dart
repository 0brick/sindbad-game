/// Was die App über das Spiel wissen muss, um es zu zeigen. Entscheiden tut allein der Server.
library;

enum Good { pearl, diamond, ivory, ambergris }

const goal = 1000000, trophyValue = 250000;

/// Preise wie in backend/src/rules/board.ts, nur zur Anzeige. Im Hafen gelten die Preise aus den Aktionen des Servers.
const buyPrices = <String, Map<Good, int>>{
  'nhill': {Good.ivory: 2000},
  'ayr': {Good.ambergris: 4000},
  'souan': {Good.diamond: 5000},
  'bur': {Good.ivory: 4000, Good.ambergris: 8000, Good.diamond: 10000},
};
const basraPrices = <Good, int>{Good.pearl: 4000, Good.ivory: 8000, Good.ambergris: 16000, Good.diamond: 20000};

/// `green` und `yellow` sind Stückzahlen der ersten 90 Karten, `moreGreen` die Werte und `moreYellow` die Stückzahl der später ergänzten.
/// `need` ist der kleinste rettende Wurf.
class CardType {
  const CardType(this.type, this.green, this.yellow, this.title, this.text, {this.optional = false, this.need, this.moreGreen = const [], this.moreYellow = 0});
  final String type, title, text;
  final int green, yellow, moreYellow;
  final List<int> moreGreen;
  final bool optional;
  final int? need;
}

const _sonst = ' Fehlt dir die Ware, trifft es die Hälfte deiner wertvollsten oder ein Viertel deines Geldes.';

/// Reihenfolge und Stückzahlen wie in backend/src/rules/cards.ts, denn daraus entstehen die Kartennummern.
const cardTypes = <CardType>[
  CardType('1a', 4, 0, 'Fund', 'Du findest zwei Diamanten.'),
  CardType('1b', 4, 0, 'Fund', 'Du findest fünf Stück Elfenbein.'),
  CardType('1c', 3, 0, 'Fund', 'Du findest drei Stück Ambra am Strand.'),
  CardType('1d', 4, 0, 'Fund', 'Du findest zehn Perlen.'),
  CardType('1e', 3, 0, 'Fund', 'Du findest 50.000 Miskhals.'),
  CardType('2', 2, 0, 'Sturm', 'Der Sturm reißt dir alle Karten fort. Ein Wurf ab 2 oder ein Pärchen rettet sie.', need: 2),
  CardType('3', 2, 0, 'Falke', 'Ein Falke jagt deine Tauben. Du verlierst alle Taubenkarten.'),
  CardType('4', 2, 2, 'Rast', 'Du musst eine Runde aussetzen.'),
  CardType('5', 4, 1, 'Rückenwind', 'Du bist sofort noch einmal am Zug.'),
  CardType('6', 0, 2, 'Tauschhandel', 'Alle deine Perlen werden zu Diamanten, soweit der Vorrat reicht.'),
  CardType('7', 0, 2, 'Tauschhandel', 'Alle deine Diamanten werden zu Perlen, soweit der Vorrat reicht.'),
  CardType('8', 2, 0, 'Kurs voraus', 'Du holst die nächste Feluke vor dir ein.'),
  CardType('9', 2, 0, 'Kurs zurück', 'Du fährst zur nächsten Feluke hinter dir.'),
  CardType('10', 2, 0, 'Reise', 'Dein Kurs führt in die Höhle der Diebe.'),
  CardType('11', 2, 0, 'Reise', 'Dein Kurs führt in die Höhle der Piraten.'),
  CardType('12', 2, 0, 'Reise', 'Du reist nach Nhill und erhältst dort 20.000 Miskhals.'),
  CardType('13', 2, 0, 'Reise', 'Du reist nach Souan und erhältst dort 30.000 Miskhals.'),
  CardType('14a', 2, 0, 'Piratenüberfall', 'Piraten wollen deine Perlen und Diamanten. Ein Wurf ab 3 oder ein Pärchen ab 3 rettet sie.$_sonst', need: 3),
  CardType('14b', 2, 0, 'Piratenüberfall', 'Piraten wollen dein Ambra und Elfenbein. Ein Wurf ab 3 oder ein Pärchen ab 3 rettet sie.$_sonst', need: 3),
  CardType('15a', 0, 1, 'Missgeschick', 'Dein Elfenbein geht hier verloren.$_sonst'),
  CardType('15b', 0, 1, 'Missgeschick', 'Deine Perlen und Diamanten gehen hier verloren.$_sonst'),
  CardType('15c', 0, 1, 'Missgeschick', 'Dein Ambra und Elfenbein gehen hier verloren.$_sonst'),
  CardType('15d', 0, 1, 'Missgeschick', 'Deine Perlen gehen hier verloren.$_sonst'),
  CardType('15e', 0, 1, 'Missgeschick', 'Dein Ambra geht hier verloren.$_sonst'),
  CardType('15f', 0, 1, 'Missgeschick', 'Deine Diamanten gehen hier verloren.$_sonst'),
  CardType('16a', 0, 1, 'Diebstahl', 'Diebe wollen dein Ambra und Elfenbein. Nur ein Drilling oder mehr hält sie auf.$_sonst'),
  CardType('16b', 0, 1, 'Diebstahl', 'Diebe wollen deine Diamanten. Nur ein Drilling oder mehr hält sie auf.$_sonst'),
  CardType('16c', 0, 1, 'Diebstahl', 'Diebe wollen dein Geld. Nur ein Drilling oder mehr hält sie auf.$_sonst'),
  CardType('16d', 0, 1, 'Diebstahl', 'Diebe wollen dein Elfenbein. Nur ein Drilling oder mehr hält sie auf.$_sonst'),
  CardType('16e', 0, 1, 'Diebstahl', 'Diebe wollen deine Perlen. Nur ein Drilling oder mehr hält sie auf.$_sonst'),
  CardType('16f', 0, 1, 'Diebstahl', 'Diebe wollen dein Ambra. Nur ein Drilling oder mehr hält sie auf.$_sonst'),
  CardType('17', 0, 1, 'Reise', 'Für 40.000 Miskhals bringt dich ein Lotse in die Höhle der Piraten.', optional: true),
  CardType('18', 0, 1, 'Reise', 'Für 50.000 Miskhals bringt dich ein Lotse in die Höhle der Diebe.', optional: true),
  CardType('19a', 0, 2, 'Glücksspiel', 'Setze Perlen oder Diamanten. Ein Wurf ab 4 verdoppelt den Einsatz, sonst ist er weg.', optional: true, need: 4),
  CardType('19b', 0, 2, 'Glücksspiel', 'Setze Ambra oder Elfenbein. Ein Wurf ab 4 verdoppelt den Einsatz, sonst ist er weg.', optional: true, need: 4),
  CardType('20a', 0, 1, 'Händler', 'Ein Händler kauft alle Waren zu den Preisen von Basra.', optional: true),
  CardType('20b', 0, 1, 'Händler', 'Ein Händler zahlt 8.000 Miskhals je Perle.', optional: true),
  CardType('20c', 0, 1, 'Händler', 'Ein Händler zahlt 40.000 Miskhals je Diamant.', optional: true),
  CardType('20d', 0, 1, 'Händler', 'Ein Händler zahlt 16.000 Miskhals je Stück Elfenbein.', optional: true),
  CardType('20e', 0, 1, 'Händler', 'Ein Händler zahlt 32.000 Miskhals je Stück Ambra.', optional: true),
  CardType('21a', 2, 0, 'Lebensgefahr', 'Es geht um 18 Elfenbein. Du brauchst einen Wurf ab 5 oder ein Pärchen ab 5. Eine 1 ist dein Tod.', optional: true, need: 5),
  CardType('21b', 2, 0, 'Lebensgefahr', 'Es geht um 9 Ambra. Du brauchst einen Wurf ab 5 oder ein Pärchen ab 5. Eine 1 ist dein Tod.', optional: true, need: 5),
  CardType('21c', 2, 0, 'Lebensgefahr', 'Es geht um 6 Ambra. Du brauchst einen Wurf ab 4 oder ein Pärchen ab 4. Eine 1 ist dein Tod.', optional: true, need: 4),
  CardType('21d', 2, 0, 'Lebensgefahr', 'Es geht um 5 Diamanten. Du brauchst einen Wurf ab 4 oder ein Pärchen ab 4. Eine 1 ist dein Tod.', optional: true, need: 4),
  CardType('21e', 2, 0, 'Lebensgefahr', 'Es geht um 7 Diamanten. Du brauchst einen Wurf ab 5 oder ein Pärchen ab 5. Eine 1 ist dein Tod.', optional: true, need: 5),
  CardType('21f', 2, 0, 'Lebensgefahr', 'Es geht um 12 Perlen. Du brauchst einen Wurf ab 3 oder ein Pärchen ab 2. Eine 1 ist dein Tod.', optional: true, need: 3),
  CardType('21g', 2, 0, 'Lebensgefahr', 'Es geht um 7 Perlen und 1 Diamanten. Du brauchst einen Wurf ab 3 oder ein Pärchen ab 3. Eine 1 ist dein Tod.', optional: true, need: 3),
  CardType('21h', 2, 0, 'Lebensgefahr', 'Es geht um 12 Elfenbein. Du brauchst einen Wurf ab 4 oder ein Pärchen ab 4. Eine 1 ist dein Tod.', optional: true, need: 4),
  CardType('22', 0, 0, 'Drei Wünsche', 'Der Flaschengeist erfüllt dir einen von drei Wünschen: drei Diamanten, drei Handkarten oder noch einen Zug.', moreGreen: [1, 3, 5]),
  CardType('23', 0, 0, 'Perlentaucher', 'Jeder Wurf bringt so viele Perlen, wie er Augen zeigt. Tauche auf, wann du willst. Bei einer 1 kommen die Haie, und der ganze Fang ist verloren.', moreGreen: [1, 2, 4]),
  CardType('24', 0, 0, 'Fliegender Teppich', 'Der Teppich trägt dich in eine Stadt deiner Wahl: Nhill, Ayr, Souan oder Bur.', moreGreen: [2, 6]),
  CardType('25', 0, 0, 'Magnetberg', 'Der Magnetberg reißt alle Feluken auf See zu dir heran. Wer sich traut, fordert gleich jemanden heraus.', moreGreen: [4, 5]),
  CardType('26', 0, 0, 'Urteil des Kalifen', 'Der Reichste gibt dem Ärmsten die Hälfte seiner wertvollsten Ware. Das kann auch dich treffen.', moreGreen: [1, 3]),
  CardType('27', 0, 0, 'Affenbande', 'Affen werfen die Hälfte deiner wertvollsten Ware über Bord oder ein Viertel deines Geldes. Ein Wurf ab 4 oder ein Pärchen ab 3 verjagt sie.', need: 4, moreGreen: [1, 2, 4]),
  CardType('28', 0, 0, 'Karawane', 'Eine Karawane beschenkt dich mit drei Perlen, zwei Elfenbein, einem Ambra und einem Diamanten.', moreYellow: 5),
  CardType('29', 0, 0, 'Hochzeit des Sultans', 'Alle feiern mit: Du bekommst sechs Perlen und zwei Elfenbein, alle anderen halb so viel.', moreYellow: 3),
  CardType('30', 0, 0, 'Sesam, öffne dich', 'Ein Wurf ab 4 oder ein Pärchen ab 3 öffnet dir die Höhle der Diebe. Bei einer 1 ertappen sie dich und nehmen alle deine Waren.', optional: true, need: 4, moreYellow: 3),
  CardType('31', 0, 0, 'Vierzig Räuber', 'Die vierzig Räuber plündern alle auf See. Jeder verliert die Hälfte seiner wertvollsten Ware an die Höhle der Diebe.', moreYellow: 3),
];

class GameCard {
  const GameCard(this.id, this.type, this.green, this.value, this.dove);
  final int id;
  final CardType type;
  final bool green;

  /// 1 bis 6 bei grünen Karten, 0 bei gelben
  final int value;
  final bool dove;

  /// Schlüssel im Bildverzeichnis assets/bilder/karten.json
  String get art => '${green ? 'gruen' : 'gelb'}/${type.type}';
}

/// Alle Karten, Stelle gleich Kennung: grün 0 bis 59, gelb 60 bis 89, danach die ergänzten grünen und gelben.
final List<GameCard> cards = () {
  final out = <GameCard>[];
  for (final t in cardTypes) {
    for (var n = 0; n < t.green; n++) {
      final id = out.length;
      out.add(GameCard(id, t, true, (id + id ~/ 6) % 6 + 1, !t.optional && id % 3 == 0));
    }
  }
  for (final t in cardTypes) {
    for (var n = 0; n < t.yellow; n++) {
      out.add(GameCard(out.length, t, false, 0, false));
    }
  }
  for (final t in cardTypes) {
    for (final value in t.moreGreen) {
      out.add(GameCard(out.length, t, true, value, out.length % 5 == 0));
    }
  }
  for (final t in cardTypes) {
    for (var n = 0; n < t.moreYellow; n++) {
      out.add(GameCard(out.length, t, false, 0, false));
    }
  }
  return out;
}();

/// Unbekannte Nummern kommen nur von einem neueren Server; dann steht hier eine leere Karte statt eines Absturzes.
GameCard cardById(int id) => id >= 0 && id < cards.length ? cards[id] : const GameCard(-1, CardType('1a', 0, 0, 'Karte', 'Diese Karte kennt die App noch nicht.'), true, 0, false);
