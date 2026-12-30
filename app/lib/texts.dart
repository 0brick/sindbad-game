import 'model.dart';
import 'rules.dart';

const goodText = <Good, (String, String)>{Good.pearl: ('Perle', 'Perlen'), Good.diamond: ('Diamant', 'Diamanten'), Good.ivory: ('Elfenbein', 'Elfenbein'), Good.ambergris: ('Ambra', 'Ambra')};
const goodArt = <Good, String>{Good.pearl: 'perle', Good.diamond: 'diamant', Good.ivory: 'elfenbein', Good.ambergris: 'ambra'};
const colorText = <String, String>{'rot': 'Rot', 'blau': 'Blau', 'gelb': 'Gelb', 'gruen': 'Grün', 'weiss': 'Weiß'};
const comboText = <String, String>{'single': 'einzelne Karte', 'pair': 'Pärchen', 'twoPairs': 'zwei Pärchen', 'triple': 'Drilling', 'straight': 'Straße', 'four': 'Vierling'};

/// Wen man trifft: „… trifft auf die große Spinne“
String figureText(String id) => switch (id) {
  'spider' => 'die große Spinne',
  'giant' => 'den einäugigen Riesen',
  'genie' => 'den bösen Geist der Lampe',
  'serpent' => 'die riesige Seeschlange',
  _ => 'die Piraten',
};
String figureName(String id) => switch (id) {
  'spider' => 'Große Spinne',
  'giant' => 'Einäugiger Riese',
  'genie' => 'Böser Geist der Lampe',
  'serpent' => 'Riesige Seeschlange',
  _ => 'Piraten',
};
String figureArt(String id) => switch (id) { 'spider' => 'spinne', 'giant' => 'riese', 'genie' => 'geist', 'serpent' => 'seeschlange', _ => 'pirat' };

/// 1.234.567
String number(int n) {
  final s = n.abs().toString(), b = StringBuffer(n < 0 ? '−' : '');
  for (var i = 0; i < s.length; i++) {
    if (i > 0 && (s.length - i) % 3 == 0) b.write('.');
    b.write(s[i]);
  }
  return b.toString();
}

String amount(Good g, int n) => '${number(n)} ${n == 1 ? goodText[g]!.$1 : goodText[g]!.$2}';

/// Verbindet zu „a, b und c“
String listing(List<String> parts) => parts.length < 2 ? parts.join() : '${parts.sublist(0, parts.length - 1).join(', ')} und ${parts.last}';

/// „12.000 Miskhals, 3 Perlen und 1 Trophäe“ oder „nichts“
String hoardText(Object? j) {
  final h = Hoard((j as Map).cast());
  final parts = [
    if (h.money > 0) '${number(h.money)} Miskhals',
    for (final g in Good.values)
      if (h.goods[g]! > 0) amount(g, h.goods[g]!),
    if (h.trophies.isNotEmpty) '${h.trophies.length} ${h.trophies.length == 1 ? 'Trophäe' : 'Trophäen'}',
  ];
  return parts.isEmpty ? 'nichts' : listing(parts);
}

String placeText(String node, String? kind) => switch (node) {
  'thieves-cave' => 'Höhle der Diebe',
  'pirates-cave' => 'Höhle der Piraten',
  _ => switch (kind) {
    'city' => node[0].toUpperCase() + node.substring(1),
    'green' => 'grüne Insel',
    'yellow' => 'gelbe Insel',
    'monster' => 'Ungeheuer-Insel',
    'pirates' => 'Pirateninsel',
    'cave' => 'Höhle',
    _ => 'offene See',
  },
};

String prizeText(String prize) {
  if (prize == 'money') return 'alles Geld';
  final good = Good.values.where((g) => g.name == prize).firstOrNull;
  return good != null ? 'alle Ware ${goodText[good]!.$1}' : 'die Trophäe „${figureName(prize)}“';
}

String comboLabel(Object? combo) {
  final c = (combo as Map).cast<String, dynamic>();
  return '${comboText[c['kind']]} (${c['value']})';
}

