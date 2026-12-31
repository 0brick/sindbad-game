import 'package:flutter/services.dart';
import 'package:material_ui/material_ui.dart';

import '../app.dart';
import '../model.dart';
import '../net/address.dart';
import '../net/servers.dart';
import '../texts.dart';
import 'dialogs.dart';
import 'kit.dart';

/// Startbildschirm: Logo, eigene Plätze und die Serverliste
class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final app = App.of(context), servers = app.servers;
    return DecoratedBox(
      decoration: const BoxDecoration(gradient: LinearGradient(begin: Alignment.topCenter, end: Alignment.bottomCenter, colors: [Color(0x99140a06), Color(0x22140a06), Color(0x77140a06)])),
      child: SafeArea(
        child: ListenableBuilder(
          listenable: servers,
          builder: (context, _) => LayoutBuilder(
            builder: (context, box) {
              final wide = box.maxWidth > 980 && box.maxHeight > 560, flat = !wide && isFlat(box.biggest);
              final list = _ServerBoard(servers: servers, grow: wide), seats = servers.seats.isEmpty ? null : _SeatBoard(app);
              final logo = Semantics(header: true, label: 'Sindbad', child: Image(image: art('ui/logo'), width: wide ? 430 : flat ? 230 : 290, excludeFromSemantics: true));
              return Stack(
                children: [
                  if (wide)
                    Padding(
                      padding: const EdgeInsets.fromLTRB(44, 22, 44, 26),
                      child: Row(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          SizedBox(width: 440, child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [logo, if (app.stageFailed) const No3d(), const Spacer(), ?seats])),
                          const Spacer(),
                          SizedBox(width: 520, child: Padding(padding: const EdgeInsets.only(top: 62), child: Align(alignment: Alignment.topCenter, child: list))),
                        ],
                      ),
                    )
                  else if (flat)
                    // Handy im Querformat: eigene Plätze und Server nebeneinander, beide ohne Scrollen erreichbar
                    Padding(
                      padding: const EdgeInsets.symmetric(horizontal: 12),
                      child: Row(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        spacing: 14,
                        children: [
                          Expanded(flex: 5, child: SingleChildScrollView(padding: const EdgeInsets.symmetric(vertical: 10), child: Column(spacing: 8, children: [logo, if (app.stageFailed) const No3d(), ?seats]))),
                          Expanded(flex: 6, child: SingleChildScrollView(padding: const EdgeInsets.fromLTRB(0, 70, 0, 12), child: list)),
                        ],
                      ),
                    )
                  else
                    ListView(padding: const EdgeInsets.fromLTRB(12, 60, 12, 20), children: [Center(child: logo), const SizedBox(height: 8), if (app.stageFailed) const No3d(), if (seats != null) ...[seats, const SizedBox(height: 12)], list]),
                  Positioned(
                    right: 14,
                    top: 10,
                    child: Row(spacing: 8, children: [RoundButton('hilfe', 'Spielregeln', onPressed: () => showHelp(context)), RoundButton('einstellungen', 'Einstellungen', onPressed: () => showSettings(context))]),
                  ),
                ],
              );
            },
          ),
        ),
      ),
    );
  }
}

class No3d extends StatelessWidget {
  const No3d({super.key});

  @override
  Widget build(BuildContext context) => const Padding(
    padding: EdgeInsets.only(top: 12),
    child: Panel(board: Board.dark, child: Hint('Dieses Gerät kann die 3D-Karte nicht zeigen. Das Spiel braucht WebGL 2 im Browser oder eine aktuelle Grafikkarte.', icon: 'warnung', dark: true)),
  );
}

class _SeatBoard extends StatelessWidget {
  const _SeatBoard(this.app);
  final AppState app;

