import 'dart:async';
import 'dart:math' as math;

import 'package:flutter/gestures.dart';
import 'package:flutter/services.dart';
import 'package:material_ui/material_ui.dart';
import 'package:vector_math/vector_math.dart' as vm;

import '../app.dart';
import '../game/director.dart';
import '../model.dart';
import '../net/connection.dart';
import '../rules.dart';
import '../texts.dart';
import '../world/dice_tray.dart';
import '../world/rig.dart';
import 'cards.dart';
import 'dialogs.dart';
import 'home.dart';
import 'kit.dart';
import 'lobby.dart';
import 'panels.dart';

/// Die laufende Partie: Karte mit Bedienung, Mitspieler, Handkarten, Entscheidungen
class GameScreen extends StatefulWidget {
  const GameScreen(this.connection, this.director, this.app, {super.key});
  final Connection connection;
  final Director director;
  final AppState app;

  @override
  State<GameScreen> createState() => _GameScreenState();
}

class _GameScreenState extends State<GameScreen> {
  Connection get c => widget.connection;
  Director get d => widget.director;
  bool _resultClosed = false;

  /// Die Gabelung, deren Tafel eingeklappt ist. An der nächsten geht sie wieder auf.
  Object? _folded;

  /// Die Tafel bleibt nach einem Handel bedienbar. Ein Doppelklick soll trotzdem nur einmal kaufen.
  DateTime _acted = DateTime(0);

  void _act(Json action) {
    if (d.busy || DateTime.now().difference(_acted) < const Duration(milliseconds: 450)) return;
    if (!c.act(action)) return;
    _acted = DateTime.now();
    d.stage.markFields(const []);
  }

