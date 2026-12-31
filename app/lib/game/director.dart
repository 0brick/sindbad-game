import 'dart:async';
import 'dart:convert';
import 'dart:math' as math;

import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:vector_math/vector_math.dart' as vm;

import '../audio/sound.dart';
import '../model.dart';
import '../rules.dart';
import '../texts.dart';
import '../world/dice_tray.dart';
import '../world/effects.dart';
import '../world/plan.dart';
import '../world/rig.dart';
import '../world/stage.dart';

/// Text, der über einer Stelle der Karte aufsteigt
class Float {
  Float(this.at, this.text, this.art, this.good, this.born);
  final vm.Vector3 at;
  final String text;

  /// Bild unter assets/bilder ohne Endung
  final String? art;
  final bool good;
  final double born;
}

typedef LogLine = ({int? seat, String text, int round});

/// Führt Regie: Übersetzt die Ereignisse des Servers der Reihe nach in Fahrt, Kampf, Ton und Kamera.
///
/// Die Oberfläche zeigt `shown`, den Stand nach den schon gespielten Ereignissen, nie den allerneusten.
class Director extends ChangeNotifier {
  Director({required this.stage, required this.effects, required this.sound, required this.dice, required this.calm, required this.tells}) {
    dice
      ..onHit = ((f) => sound.fx('wurf_${1 + _random.nextInt(3)}', volume: (f / 12).clamp(.15, 1)))
      ..onRattle = (() => sound.fx('schuetteln', volume: .5, vary: .12))
      ..onThrown = _thrown
      ..onLost = _lost
      ..onSettled = (_) => _landed?.complete();
  }

  final Stage stage;
  final Effects effects;
  final Sound sound;
  final DiceController dice;

  /// Weniger Bewegung
  final bool Function() calm;

  /// Ob der Erzähler sprechen darf
  final bool Function() tells;

  /// Schickt eine Entscheidung ab; `false`, wenn das gerade nicht geht
  bool Function(Json action)? act;

  Snapshot? shown;
  bool busy = false, _gone = false;
  final log = <LogLine>[];
  final floats = <Float>[];

  /// Große Ansage und die Zeile darunter
  ({String text, int? seat})? banner;
  String caption = '';

  /// Handkarten, die in den laufenden Ereignissen schon ausgespielt sind
  final played = <int>{};

  /// Aufgedeckte Karte
  ({int id, int seat})? card;

  /// Satz des Erzählers, der gerade als Untertitel steht
  String? narration;
  final _told = <String>{};
  static Map<String, List<String>>? _tales;

  /// Letzter Wurf, zum Anzeigen: Wer, was, wofür
  ({int seat, int value})? thrown;

  /// Der Wurf eines anderen läuft in der Schale
  bool rolling = false;

  /// Beschleunigt laufende Animationen, bis wieder jemand entscheiden muss
  bool hurry = false;

  final _queue = <Snapshot>[];
  final _random = math.Random();
  Future<void>? _board;
  bool boardReady = false;

  /// Die Karte wächst gerade vor aller Augen, die Bedienung tritt zurück.
  bool opening = false;
  Completer<void>? _landed;
  bool _rolledMyself = false;
  final _places = <int, String>{};
  String? _figure;

  Plan get plan => stage.plan!;
  String name(int seat) => seat == (_latest ?? shown)?.you ? 'Du' : (_latest ?? shown)!.name(seat);
  Snapshot? _latest;
  String? kind(String node) => boardReady ? plan.nodes[node]?.kind : null;

  /// Der Server hat den Plan geschickt.
  void board(Json json, {required bool fresh}) {
    boardReady = false;
    _board = stage.setPlan(Plan(json), grow: fresh && !calm()).then((_) {
      if (_gone) return;
      stage.day = stage.dayTo = .12;
      if (fresh) stage.rig.flyTo(Offset.zero, distance: 60, yaw: 0, seconds: 0);
      boardReady = true;
      notifyListeners();
    });
    notifyListeners();
  }

  /// Ob der Erzähler zu diesem Platz spricht. Beim Zuschauen meint er alle im Raum.
  bool _heard(int seat) => switch (_latest?.you) { null => true, final me => me == seat };

  void add(Snapshot s) {
    _latest = s;
    if (!busy && _small(s)) {
      unawaited(_slip(s));
      return;
    }
    _queue.add(s);
    if (!busy) unawaited(_pump());
  }

