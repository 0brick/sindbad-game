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

/// `green` und `yellow` sind Stückzahlen. `need` ist der kleinste rettende Wurf.
class CardType {
  const CardType(this.type, this.green, this.yellow, this.title, this.text, {this.optional = false, this.need});
  final String type, title, text;
  final int green, yellow;
  final bool optional;
  final int? need;
}

/// Reihenfolge und Stückzahlen wie in backend/src/rules/cards.ts, denn daraus entstehen die Kartennummern.
const cardTypes = <CardType>[
  CardType('1a', 4, 0, 'Fund', 'Du findest einen Diamanten.'),
  CardType('1b', 4, 0, 'Fund', 'Du findest zwei Stück Elfenbein.'),
  CardType('1c', 3, 0, 'Fund', 'Du findest Ambra am Strand.'),
  CardType('1d', 4, 0, 'Fund', 'Du findest fünf Perlen.'),
  CardType('1e', 3, 0, 'Fund', 'Du findest 30.000 Miskhals.'),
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
  CardType('14a', 2, 0, 'Piratenüberfall', 'Piraten wollen deine Perlen und Diamanten. Ein Wurf ab 3 oder ein Pärchen ab 3 rettet sie.', need: 3),
  CardType('14b', 2, 0, 'Piratenüberfall', 'Piraten wollen dein Ambra und Elfenbein. Ein Wurf ab 3 oder ein Pärchen ab 3 rettet sie.', need: 3),
  CardType('15a', 0, 1, 'Missgeschick', 'Dein Elfenbein geht hier verloren.'),
  CardType('15b', 0, 1, 'Missgeschick', 'Deine Perlen und Diamanten gehen hier verloren.'),
  CardType('15c', 0, 1, 'Missgeschick', 'Dein Ambra und Elfenbein gehen hier verloren.'),
  CardType('15d', 0, 1, 'Missgeschick', 'Deine Perlen gehen hier verloren.'),
  CardType('15e', 0, 1, 'Missgeschick', 'Dein Ambra geht hier verloren.'),
  CardType('15f', 0, 1, 'Missgeschick', 'Deine Diamanten gehen hier verloren.'),
  CardType('16a', 0, 1, 'Diebstahl', 'Diebe wollen dein Ambra und Elfenbein. Nur ein Drilling oder mehr hält sie auf.'),
  CardType('16b', 0, 1, 'Diebstahl', 'Diebe wollen deine Diamanten. Nur ein Drilling oder mehr hält sie auf.'),
  CardType('16c', 0, 1, 'Diebstahl', 'Diebe wollen dein Geld. Nur ein Drilling oder mehr hält sie auf.'),
  CardType('16d', 0, 1, 'Diebstahl', 'Diebe wollen dein Elfenbein. Nur ein Drilling oder mehr hält sie auf.'),
  CardType('16e', 0, 1, 'Diebstahl', 'Diebe wollen deine Perlen. Nur ein Drilling oder mehr hält sie auf.'),
  CardType('16f', 0, 1, 'Diebstahl', 'Diebe wollen dein Ambra. Nur ein Drilling oder mehr hält sie auf.'),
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

/// Alle Karten, Stelle gleich Kennung: grün 0 bis 59, gelb ab 60.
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
  return out;
}();

/// Unbekannte Nummern kommen nur von einem neueren Server; dann steht hier eine leere Karte statt eines Absturzes.
GameCard cardById(int id) => id >= 0 && id < cards.length ? cards[id] : const GameCard(-1, CardType('1a', 0, 0, 'Karte', 'Diese Karte kennt die App noch nicht.'), true, 0, false);