  /// Sagt der Kamera, welcher Teil des Bildes frei liegt. Ändert er sich an einer Gabelung, rücken die Wege neu ins Bild.
  void _frame(({Offset at, Size share}) free) {
    final rig = d.stage.rig;
    if (rig.free == free) return;
    rig.free = free;
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted && !d.busy && (d.shown?.all('chooseRoute').isNotEmpty ?? false)) d.showWays();
    });
  }

  @override
  void dispose() {
    d.stage.rig.free = Rig.whole;
    super.dispose();
  }

  void _showCard(int id, Snapshot s) {
    final move = s.all('playMoveCard').where((o) => o['cardId'] == id).firstOrNull, card = cardById(id), beside = isFlat(MediaQuery.sizeOf(context));
    showBoard<void>(
      context,
      heading: card.type.title,
      width: beside ? 580 : 440,
      builder: (context) {
        final picture = CardFace(id, width: beside ? 132 : 190);
        final text = [
          Text('Auf der Hand zählt nur der Wert ${card.value}${card.dove ? ' und die Taube' : ''}: zum Ziehen, im Kampf oder im Zweikampf.${card.dove ? ' Mit der Taube erzählst du in Nhill, Ayr und Souan eine Geschichte und bekommst eine Ware geschenkt.' : ''}', style: body),
          if (move != null)
            GameButton('${card.value} ${card.value == 1 ? 'Feld' : 'Felder'} ziehen', icon: 'segeln', tone: Tone.green, onPressed: d.busy || c.waiting
                ? null
                : () {
                    Navigator.pop(context);
                    _act({'type': 'playMoveCard', 'cardId': id});
                  }),
        ];
        return beside
            ? Row(spacing: 18, children: [picture, Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, spacing: 12, children: text))])
            : Column(crossAxisAlignment: CrossAxisAlignment.stretch, spacing: 12, children: [Center(child: picture), ...text]);
      },
    );
  }

  @override
  Widget build(BuildContext context) {
    final s = d.shown ?? c.snapshot!, g = s.game, me = s.you!;
    if (g == null || !d.boardReady) return Waiting('Die Karte dieser Partie wird gezeichnet …', onCancel: widget.app.leave);
    final mine = d.steady && s.myDecision && c.link == Link.open, free = mine && !d.busy, over = g.phase.type == 'over' && !d.busy;
    return LayoutBuilder(
      builder: (context, box) {
        final wide = box.maxWidth >= 900 && box.maxHeight >= 540, flat = isFlat(box.biggest);
        final roll = s.option('rollMove') != null || s.option('rollRisk') != null, tray = d.rolling || d.dice.flying || (mine && roll);
        final trayBox = SizedBox(
          key: const ValueKey('schale'),
          width: double.infinity,
          height: wide ? math.min(320, box.maxHeight * .40) : flat ? box.maxHeight * (g.phase.type == 'turn' || !mine ? .58 : .36) : math.min(270, box.maxHeight * .32),
          child: DiceBox(d, s),
        );
        final fork = g.phase.type == 'route' ? (g.turnNo, g.player(me).node, g.phase.json['steps']) : null, folded = fork != null && fork == _folded;
        final panel = !mine || over
            ? null
            : folded
            ? GameButton('Weg auswählen', key: const ValueKey('klappe'), icon: 'hoch', autofocus: true, onPressed: () => setState(() => _folded = null))
            : ActionPanel(s, key: const ValueKey('tafel'), plan: d.plan, from: d.stage.ships[me]?.at ?? Offset.zero, act: _act, enabled: !d.busy, onFold: fork == null
                  ? null
                  : () {
                      setState(() => _folded = fork);
                      d.showWays();
                    });
        final cards = [for (final id in g.hand) if (!d.played.contains(id)) id], glow = free ? {for (final o in s.all('playMoveCard')) o['cardId'] as int} : const <int>{};
        final hand = Hand(cards: cards, width: wide ? math.max(260, box.maxWidth - 250 - 410 - 60) : box.maxWidth - 24, card: wide ? (box.maxHeight > 760 ? 104 : 84) : 62, glow: glow, onTap: (id) => _showCard(id, s));
        final top = TopBar(s: s, d: d, c: c, wide: wide);
        if (!flat) _frame(Rig.whole);
        // Von unten herein, damit Schale und Tafel aus derselben Richtung kommen wie die Handkarten
        Widget rise(Widget? child) => Morph(from: const Offset(0, .07), child: child);
        if (d.opening) {
          return Morph(ms: 600, child: SafeArea(key: const ValueKey('auftakt'), child: Align(alignment: Alignment.topCenter, child: Padding(padding: const EdgeInsets.only(top: 14), child: top))));
        }
        return Morph(ms: 600, child: Stack(
          key: const ValueKey('partie'),
          children: [
            Positioned.fill(child: MapInput(widget.app, onPick: free ? (node) => _act({'type': g.phase.type == 'target' ? 'chooseTarget' : 'chooseRoute', 'node': node}) : null)),
            Positioned.fill(child: MapLabels(widget.app, d, s)),
            if (wide) ...[
              Positioned(
                left: 12,
                top: 12,
                bottom: 12,
                width: 250,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Tools(widget.app, d, s),
                    const Spacer(),
                    for (final x in s.seats)
                      if (!x.removed) Padding(padding: const EdgeInsets.only(top: 6), child: Plaque(s, x, connected: c.connected.contains(x.seat), onTap: () => d.look(x.seat))),
                  ],
                ),
              ),
              Positioned(right: 12, top: 12, child: CameraButtons(widget.app, d, s)),
              Positioned(left: 270, right: 420, bottom: 8, child: Column(mainAxisSize: MainAxisSize.min, children: [hand, const SizedBox(height: 2), _Cargo(g.player(me))])),
              Positioned(
                right: 12,
                bottom: 12,
                top: 232,
                width: 396,
                child: Column(mainAxisAlignment: MainAxisAlignment.end, children: [rise(tray ? trayBox : null), Flexible(child: rise(panel ?? (g.phase.type == 'duel' && !d.busy ? Panel(key: const ValueKey('duell'), child: DuelTable(s)) : null)))]),
              ),
              Positioned(left: 270, right: 90, top: 10, child: top),
            ] else if (flat)
              Positioned.fill(child: _flat(context, box.biggest, s, tray: tray, trayBox: trayBox, panel: panel, folded: folded, top: top, rise: rise, hand: (width) => Hand(cards: cards, width: width, card: 64, badges: true, glow: glow, onTap: (id) => _showCard(id, s))))
            else
              SafeArea(
                child: Column(
                  children: [
                    Padding(padding: const EdgeInsets.fromLTRB(8, 6, 8, 0), child: Row(children: [Tools(widget.app, d, s, small: true), const Spacer(), CameraButtons(widget.app, d, s, small: true)])),
                    Crew(s, d, c),
                    top,
                    Expanded(child: Column(mainAxisAlignment: MainAxisAlignment.end, children: [rise(tray ? trayBox : null), Flexible(child: Padding(padding: const EdgeInsets.symmetric(horizontal: 6), child: rise(panel)))])),
                    // Auf kleinen Bildschirmen weicht die Hand der Entscheidung; Kombinationen stehen ohnehin in der Tafel
                    rise(panel == null || g.phase.type == 'turn' || box.maxHeight > 760 ? KeyedSubtree(key: const ValueKey('hand'), child: hand) : null),
                    _Cargo(g.player(me), small: true),
                  ],
                ),
              ),
            Positioned.fill(child: DrawnCard(d, s, width: wide ? 230 : flat ? 150 : 180, beside: flat)),
            Positioned.fill(child: Morph(ms: 500, child: over && !_resultClosed ? Result(s, key: const ValueKey('ergebnis'), onClose: () => setState(() => _resultClosed = true), onLeave: widget.app.leave) : null)),
          ],
        ));
      },
    );
  }

  /// Handy im Querformat: links die Mitspieler, unten Hand und eigene Ladung, rechts die Entscheidung. Dazwischen bleibt die Karte frei.
  Widget _flat(BuildContext context, Size view, Snapshot s, {required bool tray, required Widget trayBox, required Widget? panel, required bool folded, required Widget top, required Widget Function(Widget?) rise, required Widget Function(double width) hand}) {
    const crew = 176.0, bar = 42.0, peek = 64.0;
    final g = s.game!, pad = MediaQuery.paddingOf(context), width = view.width - pad.horizontal, height = view.height - pad.vertical, side = (width * .4).clamp(305.0, 350.0);
    // Am Zug sagt die Schale fast alles, eine ganze Tafel nähme nur der Karte den Platz
    final turn = panel != null && g.phase.type == 'turn' && s.option('endTurn') == null;
    final right = turn ? _TurnHint(cards: s.option('playMoveCard') != null, key: const ValueKey('hinweis')) : panel ?? (g.phase.type == 'duel' && !d.busy && width >= 720 ? Panel(key: const ValueKey('duell'), child: Column(mainAxisSize: MainAxisSize.min, children: [DuelTable(s)])) : null);
    final inset = right == null || turn || folded ? 0.0 : side, open = tray || right != null, taken = open && !folded ? side : 0.0, left = pad.left + crew + 14, clear = Rect.fromLTRB(left, pad.top, view.width - pad.right - taken, view.height - pad.bottom - bar - peek);
    _frame((at: (clear.center - view.center(Offset.zero)) / (view.height / 2), share: Size(1.15 * clear.width / view.width, 1.25 * clear.height / view.height)));
    d.whole = (at: Offset.zero, distance: Rig.far);
    final board = Row(
        children: [
          Expanded(
            child: Stack(
              children: [
                Positioned(
                  left: 8,
                  top: 6,
                  bottom: bar + 6,
                  width: crew,
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    spacing: 6,
                    children: [
                      Tools(widget.app, d, s, small: true),
                      // Auf sehr niedrigen Handys rücken fünf Mitspieler zusammen, statt aus dem Bild zu fallen
                      Flexible(
                        child: FittedBox(
                          fit: BoxFit.scaleDown,
                          alignment: Alignment.topLeft,
                          child: Column(spacing: 4, children: [for (final x in s.seats) if (!x.removed && x.seat != s.you) SizedBox(width: crew, child: _Mate(s, x, connected: c.connected.contains(x.seat), onTap: () => d.look(x.seat)))]),
                        ),
                      ),
                    ],
                  ),
                ),
                Positioned(left: crew + 14, right: 0, bottom: 7, child: Center(child: hand(width - crew - 30 - (open ? side : 0)))),
                Positioned(left: 0, right: 0, bottom: 0, height: bar, child: _Cargo(g.player(s.you!), small: true, round: g.round)),
              ],
            ),
          ),
          // Die Spalte schiebt sich herein und nimmt der linken Seite den Platz nach und nach
          AnimatedContainer(
            duration: pace(context, 320),
            curve: Curves.easeInOutCubic,
            width: open ? side : 0,
            child: OverflowBox(
              minWidth: side,
              maxWidth: side,
              alignment: Alignment.centerLeft,
              child: Padding(
                padding: const EdgeInsets.all(5),
                child: Column(
                  mainAxisAlignment: folded || turn || right == null ? MainAxisAlignment.end : MainAxisAlignment.center,
                  children: [
                    rise(tray ? trayBox : null),
                    Flexible(child: rise(right == null || turn ? right : Dense(key: right.key, width: side - 10, height: height - 10 - (tray ? view.height * .36 : 0), child: right))),
                  ],
                ),
              ),
            ),
          ),
        ],
      );
    Widget glide(double left, double right, Widget child) => AnimatedPositioned(duration: pace(context, 320), curve: Curves.easeInOutCubic, left: left < 0 ? null : left, right: right, top: 6, child: child);
    return SafeArea(
      child: Stack(
        children: [
          Positioned.fill(child: board),
          // Nur eine Tafel reicht bis oben. Über der Würfelschale ist Platz für Zeile und Knöpfe
          glide(-1, inset + 8, CameraButtons(widget.app, d, s, small: true, axis: Axis.vertical)),
          glide(crew + 14, inset + 60, top),
        ],
      ),
    );
  }
}