/// Eine Zeile fürs Logbuch, `null` für Ereignisse ohne eigenen Nachrichtenwert. Wortlaut wie im Dashboard.
String? eventText(Json e, String Function(int) name, String? Function(String) kind) {
  final who = e['seat'] is int ? name(e['seat'] as int) : '';
  String place(Object? n) => placeText(n as String, kind(n));
  String title(Object? card) => cardById(card as int).type.title;
  Good good(Object? g) => Good.values.byName(g as String);
  final n = (e['amount'] as num?)?.toInt() ?? 0, money = (e['money'] as num?)?.toInt() ?? 0;
  return switch (e['type']) {
    'started' => 'Die Partie beginnt, $who macht den ersten Zug',
    'escaped' => '$who entkommt',
    'skipped' => '$who setzt aus',
    'restarted' => '$who beginnt neu in Basra',
    'moveRolled' => '$who würfelt eine ${e['value']}',
    'moveCard' => '$who spielt eine ${e['value']} zum Ziehen aus',
    'moved' => '$who erreicht: ${place((e['path'] as List).last)}',
    'drew' => '$who zieht eine Karte: ${title(e['card'])}',
    'declined' => '$who lehnt ab: ${title(e['card'])}',
    'noEffect' => '${title(e['card'])} bleibt für $who ohne Wirkung',
    'reshuffled' => 'Die Ablage wird neu gemischt',
    'riskRolled' => '$who wagt es und würfelt eine ${e['value']}',
    'combination' => '$who spielt ${comboLabel(e)} aus',
    'gained' => '$who erhält ${hoardText(e)}',
    'paid' => '$who zahlt ${number(money)} Miskhals',
    'lost' => '$who verliert ${hoardText(e)} (${place(e['to'])})',
    'looted' => '$who findet ${hoardText(e)}',
    'cardsLost' => '$who verliert ${e['count']} ${e['count'] == 1 ? 'Karte' : 'Karten'}',
    'cardsGained' => '$who zieht ${e['count']} ${e['count'] == 1 ? 'Handkarte' : 'Handkarten'}',
    'dived' => e['lost'] == true ? 'Haie! $who verliert den Fang' : '$who hat ${amount(Good.pearl, e['found'] as int)} im Netz',
    'pulled' => 'Der Magnetberg zieht ${listing([for (final s in e['seats'] as List) name(s as int)])} zu $who',
    'tribute' => 'Der Kalif urteilt: $who gibt ${name(e['to'] as int)} ${hoardText(e)}',
    'converted' => '$who tauscht $n ${goodText[good(e['from'])]!.$2} gegen ${goodText[good(e['to'])]!.$2}',
    'mustSkip' => '$who muss eine Runde aussetzen',
    'again' => '$who ist noch einmal am Zug',
    'gambled' => '$who ${e['won'] == true ? 'gewinnt' : 'verliert'} beim Glücksspiel ${hoardText({'goods': e['stake']})}',
    'fight' => '$who trifft auf ${figureText(e['figure'] as String)}',
    'defeated' => '$who besiegt ${figureText(e['figure'] as String)}',
    'died' => '$who stirbt (${place(e['at'])})',
    'challenged' => '$who fordert ${name(e['target'] as int)} heraus',
    'prizeChosen' => '$who verlangt ${prizeText(e['prize'] as String)}',
    'raised' => '$who legt ${comboLabel(e)}',
    'duelWon' => '$who gewinnt den Zweikampf gegen ${name(e['loser'] as int)}',
    'bought' => '$who kauft ${amount(good(e['good']), n)} für ${number(money)}',
    'sold' => '$who verkauft ${hoardText({'goods': e['goods']})} für ${number(money)}',
    'deposited' => '$who hinterlegt ${number(money)}',
    'withdrew' => '$who hebt ${number(money)} ab',
    'toldStories' => '$who erzählt und erhält ${amount(good(e['good']), n)}',
    'redeemed' => '$who löst Trophäen für ${number(money)} ein',
    'tradeOffered' => '$who bietet ${name(e['to'] as int)} ${hoardText(e['give'])} gegen ${hoardText(e['want'])}',
    'traded' => '$who nimmt den Tausch an',
    'tradeDeclined' => '$who lehnt den Tausch ab',
    'timedOut' => 'Zeit abgelaufen: Der Server handelt für $who',
    'removed' => '$who wurde entfernt',
    'over' => e['winner'] == null ? 'Die Partie endet ohne Sieger' : '${name(e['winner'] as int)} gewinnt die Partie',
    _ => null,
  };
}

/// Worauf die Partie bei diesem Spieler wartet: „Mara zieht“
String waitingText(Phase phase, String who) => switch (phase.type) {
  'turn' => '$who ist am Zug',
  'route' || 'target' => '$who wählt den Kurs',
  'offer' || 'merchant' || 'stake' || 'wish' => '$who überlegt',
  'risk' || 'fight' => '$who stellt sich der Gefahr',
  'dive' => '$who taucht nach Perlen',
  'challenge' || 'counter' => '$who sucht einen Gegner',
  'prize' => '$who wählt den Preis',
  'duel' => '$who ist im Zweikampf an der Reihe',
  'port' => '$who handelt im Hafen',
  'trade' => '$who prüft ein Angebot',
  _ => who,
};
