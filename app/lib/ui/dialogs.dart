import 'package:material_ui/material_ui.dart';

import '../app.dart';
import '../game/director.dart';
import '../model.dart';
import '../net/updates.dart';
import '../world/stage.dart' show Quality;
import 'kit.dart';

void showSettings(BuildContext context, {VoidCallback? onLeave}) {
  final app = App.of(context), s = app.settings, below = context;
  showBoard<void>(
    context,
    heading: 'Einstellungen',
    builder: (context) => ListenableBuilder(
      listenable: s,
      builder: (context, _) => Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        spacing: 12,
        children: [
          _Volume('Musik', s.music, 'musik', (v) => s.music = v),
          _Volume('Geräusche', s.effects, 'ton', (v) => s.effects = v),
          _Switch('Erzähler', 'Kurze Sätze an den großen Stellen', s.narrator, (v) => s.narrator = v),
          _Switch('Weniger Bewegung', 'Ohne Kameraflüge, Ruckeln und Blitze', app.calm, (v) => s.calm = v),
          const Text('Grafik', style: strong),
          Row(
            spacing: 6,
            children: [
              for (final (q, text) in const [(Quality.low, 'Einfach'), (Quality.medium, 'Schön'), (Quality.high, 'Prächtig')])
                Expanded(
                  child: Press(
                    onPressed: app.connection != null || s.quality == q
                        ? null
                        : () {
                            s.quality = q;
                            app.loadStage();
                          },
                    selected: s.quality == q,
                    label: 'Grafik $text',
                    builder: (_, over, _) => Container(
                      height: 46,
                      alignment: Alignment.center,
                      decoration: BoxDecoration(color: s.quality == q ? wine : over ? const Color(0xfffff6dc) : const Color(0x55fff6dc), borderRadius: BorderRadius.circular(8), border: Border.all(color: ink, width: 1.8)),
                      child: Text(text, style: strong.copyWith(color: s.quality == q ? cream : ink)),
                    ),
                  ),
                ),
            ],
          ),
          if (app.connection != null) const Hint('Die Grafikstufe lässt sich nur auf dem Startbildschirm ändern.'),
          if (app.updates.found case final update? when app.connection == null)
            GameButton('Update auf ${update.version}', icon: 'runter', tone: Tone.green, onPressed: () {
              Navigator.pop(context);
              showUpdate(below);
            }),
          if (onLeave != null)
            GameButton(app.viewing ? 'Andere Partie ansehen' : 'Zum Startbildschirm', icon: 'startseite', sub: app.viewing ? null : 'Dein Platz bleibt gemerkt', onPressed: () {
              Navigator.pop(context);
              onLeave();
            }),
          Align(
            alignment: Alignment.centerLeft,
            child: Press(onPressed: () => showLicensePage(context: context, applicationName: 'Sindbad'), builder: (_, over, _) => Padding(padding: const EdgeInsets.all(6), child: Text('Lizenzen', style: strong.copyWith(color: wine, decoration: TextDecoration.underline)))),
          ),
        ],
      ),
    ),
  );
}

/// Bietet eine neue Fassung an, lädt sie und stößt die Installation an. Wer ablehnt, wird erst zur nächsten Fassung wieder gefragt.
Future<void> showUpdate(BuildContext context) async {
  final u = App.of(context).updates, version = u.found!.version;
  await showBoard<void>(
    context,
    heading: 'Update verfügbar',
    width: 440,
    builder: (context) => ListenableBuilder(
      listenable: u,
      builder: (context, _) => Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        spacing: 10,
        children: [
          Text('Sindbad $version ist da, du spielst mit ${u.installed}. ${switch (u.step) {
            UpdateStep.offered => 'Der Download ist ${(u.found!.size / 1e6).ceil()} MB groß.',
            UpdateStep.loading => 'Du kannst inzwischen weiterspielen.',
            UpdateStep.ready => 'Das Update ist geladen. Android fragt noch, ob es installiert werden darf.',
          }}', style: body),
          if (u.failure case final failure?) Semantics(liveRegion: true, child: Hint(failure, icon: 'warnung')),
          if (u.step == UpdateStep.loading)
            Semantics(
              label: 'Update wird geladen',
              value: '${(u.progress * 100).floor()} %',
              child: ExcludeSemantics(
                child: Row(
                  spacing: 10,
                  children: [
                    Expanded(
                      child: ClipRRect(
                        borderRadius: BorderRadius.circular(6),
                        child: LinearProgressIndicator(value: u.progress, minHeight: 14, color: wine, backgroundColor: const Color(0x552a1710)),
                      ),
                    ),
                    SizedBox(width: 48, child: Text('${(u.progress * 100).floor()} %', textAlign: TextAlign.end, style: strong)),
                  ],
                ),
              ),
            )
          else
            GameButton(u.step == UpdateStep.ready ? 'Installieren' : 'Herunterladen', icon: 'runter', tone: Tone.green, autofocus: true, onPressed: u.step == UpdateStep.ready ? u.install : u.load),
          GameButton(u.step == UpdateStep.loading ? 'Im Hintergrund laden' : 'Später', icon: 'warten', onPressed: () => Navigator.pop(context)),
        ],
      ),
    ),
  );
  if (u.step == UpdateStep.offered && u.failure == null) await u.postpone();
}

class _Switch extends StatelessWidget {
  const _Switch(this.label, this.note, this.on, this.onChanged);
  final String label, note;
  final bool on;
  final ValueChanged<bool> onChanged;