/// Der eigene Zug in einem Satz, unter der Würfelschale
class _TurnHint extends StatelessWidget {
  const _TurnHint({super.key, required this.cards});

  /// Ob sich auch eine Handkarte ziehen lässt
  final bool cards;

  @override
  Widget build(BuildContext context) => Semantics(
    liveRegion: true,
    child: Container(
      margin: const EdgeInsets.fromLTRB(4, 6, 4, 4),
      padding: const EdgeInsets.fromLTRB(16, 7, 16, 9),
      decoration: BoxDecoration(color: const Color(0xe62a1710), borderRadius: BorderRadius.circular(14), border: Border.all(color: gold, width: 1.6)),
      child: Column(mainAxisSize: MainAxisSize.min, children: [Text('Du bist am Zug', style: title.copyWith(fontSize: 21, color: cream)), Text(cards ? 'Würfle oder tippe auf eine Handkarte.' : 'Schüttle den Würfel und lass los.', textAlign: TextAlign.center, style: body.copyWith(fontSize: 16, color: cream))]),
    ),
  );
}

/// Gerade gezogene Karte mit ihrem Text, groß über allem
class DrawnCard extends StatelessWidget {
  const DrawnCard(this.d, this.s, {super.key, required this.width, this.beside = false});
  final Director d;
  final Snapshot s;
  final double width;

  /// Text neben statt unter der Karte, wo die Höhe knapp ist
  final bool beside;

  @override
  Widget build(BuildContext context) => IgnorePointer(
    child: Morph(at: Alignment.center, scale: .9, child: switch (d.card) {
      null => null,
      final card => Center(
        key: ValueKey((card.id, s.version)),
        child: Flex(
          direction: beside ? Axis.horizontal : Axis.vertical,
          mainAxisSize: MainAxisSize.min,
          children: [
            CardReveal(card.id, width: width, still: App.of(context).calm),
            const SizedBox.square(dimension: 10),
            Container(
              constraints: BoxConstraints(maxWidth: beside ? 300 : 440),
              padding: const EdgeInsets.fromLTRB(20, 10, 20, 12),
              decoration: BoxDecoration(color: const Color(0xe62a1710), borderRadius: BorderRadius.circular(12), border: Border.all(color: gold, width: 1.6)),
              child: Semantics(liveRegion: true, child: Text(cardById(card.id).type.text, textAlign: TextAlign.center, style: strong.copyWith(color: cream, fontSize: 18))),
            ),
          ],
        ),
      ),
    }),
  );
}

/// Mitspieler als Leiste auf kleinen Bildschirmen
class Crew extends StatelessWidget {
  const Crew(this.s, this.d, this.c, {super.key});
  final Snapshot s;
  final Director d;
  final Connection c;

  @override
  Widget build(BuildContext context) => SizedBox(
    height: 62,
    child: ListView(
      scrollDirection: Axis.horizontal,
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      children: [
        for (final x in s.seats)
          if (!x.removed) Padding(padding: const EdgeInsets.only(right: 6), child: Plaque(s, x, small: true, connected: c.connected.contains(x.seat), onTap: () => d.look(x.seat))),
      ],
    ),
  );
}