  /// Handel im Hafen und Ähnliches: Die Entscheidung bleibt beim eigenen Platz, und auf der Karte bewegt sich nichts.
  bool _small(Snapshot s) =>
      (shown?.myDecision ?? false) &&
      s.myDecision &&
      s.game != null &&
      s.game!.turnNo == shown!.game?.turnNo &&
      s.events.every((e) => const {'bought', 'sold', 'deposited', 'withdrew', 'toldStories', 'redeemed', 'accepted', 'tradeDeclined'}.contains(e['type']));

  /// Zeigt den neuen Stand sofort, Töne und aufsteigende Zahlen laufen nebenher.
  Future<void> _slip(Snapshot s) async {
    shown = s;
    _asides++;
    _music(s);
    _prepare();
    for (final e in s.events) {
      _write(e, s);
    }
    await Future.wait([for (final e in s.events) _play(e, s)]);
    if (--_asides == 0 && !busy) caption = '';
    if (!_gone) notifyListeners();
  }

  int _asides = 0;

  /// Die Zeile mit dem letzten Ereignis steht gerade.
  bool get telling => busy || _asides > 0;

  /// Was gerade gespielt wird, lässt dem eigenen Platz seine Tafel: der eigene Wurf und was danach in derselben Lage weitergeht.
  bool get steady => !busy || rolling || _staying;
  bool _staying = false;

  /// Vor dem Fernseher führt niemand die Kamera. Überlegt jemand länger, zeigt sie wieder die ganze Karte.
  Timer? _rest;

  /// Ausschnitt mit der ganzen Karte. Stehen Tafeln am Rand, rückt der Bildschirm ihn daneben.
  ({Offset at, double distance}) whole = (at: Offset.zero, distance: 60);
  void overview() => _fly(whole.at, distance: whole.distance, seconds: 1.8);

  Future<void> _pump() async {
    busy = true;
    _rest?.cancel();
    notifyListeners();
    while (_queue.isNotEmpty && !_gone) {
      final s = _queue.removeAt(0), was = shown?.game;
      _staying = was != null && s.game != null && shown!.myDecision && s.myDecision && was.turnNo == s.game!.turnNo && was.phase.type == s.game!.phase.type && was.player(s.you!).node == s.game!.player(s.you!).node;
      if (s.game != null) {
        await _board;
        // Wer lange weg war, sieht den Stand und keinen Film
        final film = shown?.game != null || s.events.any((e) => e['type'] == 'started');
        for (final e in s.events) {
          if (_gone) return;
          // Angekommen ist ein Schiff erst nach der Fahrt
          final after = e['type'] == 'moved';
          if (!after) _write(e, s);
          if (film && _queue.length < 5) await _play(e, s);
          if (after) _write(e, s);
        }
        if (_gone) return;
        await _settle(s);
        if (shown?.game == null && !film) look(s.game!.turn);
      }
      shown = s;
      played.clear();
      notifyListeners();
    }
    busy = _staying = false;
    hurry = false;
    _prepare();
    if (!_gone && shown?.game != null && shown!.you == null) _rest = Timer(const Duration(seconds: 4), overview);
    notifyListeners();
  }

  /// Bringt die Karte auf den Stand `s`, egal was vorher gezeigt wurde.
  Future<void> _settle(Snapshot s) async {
    final g = s.game!;
    for (final p in g.players) {
      final seat = s.seat(p.seat);
      if (p.out) {
        stage.removeShip(p.seat);
        _places.remove(p.seat);
        continue;
      }
      if (!stage.ships.containsKey(p.seat)) await stage.addShip(p.seat, seat.color, p.node);
      final ship = stage.ships[p.seat]!;
      if (_places[p.seat] != p.node && !ship.sailing) stage.jumpTo(p.seat, p.node);
      _places[p.seat] = p.node;
      ship
        ..sinkTo = p.dead ? 1 : 0
        ..showTo = 1;
    }
    await stage.setFigures(g.figures);
    await stage.setTreasures([for (final e in g.treasures.entries) if (e.value.money > 0 || e.value.trophies.isNotEmpty || e.value.goods.values.any((n) => n > 0)) e.key]);
    stage
      ..activeSeat = g.phase.type == 'over' ? null : g.turn
      ..dayTo = (.12 + (g.round - 1) * .125) % 1;
    _figure = g.phase.type == 'fight' ? g.phase.json['figure'] as String : null;
    _music(s);
  }

