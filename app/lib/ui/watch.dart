import 'dart:math' as math;

import 'package:material_ui/material_ui.dart';

import '../app.dart';
import '../game/director.dart';
import '../net/connection.dart';
import '../net/servers.dart';
import '../rules.dart';
import 'cards.dart';
import 'game_screen.dart';
import 'home.dart';
import 'kit.dart';
import 'lobby.dart';
import 'panels.dart';

/// Übersicht einer Partie für alle im Raum, etwa am Fernseher: Code eingeben, Wartebereich, dann Karte und alle Spieler.
class WatchView extends StatelessWidget {
  const WatchView(this.app, {super.key});
  final AppState app;

  @override
  Widget build(BuildContext context) {
    final c = app.connection, d = app.director;
    return Enlarged(
      child: ListenableBuilder(
        listenable: Listenable.merge([c, d]),
        builder: (context, _) => Morph(
          ms: 420,
          child: switch (c?.snapshot?.status) {
            null => WatchForm(app, key: const ValueKey('code')),
            _ when c!.link == Link.ended => WatchForm(app, key: const ValueKey('code')),
            'lobby' => WatchLobby(c, key: const ValueKey('hafen')),
            _ => WatchScreen(c, d!, app, key: const ValueKey('partie')),
          },
        ),
      ),
    );
  }
}

/// Vom Sofa aus muss alles größer sein als am Schreibtisch: Auf breiten Bildschirmen wächst die Oberfläche mit der Fläche.
class Enlarged extends StatelessWidget {
  const Enlarged({super.key, required this.child});
  final Widget child;

  static double factor(Size size) => size.width < 900 || size.width < size.height * 1.2 ? 1 : math.min(size.width / 1180, size.height / 664);

  @override
  Widget build(BuildContext context) => LayoutBuilder(
    builder: (context, box) {
      final size = box.biggest / factor(box.biggest);
      return SizedBox.expand(child: FittedBox(child: SizedBox.fromSize(size: size, child: MediaQuery(data: MediaQuery.of(context).copyWith(size: size), child: child))));
    },
  );
}

String watchFailure(String? reason) => switch (reason) {
  'code_invalid' => 'Zu diesem Code läuft keine Partie. Prüfe ihn, oder frage die Spielleitung.',
  'code_renewed' => 'Die Spielleitung hat den Code erneuert. Gib den neuen ein.',
  'rate_limited' => 'Zu viele falsche Codes. Warte eine Viertelstunde.',
  'watch_full' => 'Dieser Partie schauen schon zehn Bildschirme zu. Schließe einen davon.',
  'aborted' => 'Die Spielleitung hat die Partie abgebrochen.',
  'deleted' => 'Die Partie wurde gelöscht.',
  _ => failureText('unreachable'),
};

class WatchForm extends StatefulWidget {
  const WatchForm(this.app, {super.key});
  final AppState app;

  @override
  State<WatchForm> createState() => _WatchFormState();
}

class _WatchFormState extends State<WatchForm> {
  late final _code = TextEditingController(text: CodeFormat.show(widget.app.settings.watchCode));
  bool _short = false;

  void _watch() {
    final code = _code.text.replaceAll('-', '');
    setState(() => _short = code.length < 8);
    if (!_short) widget.app.watch(code);
  }

