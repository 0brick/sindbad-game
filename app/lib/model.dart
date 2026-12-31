import 'rules.dart';
import 'world/plan.dart';

typedef Json = Map<String, dynamic>;

Map<Good, int> goodsOf(Object? j) => {for (final g in Good.values) g: ((j as Map?)?[g.name] as num?)?.toInt() ?? 0};
List<String> _strings(Object? j) => [...?(j as List?)?.cast<String>()];
List<int> ints(Object? j) => [for (final n in (j as List?) ?? const []) (n as num).toInt()];

class Hoard {
  Hoard(Json j) : money = (j['money'] as num?)?.toInt() ?? 0, goods = goodsOf(j['goods']), trophies = _strings(j['trophies']);
  final int money;
  final Map<Good, int> goods;
  final List<String> trophies;
}

class PlayerState extends Hoard {
  PlayerState(super.j)
    : seat = j['seat'] as int,
      node = j['node'] as String,
      vault = (j['vault'] as num).toInt(),
      cards = j['cards'] as int,
      skip = j['skip'] as int,
      dead = j['dead'] as bool,
      out = j['out'] as bool;
  final int seat, vault, cards, skip;
  final String node;
  final bool dead, out;

  /// So viel zählt für den Sieg, stünde die Feluke jetzt in Basra und wäre alles verkauft.
  int get worth => money + vault + trophies.length * trophyValue + goods.entries.fold(0, (n, e) => n + e.value * basraPrices[e.key]!);
}

class SeatInfo {
  SeatInfo(Json j)
    : seat = j['seat'] as int,
      name = j['name'] as String,
      color = j['color'] as String,
      ready = j['ready'] == true,
      connected = j['connected'] == true,
      released = j['released'] == true,
      removed = j['removed'] == true;
  final int seat;
  final String name, color;
  final bool ready, connected, released, removed;
}

/// Wer gerade was entscheiden muss. Die Felder hängen vom Typ ab, siehe `Phase` in backend/src/rules/types.ts.
class Phase {
  Phase(this.json) : type = json['type'] as String, seat = json['seat'] as int?;
  final Json json;
  final String type;
  final int? seat;
}

class GameView {
  GameView(Json j)
    : turn = j['turn'] as int,
      turnNo = j['turnNo'] as int,
      round = j['round'] as int,
      phase = Phase(j['phase'] as Json),
      players = [for (final p in j['players'] as List) PlayerState(p as Json)],
      hand = ints(j['hand']),
      figures = (j['figures'] as Map).cast<String, String>(),
      supply = goodsOf(j['supply']),
      treasures = {for (final e in (j['treasures'] as Map).entries) e.key as String: Hoard(e.value as Json)},
      green = (j['decks'] as Map)['green'] as int,
      yellow = (j['decks'] as Map)['yellow'] as int;
  final int turn, turnNo, round, green, yellow;
  final Phase phase;
  final List<PlayerState> players;
  final List<int> hand;
  final Map<String, String> figures;
  final Map<Good, int> supply;
  final Map<String, Hoard> treasures;

  PlayerState player(int seat) => players.firstWhere((p) => p.seat == seat);
}

/// Eine Nachricht `view` des Servers
class Snapshot {
  Snapshot(Json j)
    : version = j['version'] as int,
      status = j['status'] as String,
      title = j['title'] as String,
      you = j['you'] as int?,
      seats = [for (final s in j['seats'] as List) SeatInfo(s as Json)],
      game = j['game'] == null ? null : GameView(j['game'] as Json),
      options = [for (final o in j['options'] as List) o as Json],
      deadline = (j['deadline'] as num?)?.toInt(),
      events = [for (final e in j['events'] as List) e as Json];
  final int version;

  /// Eigener Platz, `null` beim Zuschauen
  final int? you;
  final String status, title;
  final List<SeatInfo> seats;
  final GameView? game;
  final List<Json> options;
  final int? deadline;
  final List<Json> events;

  SeatInfo seat(int n) => seats.firstWhere((s) => s.seat == n);
  String name(int seat) => seats.where((s) => s.seat == seat).firstOrNull?.name ?? 'Platz ${seat + 1}';

  Json? option(String type) => options.where((o) => o['type'] == type).firstOrNull;
  Iterable<Json> all(String type) => options.where((o) => o['type'] == type);
  bool get myDecision => options.isNotEmpty;

  /// Die Wege, zwischen denen der eigene Platz gerade wählt, in der Reihenfolge der Aktionen
  List<Course> courses(Plan plan) => [for (final o in all('chooseRoute')) plan.course(game!.player(you!).node, o['node'] as String, game!.phase.json['steps'] as int)];
}