  /// Danach muss jemand entscheiden: Würfel bereitlegen, Felder markieren.
  void _prepare() {
    final s = shown;
    if (s?.game == null) return;
    final rolls = s!.option('rollMove') != null || s.option('rollRisk') != null;
    if (rolls && !dice.armed && !dice.flying) {
      thrown = null;
      dice
        ..danger = s.option('rollRisk') != null
        ..arm();
    } else if (!rolls && dice.armed) {
      dice.disarm();
    }
    final ways = [for (final o in s.options) if (o['type'] == 'chooseRoute' || o['type'] == 'chooseTarget') o['node'] as String];
    stage.markFields(ways, courses: s.courses(plan));
    if (ways.isNotEmpty) showWays();
  }

  /// Rückt die eigene Feluke und alles Wählbare ins Bild, an Gabelungen bis zum Ende der Fahrt.
  void showWays() {
    final s = shown!, courses = s.courses(plan);
    final points = [
      stage.ships[s.you]?.at ?? Offset.zero,
      for (final o in s.all('chooseTarget')) plan.spot(o['node'] as String),
      for (final c in courses)
        for (final (_, to) in c.legs) plan.spot(to),
    ];
    final xs = points.map((p) => p.dx), ys = points.map((p) => p.dy), view = PlatformDispatcher.instance.views.first.physicalSize;
    final mid = Offset(xs.reduce(math.min) + xs.reduce(math.max), ys.reduce(math.min) + ys.reduce(math.max)) / 2;
    _fly(mid, distance: Rig.fit(points, mid, view.isEmpty ? 1 : view.aspectRatio, stage.rig.free.share));
  }

  void _thrown() {
    final s = shown;
    final sent = s != null && (act?.call({'type': s.option('rollMove') != null ? 'rollMove' : 'rollRisk'}) ?? false);
    _rolledMyself = sent;
    if (!sent) dice.arm();
    notifyListeners();
  }

  /// Der Server hat eine Aktion abgelehnt; der Würfel kommt zurück in die Hand.
  void refused() {
    _rolledMyself = false;
    _prepare();
    notifyListeners();
  }

  /// Die Verbindung riss mitten im Wurf ab. Steht er noch aus, liegt der Würfel wieder bereit.
  void _lost() {
    _rolledMyself = false;
    if (!busy) _prepare();
  }

  // ------------------------------------------------------------ Hilfen

  Future<void> _wait(double seconds) async {
    final until = DateTime.now().add(Duration(milliseconds: (seconds * 1000).round()));
    while (!_gone && !hurry && DateTime.now().isBefore(until)) {
      await Future<void>.delayed(const Duration(milliseconds: 40));
    }
  }

  void _fly(Offset to, {double distance = 16, double seconds = 1.5, double yaw = 0}) => stage.rig.flyTo(to, distance: distance, yaw: yaw, seconds: calm() || hurry ? 0 : seconds);

  vm.Vector3 _ship(int seat) {
    final at = stage.ships[seat]?.at ?? Offset.zero;
    return vm.Vector3(at.dx, .1, at.dy);
  }

  void _rise(int seat, String text, {String? art, bool good = true}) {
    final p = _ship(seat);
    floats
      ..removeWhere((f) => stage.time - f.born > 3)
      ..add(Float(p + vm.Vector3(0, 1.6 + .75 * floats.where((f) => stage.time - f.born < 1.2).length, 0), text, art, good, stage.time));
  }

  void look(int seat, {double distance = 16}) => _fly(stage.ships[seat]?.at ?? Offset.zero, distance: distance);

  void _write(Json e, Snapshot s) {
    final line = eventText(e, s.name, kind);
    if (line == null) return;
    log.add((seat: e['seat'] as int?, text: line, round: s.game?.round ?? 0));
    if (log.length > 400) log.removeAt(0);
    caption = line;
  }

  /// Thema des Ortes, an dem die eigene Feluke liegt, beim Zuschauen die am Zug
  String _placeTheme(Snapshot s) {
    final node = s.game!.player(s.you ?? s.game!.turn).node, k = kind(node);
    if (k == 'city' || k == 'cave') return node;
    final figure = s.game!.figures.entries.where((f) => f.value == node).firstOrNull?.key;
    if (figure != null) return figure.startsWith('pirates') ? 'pirates' : figure;
    return k == 'yellow' ? 'known-sea' : 'unknown-sea';
  }