/// Würfelschale mit Beschriftung
class DiceBox extends StatelessWidget {
  const DiceBox(this.d, this.s, {super.key});
  final Director d;
  final Snapshot s;

  @override
  Widget build(BuildContext context) => ListenableBuilder(
    listenable: d.dice,
    builder: (context, _) {
      final t = d.thrown, text = t != null && d.rolling ? '${s.name(t.seat)}: ${t.value}' : d.dice.held ? 'Schütteln und loslassen!' : d.dice.armed ? 'Halten, schütteln, werfen' : '';
      return Stack(
        alignment: Alignment.bottomCenter,
        children: [
          Positioned.fill(child: DiceView(d.dice, label: 'Würfel. Leertaste halten zum Schütteln, loslassen zum Werfen.', onTapped: () => ScaffoldMessenger.maybeOf(context)?..clearSnackBars()..showSnackBar(const SnackBar(duration: Duration(seconds: 3), content: Text('Halte den Würfel fest, schüttle ihn und lass dann los.', style: TextStyle(fontSize: 17)))))),
          IgnorePointer(
            child: Morph(
              child: text.isEmpty ? null : Semantics(
                key: ValueKey(text),
                liveRegion: true,
                child: Container(margin: const EdgeInsets.only(bottom: 4), padding: const EdgeInsets.fromLTRB(16, 4, 16, 6), decoration: BoxDecoration(color: const Color(0xd92a1710), borderRadius: BorderRadius.circular(16), border: Border.all(color: gold, width: 1.6)), child: Text(text, style: strong.copyWith(color: cream, fontSize: t != null && d.rolling ? 22 : 17))),
              ),
            ),
          ),
        ],
      );
    },
  );
}

class TopBar extends StatelessWidget {
  const TopBar({super.key, required this.s, required this.d, required this.c, required this.wide});
  final Snapshot s;
  final Director d;
  final Connection c;
  final bool wide;

  @override
  Widget build(BuildContext context) {
    final g = s.game!, banner = d.banner, phase = g.phase, waiting = !d.telling && !s.myDecision && phase.seat != null;
    final color = switch (banner?.seat == null ? null : s.seat(banner!.seat!).color) { 'blau' => 'blau', 'gruen' => 'gruen', _ => 'rot' };
    final line = c.link != Link.open ? 'Verbindung verloren. Neuer Versuch läuft.' : waiting ? waitingText(phase, s.name(phase.seat!)) : d.telling ? d.caption : '';
    return Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        Morph(
          at: Alignment.topCenter,
          scale: .8,
          ms: 360,
          child: banner == null ? null : Semantics(key: ValueKey(banner.text), liveRegion: true, child: ConstrainedBox(constraints: BoxConstraints(maxWidth: wide ? 520 : 360), child: Ribbon(banner.text, color: color, size: wide ? 29 : 24))),
        ),
        Morph(
          at: Alignment.topCenter,
          child: line.isEmpty ? null : Semantics(
            key: const ValueKey('zeile'),
            liveRegion: true,
            child: Container(
              margin: const EdgeInsets.only(top: 4),
              padding: const EdgeInsets.fromLTRB(14, 5, 8, 6),
              decoration: BoxDecoration(color: const Color(0xd92a1710), borderRadius: BorderRadius.circular(18), border: Border.all(color: const Color(0xffa97b38), width: 1.4)),
              child: Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  if (c.link != Link.open) const Padding(padding: EdgeInsets.only(right: 8), child: Sym('getrennt', size: 22)),
                  Flexible(child: Morph(at: Alignment.center, ms: 200, child: Text(line, key: ValueKey(line), style: strong.copyWith(color: cream)))),
                  if (s.deadline != null && !d.busy) _Clock(s.deadline!),
                  const SizedBox(width: 6),
                  if (d.busy && !d.hurry && c.link == Link.open)
                    Press(
                      onPressed: () => d.hurry = true,
                      label: 'Vorspulen',
                      radius: 16,
                      builder: (_, over, _) => Container(padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3), decoration: BoxDecoration(color: over ? wine : const Color(0xff5b3219), borderRadius: BorderRadius.circular(14)), child: const Sym('schneller', size: 22)),
                    ),
                ],
              ),
            ),
          ),
        ),
        Morph(
          at: Alignment.topCenter,
          ms: 500,
          child: switch (d.narration) {
            null => null,
            final text => Semantics(
              key: ValueKey(text),
              liveRegion: true,
              child: Container(
                constraints: const BoxConstraints(maxWidth: 560),
                margin: const EdgeInsets.fromLTRB(10, 9, 10, 0),
                padding: const EdgeInsets.fromLTRB(18, 7, 18, 9),
                decoration: BoxDecoration(color: const Color(0xc72a1710), borderRadius: BorderRadius.circular(18)),
                child: Text(text, textAlign: TextAlign.center, style: title.copyWith(fontSize: wide ? 21 : 18, height: 1.3, fontWeight: FontWeight.w400, color: const Color(0xffffedc2))),
              ),
            ),
          },
        ),
        Morph(at: Alignment.topCenter, child: s.deadline == null || d.busy || !s.myDecision ? null : Container(key: const ValueKey('uhr'), margin: const EdgeInsets.only(top: 4), padding: const EdgeInsets.fromLTRB(6, 3, 12, 4), decoration: BoxDecoration(color: const Color(0xd92a1710), borderRadius: BorderRadius.circular(16)), child: _Clock(s.deadline!))),
      ],
    );
  }
}