  @override
  Widget build(BuildContext context) => Panel(
    board: Board.wood,
    child: Column(
      mainAxisSize: MainAxisSize.min,
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Semantics(header: true, child: Text('Deine Plätze', style: title.copyWith(color: cream, fontSize: 23))),
        const SizedBox(height: 6),
        ConstrainedBox(
          constraints: const BoxConstraints(maxHeight: 220),
          child: SingleChildScrollView(
            child: Column(
              spacing: 7,
              children: [
                for (final s in app.servers.seats)
                  Row(
                    children: [
                      Expanded(
                        child: Press(
                          onPressed: app.stage == null ? null : () => app.enter(s),
                          label: '${s.title} als ${s.name} weiterspielen, auf ${s.base.authority}',
                          builder: (context, over, _) => Container(
                            padding: const EdgeInsets.fromLTRB(8, 6, 12, 6),
                            decoration: BoxDecoration(color: over ? const Color(0xffffeec4) : const Color(0xffecd8a8), borderRadius: BorderRadius.circular(8), border: Border.all(color: ink, width: 2)),
                            child: Row(
                              children: [
                                Portrait(s.color, size: 46),
                                const SizedBox(width: 10),
                                Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [Text(s.title, maxLines: 1, overflow: TextOverflow.ellipsis, style: strong), Text('${s.name} · ${s.base.authority}', maxLines: 1, overflow: TextOverflow.ellipsis, style: body.copyWith(fontSize: 15))])),
                                const Sym('segeln', size: 34),
                              ],
                            ),
                          ),
                        ),
                      ),
                      const SizedBox(width: 6),
                      RoundButton('schliessen', '${s.title} vergessen', size: 40, onPressed: () => _forget(context, s)),
                    ],
                  ),
              ],
            ),
          ),
        ),
      ],
    ),
  );

  void _forget(BuildContext context, SavedSeat s) => showBoard<void>(
    context,
    heading: 'Platz vergessen?',
    width: 420,
    builder: (context) => Column(
      spacing: 10,
      children: [
        Text('Den Zugang zu „${s.title}“ gibt es nur auf diesem Gerät. Danach kommst du nur zurück, wenn die Spielleitung deinen Platz freigibt.', style: body),
        GameButton('Zugang löschen', tone: Tone.red, icon: 'loeschen', onPressed: () {
          app.servers.forget(s.token);
          Navigator.pop(context);
        }),
      ],
    ),
  );
}

class _ServerBoard extends StatelessWidget {
  const _ServerBoard({required this.servers, required this.grow});
  final Servers servers;
  final bool grow;

  @override
  Widget build(BuildContext context) {
    final rows = [for (final e in servers.entries) _ServerRow(servers, e, key: ObjectKey(e))];
    return Panel(
      child: Column(
        mainAxisSize: MainAxisSize.min,
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Row(
            children: [
              Expanded(child: Semantics(header: true, child: const Text('Server', style: title))),
              Tooltip(
                message: 'Alle neu abfragen',
                excludeFromSemantics: true,
                child: Press(onPressed: servers.entries.isEmpty ? null : servers.pingAll, label: 'Alle Server neu abfragen', builder: (_, over, _) => Padding(padding: const EdgeInsets.all(8), child: Text('Neu abfragen', style: strong.copyWith(color: wine, decoration: over ? TextDecoration.underline : null)))),
              ),
            ],
          ),
          const SizedBox(height: 6),
          if (rows.isEmpty)
            const Padding(padding: EdgeInsets.only(bottom: 14), child: Text('Noch kein Server gemerkt. Trage die IP-Adresse oder Domain ein, die dir die Spielleitung genannt hat.', style: body))
          else if (grow)
            Flexible(child: SingleChildScrollView(child: Column(spacing: 8, children: rows)))
          else
            Column(spacing: 8, children: rows),
          const SizedBox(height: 12),
          GameButton('Server hinzufügen', icon: 'plus', tone: rows.isEmpty ? Tone.red : Tone.wood, onPressed: () => editServer(context, servers)),
        ],
      ),
    );
  }
}

class _ServerRow extends StatelessWidget {
  const _ServerRow(this.servers, this.entry, {super.key});
  final Servers servers;
  final ServerEntry entry;