  @override
  void dispose() {
    _code.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final app = widget.app, c = app.connection, failed = c != null && (c.link == Link.ended || c.neverOpened), busy = c != null && !failed;
    return ColoredBox(
      color: const Color(0x66140a06),
      child: Center(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(14),
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 480),
            child: Column(
              children: [
                Semantics(header: true, label: 'Sindbad', child: Image(image: art('ui/logo'), width: 290, excludeFromSemantics: true)),
                const SizedBox(height: 8),
                if (app.stageFailed)
                  const No3d()
                else
                  Panel(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      spacing: 13,
                      children: [
                        Semantics(header: true, child: const Text('Partie für alle zeigen', style: title)),
                        const Text('Karte und Spieler auf einem großen Bildschirm. Handkarten bleiben geheim, gespielt wird auf den eigenen Geräten.', style: body),
                        Field('Spielcode', _code, hint: 'ABCD-EFGH', autofocus: true, stay: true, error: _short ? 'Der Code hat acht Zeichen.' : failed ? watchFailure(c.endedBecause) : null, spacing: 3, maxLength: 9, capitals: TextCapitalization.characters, formatters: [CodeFormat()], onSubmitted: (_) => _watch()),
                        GameButton(busy ? 'Verbinde …' : 'Partie zeigen', icon: 'ansehen', tone: Tone.green, onPressed: busy ? null : _watch),
                      ],
                    ),
                  ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

/// Wartebereich: Wer ist da, und mit welchem Code kommen die anderen dazu?
class WatchLobby extends StatelessWidget {
  const WatchLobby(this.connection, {super.key});
  final Connection connection;

  @override
  Widget build(BuildContext context) {
    final s = connection.snapshot!, local = const {'localhost', '127.0.0.1'}.contains(connection.base.host);
    return ColoredBox(
      color: const Color(0x66140a06),
      child: Center(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(14),
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 560),
            child: Panel(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Semantics(header: true, child: Text(s.title, style: title)),
                  const SizedBox(height: 4),
                  Text(local ? 'Mitspielen mit diesem Code:' : 'Mitspielen auf ${connection.base.authority} mit diesem Code:', style: body),
                  Text(CodeFormat.show(connection.pass), textAlign: TextAlign.center, style: strong.copyWith(fontSize: 52, letterSpacing: 5, color: wine)),
                  const SizedBox(height: 8),
                  for (final x in s.seats) SeatRow(x, connected: connection.connected.contains(x.seat)),
                  Semantics(liveRegion: true, child: Text(s.seats.isEmpty ? 'Noch ist niemand an Bord.' : 'Bereit: ${s.seats.where((x) => x.ready).length} von ${s.seats.length}. Die Spielleitung startet die Partie.', style: body)),
                  if (connection.link != Link.open) const Padding(padding: EdgeInsets.only(top: 12), child: Hint('Verbindung verloren. Neuer Versuch läuft.', icon: 'getrennt')),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}

/// Die laufende Partie: Karte, alle Spieler, Würfel und Karten, nichts zu bedienen außer der Kamera
class WatchScreen extends StatefulWidget {
  const WatchScreen(this.connection, this.director, this.app, {super.key});
  final Connection connection;
  final Director director;
  final AppState app;

  @override
  State<WatchScreen> createState() => _WatchScreenState();
}

class _WatchScreenState extends State<WatchScreen> {
  bool _resultClosed = false;

  @override
  Widget build(BuildContext context) {
    final c = widget.connection, d = widget.director, app = widget.app, s = d.shown ?? c.snapshot!, g = s.game;
    if (g == null || !d.boardReady) return Waiting('Die Karte dieser Partie wird gezeichnet …', onCancel: app.leave);
    final over = g.phase.type == 'over' && !d.busy, tray = d.rolling || d.dice.flying;
    return LayoutBuilder(
      builder: (context, box) {
        final wide = box.maxWidth >= 900;
        // Links stehen die Spieler. Die Karte rückt daneben, sonst verdecken sie den Hafen an ihrem linken Rand
        d.whole = wide ? (at: const Offset(-8, 0), distance: 66) : (at: Offset.zero, distance: 60);
        final top = TopBar(s: s, d: d, c: c, wide: wide), tools = Tools(app, d, s, small: !wide), camera = CameraButtons(app, d, s, small: !wide);
        final now = tray
            ? SizedBox(key: const ValueKey('schale'), height: wide ? 250 : 200, child: DiceBox(d, s))
            : d.busy
            ? null
            : g.phase.type == 'duel'
            ? Panel(key: const ValueKey('duell'), child: DuelTable(s))
            : g.phase.json['card'] is int
            ? _Pending(g.phase.json['card'] as int, key: ValueKey(g.phase.json['card']))
            : null;
        final scene = Morph(from: const Offset(0, .07), child: now);
        return Stack(
          children: [
            Positioned.fill(child: MapInput(app)),
            Positioned.fill(child: MapLabels(app, d, s)),
            if (wide) ...[
              Positioned(
                left: 12,
                top: 12,
                bottom: 12,
                width: 250,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    tools,
                    const Spacer(),
                    if (!d.opening)
                      for (final x in s.seats)
                        if (!x.removed) Padding(padding: const EdgeInsets.only(top: 7), child: Plaque(s, x, road: true, connected: c.connected.contains(x.seat), onTap: () => d.look(x.seat))),
                  ],
                ),
              ),
              Positioned(right: 12, top: 12, child: camera),
              Positioned(right: 12, bottom: 12, width: 370, child: scene),
              Positioned(left: 270, right: 90, top: 10, child: top),
            ] else
              SafeArea(
                child: Column(
                  children: [
                    Padding(padding: const EdgeInsets.fromLTRB(8, 6, 8, 0), child: Row(children: [tools, const Spacer(), camera])),
                    Crew(s, d, c),
                    top,
                    const Spacer(),
                    Padding(padding: const EdgeInsets.all(6), child: scene),
                  ],
                ),
              ),
            Positioned.fill(child: DrawnCard(d, s, width: wide ? 230 : 180)),
            Positioned.fill(child: Morph(ms: 500, child: over && !_resultClosed ? Result(s, key: const ValueKey('ergebnis'), onClose: () => setState(() => _resultClosed = true), onLeave: app.leave) : null)),
          ],
        );
      },
    );
  }
}

/// Karte, über die gerade jemand nachdenkt. So können alle mitreden.
class _Pending extends StatelessWidget {
  const _Pending(this.card, {super.key});
  final int card;

  @override
  Widget build(BuildContext context) => Panel(
    child: Row(
      children: [
        CardFace(card, width: 104),
        const SizedBox(width: 14),
        Expanded(child: Text(cardById(card).type.text, style: strong)),
      ],
    ),
  );
}