/// Restzeit, bis der Server selbst entscheidet
class _Clock extends StatefulWidget {
  const _Clock(this.deadline);
  final int deadline;

  @override
  State<_Clock> createState() => _ClockState();
}

class _ClockState extends State<_Clock> {
  late final _timer = Timer.periodic(const Duration(seconds: 1), (_) => setState(() {}));

  @override
  void initState() {
    super.initState();
    _timer.isActive;
  }

  @override
  void dispose() {
    _timer.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final left = math.max(0, (widget.deadline - DateTime.now().millisecondsSinceEpoch) ~/ 1000), h = left ~/ 3600, m = left ~/ 60 % 60, sec = '${left % 60}'.padLeft(2, '0');
    return Row(mainAxisSize: MainAxisSize.min, children: [const SizedBox(width: 8), const Sym('warten', size: 20), const SizedBox(width: 4), Text(h > 0 ? '$h Std. $m Min.' : '$m:$sec', style: strong.copyWith(color: left < 20 ? const Color(0xffffb3a0) : gold))]);
  }
}

/// Mitspieler am linken Rand
class Plaque extends StatelessWidget {
  const Plaque(this.s, this.info, {super.key, required this.connected, required this.onTap, this.small = false, this.road = false});
  final Snapshot s;
  final SeatInfo info;
  final bool connected, small;

  /// Zeigt zusätzlich, wie weit es noch bis zur Million ist
  final bool road;
  final VoidCallback onTap;

  static String? stateOf(PlayerState p) => p.out ? 'ausgeschieden' : p.dead ? 'gesunken' : p.skip > 0 ? 'setzt aus' : null;

  static String describe(Snapshot s, SeatInfo info, {required bool connected}) {
    final p = s.game!.player(info.seat), state = stateOf(p), goods = [for (final g in Good.values) if (p.goods[g]! > 0) amount(g, p.goods[g]!)];
    return '${info.name}${info.seat == s.you ? ' (du)' : ''}${s.game!.turn == info.seat && s.game!.phase.type != 'over' ? ', am Zug' : ''}: ${number(p.money)} Miskhals${p.vault > 0 ? ', ${number(p.vault)} in Basra' : ''}${goods.isEmpty ? '' : ', ${goods.join(', ')}'}${p.trophies.isEmpty ? '' : ', ${p.trophies.length} Trophäen'}, ${p.cards} Karten${state == null ? '' : ', $state'}${connected ? '' : ', getrennt'}. Zur Feluke schauen';
  }