  @override
  Widget build(BuildContext context) {
    final s = servers.status[entry], at = servers.entries.indexOf(entry);
    final (icon, text) = switch (s?.reach) {
      Reach.online => ('verbunden', '${s!.millis} ms${s.encrypted ? '' : ' · unverschlüsselt'}'),
      Reach.offline => ('getrennt', 'nicht erreichbar'),
      Reach.foreign => ('warnung', 'kein Sindbad-Server'),
      Reach.outdated => ('warnung', 'andere Version als diese App'),
      Reach.blocked => ('warnung', 'im Browser gesperrt, siehe Bearbeiten'),
      _ => ('warten', 'wird gefragt …'),
    };
    return Container(
      padding: const EdgeInsets.fromLTRB(12, 9, 10, 10),
      decoration: BoxDecoration(color: const Color(0x66fff6dc), borderRadius: BorderRadius.circular(9), border: Border.all(color: const Color(0xff8a6038), width: 1.5)),
      child: Column(
        children: [
          Row(
            children: [
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(entry.name, maxLines: 1, overflow: TextOverflow.ellipsis, style: strong.copyWith(fontSize: 19)),
                    if (entry.name != entry.address) Text(entry.address, maxLines: 1, overflow: TextOverflow.ellipsis, style: body.copyWith(fontSize: 15.5)),
                    Row(children: [Sym(icon, size: 20), const SizedBox(width: 6), Flexible(child: Text(text, style: body.copyWith(fontSize: 15.5)))]),
                  ],
                ),
              ),
              const SizedBox(width: 8),
              GameButton('Beitreten', wide: false, tone: Tone.green, onPressed: s?.online ?? false ? () => joinGame(context, servers, entry, s!.base!) : null),
            ],
          ),
          Row(
            children: [
              _Small('Bearbeiten', 'umbenennen', () => editServer(context, servers, entry)),
              _Small('Entfernen', 'loeschen', () => servers.remove(entry)),
              const Spacer(),
              if (at > 0) _Small('', 'hoch', () => servers.move(at, at - 1), label: '${entry.name} nach oben'),
              if (at < servers.entries.length - 1) _Small('', 'runter', () => servers.move(at, at + 1), label: '${entry.name} nach unten'),
            ],
          ),
        ],
      ),
    );
  }
}

class _Small extends StatelessWidget {
  const _Small(this.text, this.icon, this.onPressed, {this.label});
  final String text, icon;
  final String? label;
  final VoidCallback onPressed;

  @override
  Widget build(BuildContext context) => Press(
    onPressed: onPressed,
    label: label,
    builder: (_, over, _) => Container(
      constraints: const BoxConstraints(minHeight: 34, minWidth: 34),
      padding: const EdgeInsets.symmetric(horizontal: 5),
      child: Row(mainAxisSize: MainAxisSize.min, children: [Container(padding: const EdgeInsets.all(3), decoration: BoxDecoration(color: faded, borderRadius: BorderRadius.circular(6)), child: Sym(icon, size: 18)), if (text.isNotEmpty) Padding(padding: const EdgeInsets.only(left: 6), child: Text(text, style: strong.copyWith(fontSize: 15.5, decoration: over ? TextDecoration.underline : null)))]),
    ),
  );
}

/// Gesicht im farbigen Rahmen
class Portrait extends StatelessWidget {
  const Portrait(this.color, {super.key, this.size = 56, this.grey = false});
  final String color;
  final double size;
  final bool grey;

  @override
  Widget build(BuildContext context) => ColorFiltered(
    colorFilter: grey ? const ColorFilter.matrix([.3, .5, .1, 0, 0, .3, .5, .1, 0, 0, .3, .5, .1, 0, 0, 0, 0, 0, 1, 0]) : const ColorFilter.mode(Colors.transparent, BlendMode.dst),
    child: SizedBox.square(
      dimension: size,
      child: Stack(fit: StackFit.expand, children: [ClipOval(child: Image(image: art('portraets/$color'), fit: BoxFit.cover, excludeFromSemantics: true)), Image(image: art('portraets/rahmen-$color'), fit: BoxFit.cover, excludeFromSemantics: true)]),
    ),
  );
}