  void _music(Snapshot s) {
    final g = s.game!, p = g.phase, j = p.json;
    final type = j['card'] is int ? cardById(j['card'] as int).type.type : '';
    final close = g.players.any((q) => q.node == 'basra' && !q.dead && !q.out && q.worth >= goal * .8);
    final rest = close ? Mood.danger : s.you == null || g.turn == s.you ? Mood.normal : Mood.calm;
    final (theme, mood) = switch (p.type) {
      'over' => j['winner'] == null ? ('title', Mood.calm) : ('victory', Mood.normal),
      'fight' => ((j['figure'] as String).startsWith('pirates') ? 'pirates' : j['figure'] as String, Mood.danger),
      'challenge' || 'counter' || 'prize' => ('duel', Mood.normal),
      'duel' => ('duel', ints(j['attackerCards']).length + ints(j['defenderCards']).length >= 3 ? Mood.danger : Mood.normal),
      'offer' when type.startsWith('21') => ('peril', Mood.normal),
      'risk' when type.startsWith('21') => ('peril', Mood.danger),
      'offer' || 'stake' || 'risk' when type.startsWith('19') => ('gamble', Mood.normal),
      'offer' || 'risk' when type == '30' => ('thieves-cave', p.type == 'risk' ? Mood.danger : Mood.normal),
      'wish' => ('genie', Mood.calm),
      'dive' => ('gamble', (j['found'] as int) >= 8 ? Mood.danger : Mood.normal),
      'risk' => (_placeTheme(s), Mood.danger),
      _ => (_placeTheme(s), rest),
    };
    unawaited(sound.play(theme, mood));
  }

  /// Der Erzähler meldet sich zu jedem Anlass nur einmal je Partie, sonst nutzt er sich ab.
  Future<void> _tell(String about) async {
    if (!tells() || !_told.add(about)) return;
    _tales ??= (jsonDecode(await rootBundle.loadString('assets/erzaehler/texte.json')) as Json).map((k, v) => MapEntry(k, (v as List).cast<String>()));
    final lines = _tales![about]!, i = _random.nextInt(lines.length), text = lines[i];
    narration = text;
    notifyListeners();
    final length = await sound.narrate('$about-${i + 1}');
    await Future<void>.delayed(length == null ? Duration(milliseconds: 2200 + text.length * 55) : length + const Duration(milliseconds: 500));
    if (_gone || narration != text) return;
    narration = null;
    notifyListeners();
  }

  // ------------------------------------------------------------ Ereignisse