  @override
  Widget build(BuildContext context) {
    final p = s.game!.player(info.seat), active = s.game!.turn == info.seat && s.game!.phase.type != 'over';
    final state = stateOf(p);
    return Press(
      onPressed: onTap,
      label: describe(s, info, connected: connected),
      builder: (_, over, _) => AnimatedContainer(
        duration: pace(context, 260),
        curve: Curves.easeInOutCubic,
        width: small ? 152 : active ? 250 : 226,
        padding: EdgeInsets.fromLTRB(5, 4, small ? 8 : 10, 5),
        decoration: BoxDecoration(
          color: active ? const Color(0xfff7e6ba) : over ? const Color(0xf0f0dcae) : const Color(0xd9e6cf9c),
          borderRadius: BorderRadius.circular(32).copyWith(topRight: const Radius.circular(9), bottomRight: const Radius.circular(9)),
          border: Border.all(color: active ? wine : ink, width: active ? 3 : 2),
          boxShadow: const [BoxShadow(color: Color(0x80000000), blurRadius: 8, offset: Offset(0, 3))],
        ),
        child: Row(
          children: [
            Portrait(info.color, size: small ? 42 : 54, grey: p.dead || p.out || !connected),
            const SizedBox(width: 7),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                mainAxisSize: MainAxisSize.min,
                children: [
                  Row(
                    children: [
                      Flexible(child: Text(info.name, maxLines: 1, overflow: TextOverflow.ellipsis, style: strong.copyWith(fontSize: small ? 15 : 17))),
                      if (!connected) const Padding(padding: EdgeInsets.only(left: 4), child: Sym('getrennt', size: 16)),
                      if (p.skip > 0) const Padding(padding: EdgeInsets.only(left: 4), child: Sym('zeichen/sanduhr', size: 16)),
                    ],
                  ),
                  if (small)
                    state == null ? Count(p.money, show: number, style: body.copyWith(fontSize: 14.5)) : Text(state, maxLines: 1, style: body.copyWith(fontSize: 14.5))
                  else ...[
                    state == null ? Count(p.money, show: (n) => '${number(n)}${p.vault > 0 ? ' + ${number(p.vault)}' : ''}', style: body.copyWith(fontSize: 15.5)) : Text(state, maxLines: 1, overflow: TextOverflow.ellipsis, style: body.copyWith(fontSize: 15.5)),
                    FittedBox(
                      fit: BoxFit.scaleDown,
                      child: Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          const Sym('handkarten', size: 17),
                          Text(' ${p.cards}  ', style: strong.copyWith(fontSize: 14)),
                          for (final g in Good.values)
                            if (p.goods[g]! > 0) ...[Sym('waren/${goodArt[g]}-1', size: 17), Text('${p.goods[g]} ', style: strong.copyWith(fontSize: 14))],
                          if (p.trophies.isNotEmpty) ...[const Sym('trophaee', size: 17), Text('${p.trophies.length}', style: strong.copyWith(fontSize: 14))],
                        ],
                      ),
                    ),
                    if (road) Padding(padding: const EdgeInsets.fromLTRB(0, 3, 6, 2), child: _Road(p.money + p.vault, height: 7)),
                  ],
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

/// Eigene Ladung und der Weg zur Million
class _Cargo extends StatelessWidget {
  const _Cargo(this.p, {this.small = false, this.round});
  final PlayerState p;

  /// Steht am Handy mit in der Leiste, dort ist oben kein Platz
  final int? round;
  final bool small;

  /// In der festen Leiste schrumpft eine lange Ladung, statt umzubrechen.
  Widget _fit(Widget child) => round == null ? child : Expanded(child: FittedBox(fit: BoxFit.scaleDown, child: child));

  @override
  Widget build(BuildContext context) {
    final style = strong.copyWith(color: cream, fontSize: small ? 15 : 18), size = small ? 21.0 : 30.0, sum = p.money + p.vault;
    Widget item(String icon, int value, String label) => Tooltip(
      message: label,
      excludeFromSemantics: true,
      child: Semantics(label: '$label: ${number(value)}', excludeSemantics: true, child: Row(mainAxisSize: MainAxisSize.min, children: [Sym(icon, size: size), const SizedBox(width: 4), Count(value, show: number, style: style)])),
    );
    return Container(
      padding: EdgeInsets.fromLTRB(small ? 10 : 18, small ? 5 : 8, small ? 10 : 18, small ? 6 : 9),
      margin: small ? EdgeInsets.zero : null,
      decoration: BoxDecoration(color: const Color(0xf03b2013), borderRadius: small ? BorderRadius.zero : BorderRadius.circular(12), border: Border.all(color: const Color(0xffb98a3c), width: 2)),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          _fit(Wrap(
            alignment: WrapAlignment.center,
            crossAxisAlignment: round == null ? WrapCrossAlignment.start : WrapCrossAlignment.center,
            spacing: small ? 11 : 17,
            runSpacing: 2,
            children: [
              if (round != null) Text('Runde $round', style: body.copyWith(fontSize: 15, color: const Color(0xffe0c48e))),
              item('zeichen/geldbeutel', p.money, 'Miskhals an Bord'),
              if (p.vault > 0) item('startseite', p.vault, 'Miskhals in Basra'),
              for (final g in Good.values) item('waren/${goodArt[g]}-1', p.goods[g]!, goodText[g]!.$2),
              for (final t in p.trophies) Semantics(label: 'Trophäe ${figureName(t)}', child: Sym('trophaeen/${figureArt(t)}', size: size)),
            ],
          )),
          SizedBox(height: round == null ? 5 : 3),
          Semantics(
            label: 'Auf dem Weg zur Million: ${number(sum)} von ${number(goal)} Miskhals',
            child: _Road(sum, width: small ? double.infinity : 420, height: small ? 5 : 7),
          ),
        ],
      ),
    );
  }
}

/// Mitspieler am Handy: Geld neben dem Namen, darunter alles, was sie an Bord haben, und ihr Weg zur Million
class _Mate extends StatelessWidget {
  const _Mate(this.s, this.info, {required this.connected, required this.onTap});
  final Snapshot s;
  final SeatInfo info;
  final bool connected;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final p = s.game!.player(info.seat), active = s.game!.turn == info.seat && s.game!.phase.type != 'over', state = Plaque.stateOf(p);
    Widget count(String icon, int n) => Row(mainAxisSize: MainAxisSize.min, children: [Sym(icon, size: 16), Text(' $n', style: strong.copyWith(fontSize: 13.5, height: 1.1))]);
    return Press(
      onPressed: onTap,
      label: Plaque.describe(s, info, connected: connected),
      builder: (_, over, _) => AnimatedContainer(
        duration: pace(context, 260),
        padding: const EdgeInsets.fromLTRB(4, 3, 8, 4),
        decoration: BoxDecoration(
          color: active ? const Color(0xfff7e6ba) : over ? const Color(0xf0f0dcae) : const Color(0xe0e6cf9c),
          borderRadius: BorderRadius.circular(24).copyWith(topRight: const Radius.circular(8), bottomRight: const Radius.circular(8)),
          border: Border.all(color: active ? wine : ink, width: active ? 2.5 : 1.6),
        ),
        child: Row(
          spacing: 6,
          children: [
            Portrait(info.color, size: 36, grey: p.dead || p.out || !connected),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                mainAxisSize: MainAxisSize.min,
                children: [
                  Row(
                    spacing: 4,
                    children: [
                      Expanded(child: Text(info.name, maxLines: 1, overflow: TextOverflow.ellipsis, style: strong.copyWith(fontSize: 14.5, height: 1.15))),
                      if (!connected) const Sym('getrennt', size: 14),
                      state == null ? Count(p.money, show: number, style: body.copyWith(fontSize: 13.5, height: 1.15)) : Text(state, style: body.copyWith(fontSize: 13.5, height: 1.15)),
                    ],
                  ),
                  const SizedBox(height: 1),
                  SizedBox(
                    height: 17,
                    child: FittedBox(
                      fit: BoxFit.scaleDown,
                      alignment: Alignment.centerLeft,
                      child: Row(spacing: 6, children: [count('handkarten', p.cards), for (final g in Good.values) if (p.goods[g]! > 0) count('waren/${goodArt[g]}-1', p.goods[g]!), if (p.trophies.isNotEmpty) count('trophaee', p.trophies.length)]),
                    ),
                  ),
                  const SizedBox(height: 2),
                  _Road(p.money + p.vault, height: 4),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

/// Balken auf dem Weg zur Million
class _Road extends StatelessWidget {
  const _Road(this.sum, {this.width = double.infinity, required this.height});
  final int sum;
  final double width, height;

  @override
  Widget build(BuildContext context) => ClipRRect(borderRadius: BorderRadius.circular(4), child: SizedBox(width: width, height: height, child: Stack(fit: StackFit.expand, children: [const ColoredBox(color: Color(0xff1c100b)), AnimatedFractionallySizedBox(duration: pace(context, 700), curve: Curves.easeOutCubic, alignment: Alignment.centerLeft, widthFactor: (sum / goal).clamp(.004, 1), child: const ColoredBox(color: gold))])));
}

class Tools extends StatelessWidget {
  const Tools(this.app, this.d, this.s, {super.key, this.small = false});
  final AppState app;
  final Director d;
  final Snapshot s;
  final bool small;

  @override
  Widget build(BuildContext context) => Row(
    mainAxisSize: MainAxisSize.min,
    spacing: 7,
    children: [
      RoundButton('menue', 'Menü', size: small ? 46 : 52, onPressed: () => showSettings(context, onLeave: app.leave)),
      RoundButton('logbuch', 'Logbuch', size: small ? 46 : 52, onPressed: () => showLog(context, d, s)),
      RoundButton('hilfe', 'Spielregeln', size: small ? 46 : 52, onPressed: () => showHelp(context)),
      if (!small) Flexible(child: Padding(padding: const EdgeInsets.only(left: 4), child: FittedBox(fit: BoxFit.scaleDown, child: Text('Runde ${s.game!.round}', style: strong.copyWith(color: cream, fontSize: 18, shadows: onDark))))),
    ],
  );
}

class CameraButtons extends StatelessWidget {
  const CameraButtons(this.app, this.d, this.s, {super.key, this.small = false, this.axis = Axis.horizontal});
  final AppState app;
  final Director d;
  final Snapshot s;
  final bool small;
  final Axis axis;

  @override
  Widget build(BuildContext context) {
    final rig = d.stage.rig, buttons = [
      if (s.you case final me?) RoundButton('zentrieren', 'Zur eigenen Feluke', size: small ? 46 : 48, onPressed: () => d.look(me)),
      RoundButton('ansehen', 'Ganze Karte', size: small ? 46 : 48, onPressed: d.overview),
      if (!small) RoundButton('vergroessern', 'Näher heran', size: 48, onPressed: () => rig.zoom(.72)),
      if (!small) RoundButton('verkleinern', 'Weiter weg', size: 48, onPressed: () => rig.zoom(1.4)),
    ];
    return small ? Flex(direction: axis, mainAxisSize: MainAxisSize.min, spacing: 7, children: buttons) : Wrap(direction: Axis.vertical, spacing: 7, runSpacing: 7, children: buttons);
  }
}

/// Karte schieben, zoomen, drehen und Felder antippen
class MapInput extends StatefulWidget {
  const MapInput(this.app, {super.key, this.onPick});
  final AppState app;
  final void Function(String node)? onPick;

  @override
  State<MapInput> createState() => _MapInputState();
}

class _MapInputState extends State<MapInput> {
  Offset? _last;
  double _scale = 1, _turn = 0;
  final _keys = FocusNode(debugLabel: 'Karte');

  void _keep(Offset at, double scale, double turn) {
    _last = at;
    _scale = scale;
    _turn = turn;
  }

  @override
  void dispose() {
    _keys.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => LayoutBuilder(
    builder: (context, box) {
      final stage = widget.app.stage!, rig = stage.rig, size = box.biggest;
      return Focus(
        focusNode: _keys,
        onKeyEvent: (_, e) {
          if (e is KeyUpEvent) return KeyEventResult.ignored;
          final step = rig.distance * .08;
          switch (e.logicalKey) {
            case LogicalKeyboardKey.arrowLeft: rig.pan(Offset(step, 0));
            case LogicalKeyboardKey.arrowRight: rig.pan(Offset(-step, 0));
            case LogicalKeyboardKey.arrowUp: rig.pan(Offset(0, step));
            case LogicalKeyboardKey.arrowDown: rig.pan(Offset(0, -step));
            case LogicalKeyboardKey.add || LogicalKeyboardKey.numpadAdd: rig.zoom(.85);
            case LogicalKeyboardKey.minus || LogicalKeyboardKey.numpadSubtract: rig.zoom(1.18);
            default: return KeyEventResult.ignored;
          }
          return KeyEventResult.handled;
        },
        child: Semantics(
          label: 'Seekarte. Pfeiltasten verschieben, Plus und Minus zoomen.',
          child: Listener(
            onPointerSignal: (e) {
              if (e is PointerScrollEvent) rig.zoom(math.exp(e.scrollDelta.dy.clamp(-160, 160) * .0014), rig.ground(e.localPosition, size));
            },
            onPointerMove: (e) {
              if (e.buttons == kSecondaryMouseButton) rig.rotate(-e.delta.dx * .006);
            },
            child: GestureDetector(
              behavior: HitTestBehavior.opaque,
              // Als Aktion für Vorleseprogramme verlöre der Tipp im Browser seine Stelle; Ziele stehen dort als Liste in der Tafel
              excludeFromSemantics: true,
              onTapUp: (e) {
                _keys.requestFocus();
                final node = stage.markAt(e.localPosition, size);
                if (node != null) widget.onPick?.call(node);
              },
              onScaleStart: (e) => _keep(e.localFocalPoint, 1, 0),
              onScaleUpdate: (e) {
                final from = rig.ground(_last!, size), to = rig.ground(e.localFocalPoint, size);
                if (from != null && to != null) rig.pan(to - from);
                if (e.pointerCount > 1) {
                  rig
                    ..zoom(_scale / e.scale, to)
                    ..rotate(-(e.rotation - _turn));
                }
                _keep(e.localFocalPoint, e.scale, e.rotation);
              },
            ),
          ),
        ),
      );
    },
  );
}

/// Namen über den Schiffen und aufsteigende Gewinne und Verluste
class MapLabels extends StatelessWidget {
  const MapLabels(this.app, this.d, this.s, {super.key});
  final AppState app;
  final Director d;
  final Snapshot s;

  @override
  Widget build(BuildContext context) => RepaintBoundary(
    child: IgnorePointer(
      child: ExcludeSemantics(
        child: LayoutBuilder(
          builder: (context, box) => ListenableBuilder(
            listenable: app.frame,
            builder: (context, _) {
              final stage = d.stage, size = box.biggest;
              Widget? at(vm.Vector3 p, Widget child) {
                final o = stage.project(p, size);
                return o == null || !size.contains(o) ? null : Positioned(left: o.dx, top: o.dy, child: FractionalTranslation(translation: const Offset(-.5, -.5), child: child));
              }

              return Stack(
                clipBehavior: Clip.hardEdge,
                children: [
                  if (stage.rig.distance < 34)
                    for (final ship in stage.ships.values)
                      if (ship.sunk < .3 && ship.shown > .6 && s.seats.any((x) => x.seat == ship.seat))
                        ?at(
                          vm.Vector3(ship.at.dx, -.05, ship.at.dy + .75),
                          Container(
                            padding: const EdgeInsets.fromLTRB(7, 0, 7, 2),
                            decoration: BoxDecoration(color: const Color(0xcc2a1710), borderRadius: BorderRadius.circular(8), border: Border.all(color: shipColors[s.seat(ship.seat).color]!, width: 1.8)),
                            child: Text(s.name(ship.seat), style: strong.copyWith(color: cream, fontSize: 14)),
                          ),
                        ),
                  for (final f in d.floats)
                    if (stage.time - f.born case final age when age < 2.8)
                      ?at(
                        f.at + vm.Vector3(0, .5 + age * .55, 0),
                        Opacity(
                          opacity: (age < .2 ? age / .2 : (2.8 - age) / .9).clamp(0, 1),
                          child: Row(mainAxisSize: MainAxisSize.min, children: [if (f.art != null) Sym(f.art!, size: 42), const SizedBox(width: 5), Text(f.text, style: title.copyWith(fontSize: 31, color: f.good ? const Color(0xffffe08a) : const Color(0xffffb09c), shadows: const [Shadow(color: ink, blurRadius: 2), Shadow(color: ink, blurRadius: 5), Shadow(color: ink, blurRadius: 9)]))]),
                        ),
                      ),
                ],
              );
            },
          ),
        ),
      ),
    ),
  );
}

class Result extends StatelessWidget {
  const Result(this.s, {super.key, required this.onClose, required this.onLeave});
  final Snapshot s;
  final VoidCallback onClose, onLeave;

  /// Am Handy steht die Rangliste neben Bild und Knöpfen, damit niemand scrollen muss.
  static Widget _columns(List<Widget> head, List<Widget> ranks, List<Widget> buttons, {required bool beside}) {
    Widget column(List<Widget> children) => Column(mainAxisSize: MainAxisSize.min, spacing: 9, crossAxisAlignment: CrossAxisAlignment.stretch, children: children);
    return beside ? Row(spacing: 22, children: [Expanded(child: column([...head, ...buttons])), Expanded(child: column(ranks))]) : column([...head, ...ranks, ...buttons]);
  }

  @override
  Widget build(BuildContext context) {
    final winner = s.game!.phase.json['winner'] as int?, won = winner != null && (s.you == null || winner == s.you), beside = s.you != null && isFlat(MediaQuery.sizeOf(context)), ranks = [...s.game!.players]..sort((a, b) => a.seat == winner ? -1 : b.seat == winner ? 1 : b.worth - a.worth);
    return ColoredBox(
      color: const Color(0x88140a06),
      child: Center(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(14),
          child: ConstrainedBox(
            constraints: BoxConstraints(maxWidth: beside ? 720 : 500),
            child: Panel(
              child: _columns(
                [
                  // Am Fernseher scrollt niemand, dort muss auch der Endstand von fünf Spielern ganz ins Bild
                  Image(image: art(won ? 'ui/sieg' : 'ui/niederlage'), height: s.you == null ? 72 : beside ? 96 : 150, excludeFromSemantics: true),
                  Semantics(header: true, liveRegion: true, child: Text(winner == null ? 'Die Partie endet ohne Sieger' : s.you == null ? '${s.name(winner)} ist die Legende von Basra!' : won ? 'Du bist die Legende von Basra!' : '${s.name(winner)} gewinnt die Partie', textAlign: TextAlign.center, style: title.copyWith(fontSize: beside ? 24 : 30))),
                ],
                [
                  for (final (i, p) in ranks.indexed)
                    Row(
                      children: [
                        SizedBox(width: 30, child: Text('${i + 1}.', style: strong.copyWith(fontSize: 20))),
                        Portrait(s.seat(p.seat).color, size: 42),
                        const SizedBox(width: 9),
                        Expanded(child: Text(s.name(p.seat), maxLines: 1, overflow: TextOverflow.ellipsis, style: strong)),
                        Text(number(p.worth), style: strong),
                      ],
                    ),
                  Text('Gezählt sind Geld, Waren zu den Preisen von Basra und Trophäen.', style: body.copyWith(fontSize: 15)),
                ],
                [
                  GameButton(s.you == null ? 'Andere Partie ansehen' : 'Zum Startbildschirm', icon: 'startseite', tone: Tone.red, onPressed: onLeave),
                  GameButton('Karte ansehen', icon: 'ansehen', onPressed: onClose),
                ],
                beside: beside,
              ),
            ),
          ),
        ),
      ),
    );
  }
}