void editServer(BuildContext context, Servers servers, [ServerEntry? old]) {
  final name = TextEditingController(text: old?.name ?? ''), address = TextEditingController(text: old?.address ?? '');
  String? error;
  showBoard<void>(
    context,
    heading: old == null ? 'Server hinzufügen' : 'Server bearbeiten',
    builder: (context) => StatefulBuilder(
      builder: (context, refresh) {
        final parsed = ServerAddress.parse(address.text);
        void save() {
          if (parsed == null) return refresh(() => error = 'Das ist keine gültige Adresse. Beispiele: 192.168.1.20, sindbad.example.org oder 192.168.1.20:9000');
          old == null ? servers.add(name.text, '$parsed') : servers.edit(old, name.text, '$parsed');
          Navigator.pop(context);
        }

        return Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          spacing: 13,
          children: [
            Field('Adresse', address, hint: 'IP oder Domain', autofocus: true, error: error, keyboard: TextInputType.url, onChanged: (_) => refresh(() => error = null), onSubmitted: (_) => save()),
            Field('Name in deiner Liste', name, hint: 'frei wählbar', maxLength: 40, capitals: TextCapitalization.sentences, onSubmitted: (_) => save()),
            const Hint('Ohne Angabe versucht die App bei IP-Adressen den Port 8080, bei Domains zuerst eine verschlüsselte Verbindung.'),
            if (parsed != null && parsed.candidates().every(Servers.blockedByBrowser))
              const Hint('Diese Seite ist verschlüsselt geladen. Der Browser erlaubt von hier keine unverschlüsselten Server. Öffne den Server direkt im Browser oder nutze die App für Windows, Linux oder Android.', icon: 'warnung'),
            GameButton('Speichern', icon: 'bestaetigen', tone: Tone.green, onPressed: save),
          ],
        );
      },
    ),
  );
}

void joinGame(BuildContext context, Servers servers, ServerEntry entry, Uri base) => showBoard<void>(context, heading: 'Beitreten', width: 520, builder: (context) => _JoinForm(servers, base));

class _JoinForm extends StatefulWidget {
  const _JoinForm(this.servers, this.base);
  final Servers servers;
  final Uri base;

  @override
  State<_JoinForm> createState() => _JoinFormState();
}

class _JoinFormState extends State<_JoinForm> {
  late final _app = App.of(context);
  late final _name = TextEditingController(text: _app.settings.name);
  final _code = TextEditingController();
  Json? _table;
  String? _error, _color;
  int? _seat;
  bool _busy = false;

  String get _plain => _code.text.replaceAll('-', '');