  Future<void> _play(Json e, Snapshot s) async {
    final seat = e['seat'] as int? ?? -1, mine = seat == s.you;
    notifyListeners();
    switch (e['type']) {
      case 'started':
        shown = s;
        opening = true;
        unawaited(sound.play('basra'));
        unawaited(sound.fx('papier'));
        for (final p in s.game!.players) {
          if (!stage.ships.containsKey(p.seat)) await stage.addShip(p.seat, s.seat(p.seat).color, p.node);
          _places[p.seat] = p.node;
        }
        banner = (text: 'Die Karte entsteht', seat: null);
        unawaited(_tell('beginn'));
        notifyListeners();
        if (stage.grown < 1) {
          await _wait(1.2);
          unawaited(sound.fx('papier', volume: .7));
          await _wait(5);
        }
        _fly(plan.toWorld(plan.basins['basra'] ?? plan.nodes['basra']!.at), distance: 15, seconds: 2.4);
        await _wait(1.8);
        opening = false;
        banner = (text: mine ? 'Du bist am Zug' : '${s.name(seat)} ist am Zug', seat: seat);
        notifyListeners();
        await _wait(1.3);
        banner = null;
      case 'turn':
        stage.activeSeat = seat;
        card = null;
        thrown = null;
        stage.dayTo = (.12 + ((e['round'] as int) - 1) * .125) % 1;
        look(seat);
        banner = (text: mine ? 'Du bist am Zug' : '${s.name(seat)} ist am Zug', seat: seat);
        notifyListeners();
        if (mine) unawaited(sound.sting('turn'));
        unawaited(sound.fx('glocke', volume: mine ? .5 : .22));
        if (s.game!.players.any((p) => p.seat == (s.you ?? seat) && p.worth >= goal * .75)) unawaited(_tell('basra'));
        await _wait(mine ? 1.1 : 1.3);
        banner = null;
      case 'skipped':
        look(seat);
        _rise(seat, 'setzt aus', art: 'zeichen/sanduhr', good: false);
        await _wait(1.6);
      case 'restarted':
        stage.jumpTo(seat, 'basra');
        _places[seat] = 'basra';
        stage.ships[seat]
          ?..sunk = 0
          ..sinkTo = 0
          ..shown = 0
          ..showTo = 1;
        look(seat);
        effects.sparkle(_ship(seat));
        await _wait(1.3);
      case 'moveRolled' || 'riskRolled':
        await _roll(seat, e['value'] as int, mine);
      case 'moveCard':
        played.add(e['card'] as int);
        notifyListeners();
        unawaited(sound.fx('karte'));
        _rise(seat, 'zieht ${e['value']}', art: 'zeichen/wuerfel-${e['value']}');
        await _wait(.9);
      case 'moved':
        await _move(seat, [...(e['path'] as List).cast<String>()], jump: e['jump'] == true);
      case 'drew':
        unawaited(sound.fx('karte_wenden'));
        card = (id: e['card'] as int, seat: seat);
        if (_heard(seat) && cardById(e['card'] as int).type.type.startsWith('21')) unawaited(_tell('wagnis'));
        notifyListeners();
        await _wait(mine ? 2.6 : 2.2);
        card = null;
      case 'declined' || 'noEffect':
        card = null;
        await _wait(.8);
      case 'accepted':
        await _wait(.3);
      case 'reshuffled':
        unawaited(sound.fx('papier'));
        await _wait(.7);
      case 'combination':
        played.addAll(ints(e['cards']));
        notifyListeners();
        unawaited(sound.fx('karte'));
        _rise(seat, comboLabel(e), art: 'ui/symbole/handkarten');
        await _wait(1.3);
      case 'cardsGained':
        unawaited(sound.fx('karte_wenden'));
        effects.sparkle(_ship(seat));
        _rise(seat, '+${e['count']} ${e['count'] == 1 ? 'Karte' : 'Karten'}', art: 'ui/symbole/handkarten');
        await _wait(1.4);
      case 'dived':
        final lost = e['lost'] == true;
        effects.splash(_ship(seat), power: lost ? 1.6 : 1);
        unawaited(sound.fx('platschen'));
        if (lost) unawaited(sound.sting('loss'));
        lost ? _rise(seat, 'Haie!', art: 'zeichen/totenkopf', good: false) : _rise(seat, '${e['found']} im Netz', art: 'waren/perle-1');
        await _wait(lost ? 1.8 : 1.2);
      case 'pulled':
        await _pull(seat, ints(e['seats']));
      case 'tribute':
        final to = e['to'] as int, h = Hoard(e);
        banner = (text: 'Der Kalif hat gesprochen', seat: null);
        notifyListeners();
        await _attend(seat);
        unawaited(sound.sting('loss'));
        _lossFloats(seat, h);
        await _wait(1.7);
        await _attend(to);
        await _gain(to, h, big: true);
        banner = null;
      case 'gained':
        await _attend(seat);
        await _gain(seat, Hoard(e), big: true);
      case 'paid' || 'deposited':
        unawaited(sound.fx('muenze_eins'));
        _rise(seat, '−${number(e['money'] as int)}', art: 'zeichen/geldbeutel', good: e['type'] == 'deposited');
        await _wait(.9);
      case 'lost':
        await _attend(seat);
        final pirates = _figure?.startsWith('pirates') ?? false;
        if (pirates && !calm()) effects.lightning(_ship(seat));
        effects.smoke(_ship(seat));
        unawaited(sound.fx(pirates ? 'donner' : 'verlust'));
        unawaited(sound.sting('loss'));
        _lossFloats(seat, Hoard(e));
        if (_heard(seat) && !s.events.any((x) => x['type'] == 'died')) unawaited(_tell('verlust'));
        await _wait(1.9);
      case 'looted':
        look(seat, distance: 12);
        if (_heard(seat)) unawaited(_tell('schatz'));
        unawaited(effects.chest((stage.ships[seat]?.at ?? Offset.zero) + const Offset(-1.3, -.4)));
        unawaited(sound.fx('schatz'));
        unawaited(sound.sting('treasure'));
        await _gain(seat, Hoard(e), big: false);
        await _wait(1);
      case 'cardsLost':
        effects.smoke(_ship(seat));
        unawaited(sound.fx('wind'));
        _rise(seat, '−${e['count']} ${e['count'] == 1 ? 'Karte' : 'Karten'}', art: 'zeichen/karten-verboten', good: false);
        await _wait(1.5);
      case 'converted':
        effects.sparkle(_ship(seat));
        unawaited(sound.fx('funkeln'));
        _rise(seat, '${e['amount']} getauscht', art: 'waren/${goodArt[Good.values.byName(e['to'] as String)]}-1');
        await _wait(1.5);
      case 'mustSkip':
        unawaited(sound.fx('verlust', volume: .6));
        _rise(seat, 'eine Runde Pause', art: 'zeichen/sanduhr', good: false);
        await _wait(1.4);
      case 'again':
        effects.wind(_ship(seat));
        unawaited(sound.fx('wind'));
        _rise(seat, 'noch einmal!', art: 'zeichen/pfeil');
        await _wait(1.6);
      case 'gambled':
        final won = e['won'] == true;
        won ? effects.gold(_ship(seat)) : effects.smoke(_ship(seat));
        unawaited(sound.fx(won ? 'muenzen' : 'verlust'));
        unawaited(sound.sting(won ? 'treasure' : 'loss'));
        await _wait(1.6);
      case 'fight':
        await _fight(seat, e['figure'] as String);
      case 'escaped':
        effects.wind(_ship(seat));
        unawaited(sound.sting('escaped'));
        _rise(seat, 'entkommen!', art: 'zeichen/feluke');
        await _wait(1.6);
      case 'defeated':
        await _defeat(seat, e['figure'] as String);
      case 'died':
        await _die(seat);
      case 'challenged':
        final a = stage.ships[seat]?.at, b = stage.ships[e['target'] as int]?.at;
        if (a != null && b != null) _fly((a + b) / 2, distance: 10);
        unawaited(sound.fx('schwert'));
        unawaited(sound.sting('danger'));
        unawaited(sound.play('duel'));
        banner = (text: 'Zweikampf!', seat: seat);
        if (_heard(seat) || e['target'] == s.you) unawaited(_tell('zweikampf'));
        notifyListeners();
        await _wait(1.8);
        banner = null;
      case 'prizeChosen':
        await _wait(.6);
      case 'raised':
        unawaited(sound.fx('karte'));
        unawaited(sound.fx('schwert', volume: .45));
        if (stage.ships[seat] != null) effects.sparkle(_ship(seat), count: 12);
        await _wait(.9);
      case 'duelWon':
        effects.hit(_ship(e['loser'] as int));
        unawaited(sound.fx('treffer'));
        unawaited(sound.sting(mine ? 'trophy' : 'loss'));
        _rise(seat, 'gewinnt!', art: 'ui/symbole/kampf');
        await _wait(2);
      case 'bought':
        unawaited(sound.fx('muenze_eins'));
        _goodsFloat(seat, Good.values.byName(e['good'] as String), e['amount'] as int);
        await _wait(.8);
      case 'sold':
        effects.gold(_ship(seat));
        unawaited(sound.fx('muenzen'));
        _rise(seat, '+${number(e['money'] as int)}', art: 'zeichen/geldbeutel');
        await _wait(1.2);
      case 'withdrew':
        unawaited(sound.fx('muenze_eins'));
        _rise(seat, '+${number(e['money'] as int)}', art: 'zeichen/geldbeutel');
        await _wait(.7);
      case 'toldStories':
        final from = stage.ships[seat]?.at ?? Offset.zero;
        unawaited(effects.dove(from, from + const Offset(0, -2)));
        unawaited(sound.fx('taube'));
        unawaited(sound.sting('story'));
        _goodsFloat(seat, Good.values.byName(e['good'] as String), e['amount'] as int);
        await _wait(2.2);
      case 'redeemed':
        effects.gold(_ship(seat), count: 90);
        unawaited(sound.fx('muenzen'));
        unawaited(sound.sting('trophy'));
        _rise(seat, '+${number(e['money'] as int)}', art: 'ui/symbole/trophaee');
        await _wait(1.8);
      case 'tradeOffered' || 'tradeDeclined':
        unawaited(sound.fx('papier', volume: .5));
        await _wait(.9);
      case 'traded':
        effects.sparkle(_ship(seat));
        unawaited(sound.fx('muenzen', volume: .7));
        await _wait(1.2);
      case 'timedOut':
        dice.disarm();
        await _wait(.8);
      case 'over':
        final at = plan.toWorld(plan.nodes['basra']!.at);
        _fly(at, distance: 22, seconds: 2);
        if (e['winner'] != null) {
          if (!calm()) effects.fireworks(vm.Vector3(at.dx, 0, at.dy));
          effects.gold(_ship(e['winner'] as int), count: 120);
          unawaited(sound.fx('muenzen'));
          unawaited(_tell(_heard(e['winner'] as int) ? 'sieg' : 'niederlage'));
        }
        await _wait(2.6);
    }
  }