  @override
  Widget build(BuildContext context) => Row(
    children: [
      Expanded(child: ExcludeSemantics(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [Text(label, style: strong), Text(note, style: body.copyWith(fontSize: 15.5))]))),
      Semantics(
        toggled: on,
        child: Press(onPressed: () => onChanged(!on), label: '$label. $note', radius: 24, builder: (_, _, _) => Image(image: art('ui/schalter-${on ? 'an' : 'aus'}'), width: 80, height: 44)),
      ),
    ],
  );
}

class _Volume extends StatelessWidget {
  const _Volume(this.label, this.value, this.icon, this.onChanged);
  final String label, icon;
  final double value;
  final ValueChanged<double> onChanged;

  @override
  Widget build(BuildContext context) => Row(
    children: [
      SizedBox(width: 92, child: Text(label, style: strong)),
      Expanded(
        child: SliderTheme(
          data: SliderThemeData(trackHeight: 11, activeTrackColor: const Color(0xffd9982a), inactiveTrackColor: const Color(0xff3a2230), thumbColor: wine, overlayColor: const Color(0x33b8322a), trackShape: const RoundedRectSliderTrackShape(), thumbShape: const RoundSliderThumbShape(enabledThumbRadius: 13, elevation: 3)),
          child: Slider(value: value, onChanged: onChanged, semanticFormatterCallback: (v) => '$label ${(v * 100).round()} Prozent'),
        ),
      ),
      RoundButton('$icon-${value > 0 ? 'an' : 'aus'}', value > 0 ? '$label aus' : '$label an', size: 44, onPressed: () => onChanged(value > 0 ? 0 : .7)),
    ],
  );
}

void showLog(BuildContext context, Director d, Snapshot s) => showBoard<void>(
  context,
  heading: 'Logbuch',
  width: 540,
  builder: (context) => ListenableBuilder(
    listenable: d,
    builder: (context, _) => Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        if (d.log.isEmpty) const Text('Noch nichts geschehen. Das Logbuch beginnt, sobald du verbunden bist.', style: body),
        for (final l in d.log.reversed.take(150))
          Padding(
            padding: const EdgeInsets.symmetric(vertical: 4),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Container(margin: const EdgeInsets.only(top: 5, right: 9), width: 12, height: 12, decoration: BoxDecoration(shape: BoxShape.circle, border: Border.all(color: ink, width: 1.5), color: l.seat == null ? Colors.transparent : shipColors[s.seats.where((x) => x.seat == l.seat).firstOrNull?.color])),
                Expanded(child: Text(l.text, style: body)),
              ],
            ),
          ),
      ],
    ),
  ),
);

void showHelp(BuildContext context) {
  Widget part(String heading, String text) => Padding(
    padding: const EdgeInsets.only(bottom: 13),
    child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [Semantics(header: true, child: Text(heading, style: strong.copyWith(fontSize: 19, color: wine))), const SizedBox(height: 2), Text(text, style: body)]),
  );
  showBoard<void>(
    context,
    heading: 'So wird gespielt',
    width: 620,
    builder: (_) => Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        part('Ziel', 'Stehe als Erster mit 1.000.000 Miskhals in Basra. Hinterlegtes Geld zählt mit.'),
        part('Würfeln', 'Greife den Würfel, halte ihn fest, schüttle und wirf ihn in die Schale. Mit der Tastatur: Leertaste halten und loslassen. Statt zu würfeln, darfst du eine grüne Karte ausspielen und deren Zahl ziehen.'),
        part('Fahren', 'Es geht immer den Pfeilen nach. An Gabelungen wählst du den Weg. Die Zahl wird voll ausgefahren, nur in Basra verfällt der Rest.'),
        part('Inseln', 'Auf grünen Inseln ziehst du eine grüne Karte, auf gelben Inseln und in kleinen Häfen eine gelbe. Karten mit Fragezeichen darfst du ablehnen.'),
        part('Handel', 'Kaufe Elfenbein in Nhill, Ambra in Ayr und Diamanten in Souan. Bur führt alle drei, aber teurer. Verkauft wird in Basra. Karten mit Taube bringen in Nhill, Ayr und Souan je eine Ware geschenkt.'),
        part('Ungeheuer', 'Eine 1 ist dein Tod, mit 2 bis 5 entkommst du, mit 6 siegst du. Ein Pärchen genügt zur Flucht. Drilling 6, Straße oder Vierling besiegen das Ungeheuer. Seine Trophäe ist in Basra 250.000 wert.'),
        part('Piraten', 'Bei 1 verlierst du alles an Bord, bei 2 alle Waren, bei 3 Elfenbein und Ambra. Ab 4 entkommst du, mit 6 siegst du. Geld in Basra ist sicher.'),
        part('Zweikampf', 'Triffst du auf eine andere Feluke, darfst du sie mit grünen Karten herausfordern. Beide überbieten sich: Pärchen, zwei Pärchen, Drilling, Straße, Vierling. Wer aufgibt, verliert den vorher genannten Preis.'),
        part('Tod', 'Alles ist verloren, auch das Geld in Basra. Du beginnst neu mit 10.000 Miskhals.'),
        part('Karte bewegen', 'Ziehen verschiebt, Rad oder zwei Finger zoomen, rechte Maustaste oder zwei Finger drehen. Dasselbe können die Knöpfe am rechten Rand.'),
      ],
    ),
  );
}