  Future<void> _try(Future<void> Function() run) async {
    if (_busy) return;
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      await run();
    } on ApiFailure catch (e) {
      if (mounted) setState(() => _error = failureText(e.code));
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  void _check() => _try(() async {
    if (_plain.isEmpty) throw const ApiFailure('code_invalid');
    final table = await widget.servers.check(widget.base, _plain);
    if (!mounted) return;
    setState(() {
      _table = table;
      _color = (table['colors'] as List?)?.cast<String>().firstOrNull;
      _seat = ((table['seats'] as List?)?.firstOrNull as Json?)?['seat'] as int?;
    });
  });

  void _join() => _try(() async {
    final seats = (_table!['seats'] as List?)?.cast<Json>(), chosen = seats?.where((s) => s['seat'] == _seat).firstOrNull;
    final name = chosen?['name'] as String? ?? _name.text.trim();
    if (name.isEmpty) return setState(() => _error = 'Trage deinen Namen ein.');
    final seat = await widget.servers.join(widget.base, _plain, title: _table!['title'] as String, name: name, color: chosen?['color'] as String? ?? _color!, seat: chosen == null ? null : _seat);
    if (chosen == null) _app.settings.name = name;
    if (!mounted) return;
    Navigator.pop(context);
    _app.enter(seat);
  });

  @override
  Widget build(BuildContext context) {
    final table = _table;
    if (table == null) {
      return Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        spacing: 13,
        children: [
          const Text('Den Einladungscode bekommst du von der Spielleitung.', style: body),
          Field('Einladungscode', _code, key: const ValueKey('code'), hint: 'ABCD-EFGH', autofocus: true, error: _error, spacing: 3, maxLength: 9, capitals: TextCapitalization.characters, formatters: [CodeFormat()], onSubmitted: (_) => _check()),
          if (widget.base.scheme == 'http') const Hint('Die Verbindung zu diesem Server ist unverschlüsselt. Im eigenen Heimnetz ist das üblich.'),
          GameButton(_busy ? 'Wird geprüft …' : 'Weiter', icon: 'weiter', tone: Tone.green, onPressed: _busy ? null : _check),
        ],
      );
    }
    final colors = (table['colors'] as List?)?.cast<String>(), seats = (table['seats'] as List?)?.cast<Json>();
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      spacing: 13,
      children: [
        Text('Tisch „${table['title']}“', style: strong.copyWith(fontSize: 20)),
        if (colors != null) ...[
          Field('Dein Name', _name, key: const ValueKey('name'), maxLength: 20, autofocus: true, error: _error, capitals: TextCapitalization.words, onSubmitted: (_) => _join()),
          const Text('Deine Feluke', style: strong),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              for (final c in colors) _Choice(selected: c == _color, onTap: () => setState(() => _color = c), color: c, text: colorText[c] ?? c),
            ],
          ),
        ] else ...[
          const Text('Diese Partie läuft schon. Welchen freien Platz übernimmst du?', style: body),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              for (final s in seats ?? const <Json>[]) _Choice(selected: s['seat'] == _seat, onTap: () => setState(() => _seat = s['seat'] as int), color: s['color'] as String, text: s['name'] as String),
            ],
          ),
          if (_error case final e?) Hint(e, icon: 'warnung'),
        ],
        GameButton(_busy ? 'Einen Moment …' : 'An Bord gehen', icon: 'segeln', tone: Tone.green, onPressed: _busy ? null : _join),
      ],
    );
  }
}

class _Choice extends StatelessWidget {
  const _Choice({required this.selected, required this.onTap, required this.color, required this.text});
  final bool selected;
  final VoidCallback onTap;
  final String color, text;

  @override
  Widget build(BuildContext context) => Press(
    onPressed: onTap,
    selected: selected,
    label: text,
    builder: (_, over, _) => Container(
      width: 84,
      padding: const EdgeInsets.fromLTRB(4, 7, 4, 6),
      decoration: BoxDecoration(color: selected ? const Color(0xfffff6dc) : over ? const Color(0x88fff6dc) : Colors.transparent, borderRadius: BorderRadius.circular(9), border: Border.all(color: selected ? wine : const Color(0xff8a6038), width: selected ? 3 : 1.5)),
      child: Column(children: [Portrait(color, size: 58), Text(text, maxLines: 1, overflow: TextOverflow.ellipsis, style: strong.copyWith(fontSize: 16)), if (selected) const Sym('bestaetigen', size: 18) else const SizedBox(height: 18)]),
    ),
  );
}

/// Großbuchstaben und Ziffern, mit Bindestrich nach vier Zeichen
class CodeFormat extends TextInputFormatter {
  static String show(String code) {
    var s = code.toUpperCase().replaceAll(RegExp('[^A-Z0-9]'), '');
    if (s.length > 8) s = s.substring(0, 8);
    return s.length > 4 ? '${s.substring(0, 4)}-${s.substring(4)}' : s;
  }

  @override
  TextEditingValue formatEditUpdate(TextEditingValue old, TextEditingValue next) {
    final s = show(next.text);
    return TextEditingValue(text: s, selection: TextSelection.collapsed(offset: s.length));
  }
}