  Future<void> _roll(int seat, int value, bool mine) async {
    final own = mine && _rolledMyself;
    _rolledMyself = false;
    _landed = Completer();
    rolling = true;
    if (own) {
      dice.result = value;
      if (dice.settled) _landed!.complete();
    } else {
      dice.play(value, _random.nextInt(1 << 30));
    }
    notifyListeners();
    // Ohne sichtbare Schale (Fenster im Hintergrund) kommt der Würfel nie an
    await _landed!.future.timeout(const Duration(seconds: 7), onTimeout: () {});
    _landed = null;
    thrown = (seat: seat, value: value);
    unawaited(sound.fx('wurf_liegt', volume: .6));
    notifyListeners();
    await _wait(1.25);
    rolling = false;
    notifyListeners();
  }

  Future<void> _move(int seat, List<String> path, {required bool jump}) async {
    final ship = stage.ships[seat], from = _places[seat];
    // Der Magnetberg hat das Schiff schon hergebracht
    if (jump && from == path.last) return;
    _places[seat] = path.last;
    if (ship == null) return;
    if (jump || from == null) {
      // Strömung, Lotse oder Sturm: Das Schiff verschwindet im Nebel und taucht am Ziel wieder auf
      effects
        ..wind(_ship(seat))
        ..smoke(_ship(seat), dark: false);
      unawaited(sound.fx('wind'));
      ship.showTo = 0;
      await _wait(1.1);
      stage.jumpTo(seat, path.last);
      look(seat);
      await _wait(1.2);
      effects.smoke(_ship(seat), dark: false);
      ship.showTo = 1;
      await _wait(.7);
    } else {
      unawaited(sound.fx('segel'));
      final done = Completer<void>();
      final to = plan.toWorld(plan.nodes[path.last]!.at);
      // Der Blick fährt mit und eilt ein Stück voraus
      calm() || hurry ? _fly(to, distance: 15 + 1.5 * path.length) : stage.rig.flyTo(to, distance: 14 + 1.2 * path.length, yaw: 0, seconds: 1.6, follow: () => Offset.lerp(ship.at, to, .22)!);
      stage.sail(seat, [from, ...path], done.complete, pace: hurry || calm() ? 3 : 1);
      await done.future.timeout(Duration(seconds: 6 + 4 * path.length), onTimeout: () => stage.jumpTo(seat, path.last));
      stage.rig.release();
    }
    if (_heard(seat) && const ['nhill', 'ayr', 'souan', 'bur'].contains(path.last)) unawaited(_tell(path.last));
    effects.splash(_ship(seat), power: jump ? .8 : .35);
    unawaited(sound.fx('platschen', volume: jump ? 1 : .6));
    await _wait(.5);
  }

