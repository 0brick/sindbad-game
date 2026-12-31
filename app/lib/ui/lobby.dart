import 'package:material_ui/material_ui.dart';

import '../app.dart';
import '../model.dart';
import '../net/connection.dart';
import '../texts.dart';
import 'dialogs.dart';
import 'home.dart';
import 'kit.dart';

/// Wartebereich vor dem Start
class LobbyScreen extends StatelessWidget {
  const LobbyScreen(this.connection, this.app, {super.key});
  final Connection connection;
  final AppState app;

  @override
  Widget build(BuildContext context) {
    final s = connection.snapshot!, me = s.seat(s.you!), ready = s.seats.where((x) => x.ready).length;
    final flat = isFlat(MediaQuery.sizeOf(context));
    final head = [
      Row(children: [Expanded(child: Semantics(header: true, child: Text(s.title, style: title))), RoundButton('einstellungen', 'Einstellungen', size: 46, onPressed: () => showSettings(context))]),
      const SizedBox(height: 4),
      Text(s.seats.length < 2 ? 'Warte auf Mitspieler. Die Spielleitung startet, sobald alle an Bord sind.' : 'Bereit: $ready von ${s.seats.length}. Die Spielleitung startet die Partie.', style: body),
      const SizedBox(height: 12),
    ];
    final seats = [
      for (var i = 0; i < 5; i++)
        if (s.seats.where((x) => x.seat == i).firstOrNull case final x?) SeatRow(x, mine: i == s.you, connected: connection.connected.contains(i)),
    ];
    final start = GameButton('Zum Start', icon: 'startseite', onPressed: app.leave), quit = GameButton('Platz aufgeben', icon: 'verlassen', onPressed: connection.leaveLobby);
    final buttons = [
      const SizedBox(height: 6),
      GameButton(me.ready ? 'Doch noch nicht bereit' : 'Ich bin bereit', icon: me.ready ? 'warten' : 'bestaetigen', tone: me.ready ? Tone.wood : Tone.green, autofocus: true, onPressed: connection.link == Link.open ? () => connection.setReady(!me.ready) : null),
      const SizedBox(height: 8),
      if (flat) ...[start, const SizedBox(height: 8), quit] else Row(spacing: 8, children: [Expanded(child: start), Expanded(child: quit)]),
      if (connection.link != Link.open) const Padding(padding: EdgeInsets.only(top: 12), child: Hint('Verbindung verloren. Neuer Versuch läuft.', icon: 'getrennt')),
    ];
    Widget column(List<Widget> children) => Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.stretch, children: children);
    return ColoredBox(
      color: const Color(0x66140a06),
      child: SafeArea(
        child: Center(
          child: SingleChildScrollView(
            padding: EdgeInsets.all(flat ? 6 : 14),
            child: ConstrainedBox(
              constraints: BoxConstraints(maxWidth: flat ? 800 : 560),
              // Am Handy stehen die Plätze neben den Knöpfen, damit alle fünf auf einmal zu sehen sind
              child: Panel(
                child: flat
                    ? Row(spacing: 20, children: [Expanded(child: column([...head, ...buttons])), Expanded(child: FittedBox(child: SizedBox(width: 480, child: column(seats))))])
                    : column([...head, ...seats, ...buttons]),
              ),
            ),
          ),
        ),
      ),
    );
  }
}

/// Ein besetzter Platz im Wartebereich
class SeatRow extends StatelessWidget {
  const SeatRow(this.x, {super.key, this.mine = false, required this.connected});
  final SeatInfo x;
  final bool mine, connected;

  @override
  Widget build(BuildContext context) => Semantics(
    label: '${x.name}, ${colorText[x.color]}, ${x.ready ? 'bereit' : 'noch nicht bereit'}${connected ? '' : ', getrennt'}${mine ? ', das bist du' : ''}',
    excludeSemantics: true,
    child: Container(
      height: 76,
      margin: const EdgeInsets.only(bottom: 7),
      padding: const EdgeInsets.fromLTRB(9, 6, 22, 8),
      decoration: sliced('sitz-besetzt', const Size(224, 88), const EdgeInsets.fromLTRB(92, 28, 28, 28)),
      child: Row(
        children: [
          Portrait(x.color, size: 60),
          const SizedBox(width: 22),
          Expanded(child: Text(mine ? '${x.name} (du)' : x.name, maxLines: 1, overflow: TextOverflow.ellipsis, style: strong.copyWith(fontSize: 20))),
          if (!connected) const Sym('getrennt', size: 26),
          const SizedBox(width: 8),
          Text(x.ready ? 'bereit' : 'wartet', style: body.copyWith(fontSize: 16)),
          const SizedBox(width: 6),
          Container(padding: const EdgeInsets.all(4), decoration: BoxDecoration(color: x.ready ? const Color(0xff1f5a35) : faded, borderRadius: BorderRadius.circular(7)), child: Sym(x.ready ? 'bestaetigen' : 'warten', size: 22)),
        ],
      ),
    ),
  );
}

class Waiting extends StatelessWidget {
  const Waiting(this.text, {super.key, required this.onCancel});
  final String text;
  final VoidCallback onCancel;

  @override
  Widget build(BuildContext context) => ColoredBox(
    color: const Color(0x66140a06),
    child: Center(
      child: Padding(
        padding: const EdgeInsets.all(20),
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 380),
          child: Panel(child: Column(mainAxisSize: MainAxisSize.min, spacing: 14, children: [const Sym('segeln', size: 56), Semantics(liveRegion: true, child: Text(text, textAlign: TextAlign.center, style: strong.copyWith(fontSize: 19))), GameButton('Abbrechen', onPressed: onCancel)])),
        ),
      ),
    ),
  );
}

/// Der Platz oder die Partie gibt es nicht mehr.
class Farewell extends StatelessWidget {
  const Farewell(this.connection, this.onDone, {super.key});
  final Connection connection;
  final VoidCallback onDone;

  @override
  Widget build(BuildContext context) => ColoredBox(
    color: const Color(0x99140a06),
    child: Center(
      child: Padding(
        padding: const EdgeInsets.all(20),
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 420),
          child: Panel(
            child: Column(
              mainAxisSize: MainAxisSize.min,
              spacing: 14,
              children: [
                Text(
                  switch (connection.endedBecause) {
                    'aborted' => 'Die Spielleitung hat die Partie abgebrochen.',
                    'deleted' => 'Die Partie wurde gelöscht.',
                    'released' => 'Dein Platz wurde freigegeben. Mit dem Einladungscode kannst du ihn wieder einnehmen.',
                    'removed' => 'Du wurdest von der Partie entfernt.',
                    'left' => 'Du hast den Tisch verlassen.',
                    _ => 'Der Server lässt dich nicht an diesen Platz. Vielleicht wurde er freigegeben, oder der Server ist gerade nicht erreichbar.',
                  },
                  textAlign: TextAlign.center,
                  style: strong.copyWith(fontSize: 19),
                ),
                GameButton('Zum Start', icon: 'startseite', autofocus: true, onPressed: onDone),
              ],
            ),
          ),
        ),
      ),
    ),
  );
}