  /// Der Magnetberg holt alle auf einmal, statt ein Schiff nach dem anderen zu zeigen.
  Future<void> _pull(int seat, List<int> others) async {
    final to = _places[seat];
    if (to == null) return;
    banner = (text: 'Der Magnetberg!', seat: null);
    notifyListeners();
    unawaited(sound.fx('donner'));
    unawaited(sound.sting('danger'));
    for (final o in others) {
      effects.smoke(_ship(o), dark: false);
      stage.ships[o]?.showTo = 0;
    }
    look(seat, distance: 12);
    await _wait(1.3);
    for (final o in others) {
      stage.jumpTo(o, to);
      _places[o] = to;
      effects.splash(_ship(o), power: .8);
      stage.ships[o]?.showTo = 1;
    }
    unawaited(sound.fx('platschen'));
    await _wait(1.4);
    banner = null;
  }

  Future<void> _gain(int seat, Hoard h, {required bool big}) async {
    if (h.money > 0) {
      effects.gold(_ship(seat));
      unawaited(sound.fx('muenzen'));
      _rise(seat, '+${number(h.money)}', art: 'zeichen/geldbeutel');
    }
    for (final MapEntry(key: g, value: n) in h.goods.entries) {
      if (n > 0) _goodsFloat(seat, g, n);
    }
    if (h.trophies.isNotEmpty) _rise(seat, '+${h.trophies.length} ${h.trophies.length == 1 ? 'Trophäe' : 'Trophäen'}', art: 'ui/symbole/trophaee');
    if (h.money == 0) {
      effects.sparkle(_ship(seat));
      unawaited(sound.fx('funkeln'));
    }
    if (big) unawaited(sound.sting('treasure'));
    await _wait(1.5);
  }

  void _goodsFloat(int seat, Good g, int n) => _rise(seat, '+$n', art: 'waren/${goodArt[g]}-1');

  void _lossFloats(int seat, Hoard h) {
    if (h.money > 0) _rise(seat, '−${number(h.money)}', art: 'zeichen/geldbeutel', good: false);
    for (final MapEntry(key: g, value: n) in h.goods.entries) {
      if (n > 0) _rise(seat, '−$n', art: 'waren/${goodArt[g]}-1', good: false);
    }
    if (h.trophies.isNotEmpty) _rise(seat, '−${h.trophies.length} Trophäen', art: 'ui/symbole/trophaee', good: false);
  }

  Future<void> _fight(int seat, String figure) async {
    final at = stage.ships[seat]?.at ?? Offset.zero, node = plan.nodes[stage.plan == null ? '' : _places[seat]];
    _figure = figure;
    _fly(node == null ? at : Offset.lerp(plan.toWorld(node.at), at, .35)!, distance: 9.5, yaw: .18, seconds: 1.2);
    unawaited(sound.sting('danger'));
    unawaited(sound.play(figure.startsWith('pirates') ? 'pirates' : figure, Mood.danger));
    banner = (text: figureName(figure), seat: null);
    if (_heard(seat)) unawaited(_tell(figure.startsWith('pirates') ? 'piraten' : figureArt(figure)));
    notifyListeners();
    await _wait(1);
    stage.figures[figure]?.once('angriff');
    unawaited(sound.fx(figureArt(figure)));
    await _wait(1.4);
    banner = null;
  }

  /// Holt das Schiff ins Bild, falls die Karte gerade woanders steht.
  Future<void> _attend(int seat) async {
    final at = stage.ships[seat]?.at;
    if (at == null || ((at - stage.rig.target).distance < 5 && stage.rig.distance < 20)) return;
    _fly(at, distance: 11, seconds: .9);
    await _wait(.9);
  }

  Future<void> _defeat(int seat, String figure) async {
    await _attend(seat);
    final actor = stage.figures[figure], node = actor?.node.position ?? _ship(seat);
    effects.hit(vm.Vector3(node.x, .4, node.z));
    unawaited(sound.fx('treffer'));
    await _wait(.35);
    if (figure == 'serpent') {
      actor?.once('angriff');
      stage.dive(figure);
      effects.splash(vm.Vector3(node.x, .3, node.z), power: 1.2);
    } else {
      actor?.once('besiegt', hold: true);
    }
    unawaited(sound.fx('niederlage'));
    await _wait(1.6);
    effects.smoke(vm.Vector3(node.x, .2, node.z));
    stage.removeFigure(figure);
    effects.gold(_ship(seat));
    unawaited(sound.sting('trophy'));
    _rise(seat, 'Trophäe!', art: 'trophaeen/${figureArt(figure)}');
    banner = (text: 'Besiegt!', seat: seat);
    unawaited(_tell('besiegt'));
    notifyListeners();
    await _wait(2.2);
    banner = null;
    _figure = null;
  }

  Future<void> _die(int seat) async {
    await _attend(seat);
    if (_figure case final f?) stage.figures[f]?.once('angriff');
    if (!calm()) effects.lightning(_ship(seat));
    unawaited(sound.fx('donner'));
    unawaited(sound.sting('death'));
    if (_heard(seat)) unawaited(_tell('tod'));
    await _wait(.6);
    stage.ships[seat]?.sinkTo = 1;
    unawaited(sound.fx('untergang'));
    effects.splash(_ship(seat), power: 1.6);
    banner = (text: seat == _latest?.you ? 'Deine Feluke sinkt' : '${_latest?.name(seat)} geht unter', seat: seat);
    notifyListeners();
    await _wait(2.8);
    banner = null;
  }

  @override
  void dispose() {
    _gone = true;
    _rest?.cancel();
    dice
      ..onThrown = null
      ..onLost = null
      ..onSettled = null
      ..disarm();
    for (final seat in [...stage.ships.keys]) {
      stage.removeShip(seat);
    }
    stage
      ..markFields(const [])
      ..activeSeat = null;
    super.dispose();
  }
}
