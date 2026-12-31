import 'dart:math' as math;

import 'package:material_ui/material_ui.dart';

import '../model.dart';
import '../rules.dart';
import '../texts.dart';
import '../world/plan.dart';
import 'cards.dart';
import 'home.dart';
import 'kit.dart';

/// Was der eigene Platz gerade entscheiden muss. Zeigt nur an, was der Server als erlaubt nennt.
class ActionPanel extends StatelessWidget {
  const ActionPanel(this.s, {super.key, required this.plan, required this.from, required this.act, required this.enabled, this.onFold});
  final Snapshot s;
  final Plan plan;

  /// Wo die eigene Feluke liegt, für die Himmelsrichtung
  final Offset from;
  final void Function(Json) act;
  final bool enabled;

  /// Räumt die Tafel beiseite, damit die Karte frei liegt; `null`, wo es nichts zu sehen gibt
  final VoidCallback? onFold;

  VoidCallback? _go(Json action) => enabled ? () => act(action) : null;
  GameView get g => s.game!;
  PlayerState get me => g.player(s.you!);

  @override
  Widget build(BuildContext context) {
    final phase = g.phase, j = phase.json, card = j['card'] as int?;
    final (heading, content) = switch (phase.type) {
      'turn' => ('Du bist am Zug', [
        const Text('Halte den Würfel fest, schüttle ihn und wirf.', style: body),
        if (s.option('playMoveCard') != null) const Text('Oder tippe auf eine Handkarte und ziehe ihre Zahl.', style: body),
      ]),
      'route' => ('Wohin geht die Fahrt?', [
        Text('${j['steps'] == 1 ? 'Noch ein Feld' : 'Noch ${j['steps']} Felder'}. Tippe auf der Karte auf einen Ring oder wähle hier. Ein Edelstein zeigt, wo die Fahrt endet.', style: body),
        ..._ways('chooseRoute'),
      ]),
      'target' => _carpet ? ('In welche Stadt fliegst du?', [for (final o in s.all('chooseTarget')) _city(o['node'] as String)]) : ('Welcher Feluke folgst du?', _ways('chooseTarget')),
      'offer' => (cardById(card!).type.title, [
        _CardLine(card),
        GameButton(switch (cardById(card).type.type.substring(0, 2)) { '21' => 'Wagnis eingehen', '19' => 'Mitspielen', '20' => 'Handeln', '30' => 'Sesam, öffne dich!', _ => 'Annehmen' }, icon: 'bestaetigen', tone: Tone.green, onPressed: _go({'type': 'acceptCard'})),
        GameButton('Ablehnen', icon: 'schliessen', onPressed: _go({'type': 'declineCard'})),
      ]),
      'risk' => (cardById(card!).type.title, [
        _CardLine(card),
        if (s.option('rollRisk') != null) Text('Wirf den Würfel${cardById(card).type.need == null ? '' : '. Du brauchst mindestens eine ${cardById(card).type.need}'}.', style: strong),
        ..._combos(),
        if (s.option('takeLoss') != null) GameButton('Verlust hinnehmen', icon: 'verlassen', tone: Tone.red, onPressed: _go({'type': 'takeLoss'})),
      ]),
      'fight' => (figureName(j['figure'] as String), [
        Text((j['figure'] as String).startsWith('pirates') ? 'Wirf den Würfel. 1 bis 3 kosten dich Beute, ab 4 entkommst du, mit 6 siegst du.' : 'Wirf den Würfel. Bei 1 stirbst du, ab 2 entkommst du, mit 6 siegst du.', style: strong),
        ..._combos(),
      ]),
      'wish' => ('Was wünschst du dir?', [
        _CardLine(card!),
        for (final (wish, image, text, sub) in [
          ('goods', 'waren/diamant-1', 'Reichtum', switch (g.supply[Good.diamond]!) { 0 => 'Es sind keine Diamanten mehr da', final n => amount(Good.diamond, math.min(3, n)) }),
          ('cards', 'ui/symbole/handkarten', 'Abenteuer', '3 neue Handkarten'),
          ('wind', 'zeichen/wellen', 'Rückenwind', 'Du bist sofort noch einmal am Zug'),
        ])
          _Row(image: image, text: text, sub: sub, onPressed: _go({'type': 'chooseWish', 'wish': wish})),
      ]),
      'dive' => (cardById(card!).type.title, [
        Text((j['found'] as int) == 0 ? 'Wirf den Würfel und tauche hinab.' : 'Im Netz: ${amount(Good.pearl, j['found'] as int)}. Noch ein Tauchgang oder zurück an Bord?', style: strong),
        _CardLine(card),
      ]),
      'stake' => ('Dein Einsatz', [
        _CardLine(card!),
        _GoodsForm(key: const ValueKey('stake'), max: goodsOf(s.option('stake')?['max']), button: 'Setzen', icon: 'wuerfeln', submit: enabled ? (g) => act({'type': 'stake', 'goods': g}) : null),
      ]),
      'merchant' => ('Der Händler', [_CardLine(card!), ..._sell()]),
      'challenge' || 'counter' => ('Zweikampf?', [
        Text(phase.type == 'counter' ? 'Du darfst ${s.name(g.turn)} herausfordern.' : 'Hier liegt noch jemand vor Anker. Fordere ihn heraus und nimm dir einen Preis.', style: body),
        for (final o in s.all('challenge'))
          () {
            final p = g.player(o['seat'] as int);
            return _Row(portrait: s.seat(p.seat).color, text: s.name(p.seat), sub: '${hoardText({'money': p.money, 'goods': {for (final e in p.goods.entries) e.key.name: e.value}, 'trophies': p.trophies})}, ${p.cards} Karten', icon: 'kampf', onPressed: _go({'type': 'challenge', 'seat': p.seat}));
          }(),
        GameButton('Friedlich weiterfahren', icon: 'segeln', onPressed: _go({'type': 'skipChallenge'})),
      ]),
      'prize' => ('Worum kämpfst du?', [
        const Text('Gewinnst du, gehört dir dieser ganze Posten.', style: body),
        for (final o in s.all('choosePrize'))
          () {
            final prize = o['prize'] as String, other = g.player(j['attacker'] == s.you ? j['defender'] as int : j['attacker'] as int), good = Good.values.where((x) => x.name == prize).firstOrNull;
            return _Row(
              image: prize == 'money' ? 'zeichen/geldbeutel' : good != null ? 'waren/${goodArt[good]}-1' : 'trophaeen/${figureArt(prize)}',
              text: prize == 'money' ? '${number(other.money)} Miskhals' : good != null ? amount(good, other.goods[good]!) : 'Trophäe: ${figureName(prize)}',
              onPressed: _go({'type': 'choosePrize', 'prize': prize}),
            );
          }(),
      ]),
      'duel' => ('Zweikampf', [
        DuelTable(s),
        const Text('Lege nach, um zu überbieten.', style: strong),
        ..._combos(type: 'raise'),
        if (s.option('giveUp') != null) GameButton('Aufgeben', icon: 'schliessen', tone: Tone.red, onPressed: _go({'type': 'giveUp'})),
      ]),
      'port' => (placeText(j['city'] as String, 'city'), [if (MediaQuery.sizeOf(context).height > 760) _Scene(j['city'] as String), ..._port(context)]),
      'trade' => ('Ein Angebot', [
        Text('${s.name(j['from'] as int)} bietet dir', style: body),
        _Deal(j['give'], good: true),
        const Text('und möchte dafür', style: body),
        _Deal(j['want'], good: false),
        GameButton('Annehmen', icon: 'bestaetigen', tone: Tone.green, onPressed: _go({'type': 'answerTrade', 'accept': true})),
        GameButton('Ablehnen', icon: 'schliessen', onPressed: _go({'type': 'answerTrade', 'accept': false})),
      ]),
      _ => ('', const <Widget>[]),
    };
    return Panel(
      // Das Pergament bleibt liegen, wenn die nächste Entscheidung kommt; nur was darauf steht, wechselt
      child: Morph(
        at: Alignment.topCenter,
        clip: Clip.hardEdge,
        child: Column(
          key: ValueKey((g.turnNo, phase.type, card, j['city'], j['figure'])),
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Row(
              children: [
                Expanded(child: Semantics(header: true, liveRegion: true, child: Text(heading, style: title))),
                if (onFold != null) RoundButton('runter', 'Tafel einklappen und Wege ansehen', size: 46, autofocus: true, onPressed: onFold),
              ],
            ),
            const SizedBox(height: 8),
            Flexible(child: SingleChildScrollView(padding: const EdgeInsets.all(3), child: Settle(child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, spacing: 9, children: content)))),
            // Bleibt sichtbar, auch wenn die Angebote darüber scrollen
            if (s.option('endTurn') != null) Padding(padding: const EdgeInsets.fromLTRB(3, 10, 3, 0), child: GameButton(switch (phase.type) { 'port' => 'Zug beenden', 'dive' => 'Auftauchen mit ${amount(Good.pearl, j['found'] as int)}', _ => 'Weiterfahren' }, icon: 'segeln', tone: phase.type == 'dive' ? Tone.green : Tone.red, onPressed: _go({'type': 'endTurn'}))),
          ],
        ),
      ),
    );
  }

  /// Der fliegende Teppich bietet Städte an, auch ohne Feluke. Karte 8 und 9 führen immer zu einer hin.
  bool get _carpet => s.all('chooseTarget').any((o) => !g.players.any((p) => p.node == o['node'] && p.seat != s.you && !p.out && !p.dead));

  Widget _city(String node) => _Row(
    image: 'zeichen/feluke',
    text: placeText(node, 'city'),
    sub: 'Hier gibt es ${listing([for (final e in buyPrices[node]!.entries) '${goodText[e.key]!.$2} für ${number(e.value)}'])}',
    onPressed: _go({'type': 'chooseTarget', 'node': node}),
  );

  List<Widget> _ways(String type) => [
    for (final (i, o) in s.all(type).indexed)
      () {
        final node = o['node'] as String, d = plan.spot(node) - from, course = s.courses(plan).elementAtOrNull(i);
        final dir = const ['Osten', 'Südosten', 'Süden', 'Südwesten', 'Westen', 'Nordwesten', 'Norden', 'Nordosten'][((math.atan2(d.dy, d.dx) / (math.pi / 4)).round() + 8) % 8];
        final figure = g.figures.entries.where((f) => f.value == node).firstOrNull?.key, there = g.players.where((p) => p.node == node && p.seat != s.you && !p.out && !p.dead).map((p) => s.name(p.seat)).toList();
        final notes = [if (figure != null) figureName(figure), if (g.treasures[node] != null) 'Schatz', ...there];
        // Was die Farben auf der Karte zeigen, steht hier auch als Text
        final ends = course == null || course.ends.contains(node) ? '' : '\nFahrt endet: ${{for (final e in course.ends) placeText(e, plan.nodes[e]!.kind)}.join(' oder ')}';
        return _Row(image: course == null ? 'zeichen/feluke' : null, lead: course == null ? null : _Band(i), text: 'Nach $dir', sub: '${placeText(node, plan.nodes[node]!.kind)}${notes.isEmpty ? '' : ': ${listing(notes)}'}$ends', onPressed: _go({'type': type, 'node': node}));
      }(),
  ];

  List<Widget> _combos({String type = 'playCombination'}) {
    final all = s.all(type).toList();
    if (all.isEmpty) return const [];
    return [
      if (type == 'playCombination') const Text('Oder spiele Karten aus:', style: body),
      for (final o in all)
        () {
          final combo = (o['combo'] as Map).cast<String, dynamic>(), values = ints(o['cards']).map((id) => cardById(id).value).toList();
          final result = switch (o['result']) { 'defeated' => 'besiegt den Gegner', 'escaped' => 'entkommt', 'loseGoods' => 'kostet alle Waren', 'loseSome' => 'kostet Elfenbein und Ambra', _ => null };
          return _Row(
            lead: Row(mainAxisSize: MainAxisSize.min, children: [for (final v in values) Image(image: art('zeichen/wuerfel-$v'), width: 27, height: 27, excludeFromSemantics: true)]),
            text: '${comboText[combo['kind']]![0].toUpperCase()}${comboText[combo['kind']]!.substring(1)} ${combo['value']}',
            sub: result,
            onPressed: _go({'type': type, 'cards': ints(o['cards'])}),
          );
        }(),
    ];
  }

  List<Widget> _sell() => [
    if (s.option('sell') case final o?)
      _GoodsForm(key: const ValueKey('sell'), max: goodsOf(o['max']), prices: goodsOf(o['prices']), button: 'Verkaufen', icon: 'handel', submit: enabled ? (g) => act({'type': 'sell', 'goods': g}) : null, all: true),
  ];

  List<Widget> _port(BuildContext context) => [
    for (final o in s.all('buy'))
      () {
        final good = Good.values.byName(o['good'] as String);
        return _Buy(key: ValueKey(good), good: good, price: (o['price'] as num).toInt(), max: (o['max'] as num).toInt(), submit: enabled ? (n) => act({'type': 'buy', 'good': good.name, 'amount': n}) : null);
      }(),
    if (s.option('tellStories') case final o?)
      () {
        final doves = ints(o['cards']), good = Good.values.byName(o['good'] as String);
        return _Row(image: 'zeichen/taube', text: 'Geschichten erzählen', sub: '${doves.length} ${doves.length == 1 ? 'Taubenkarte' : 'Taubenkarten'} zeigen, ${amount(good, doves.length)} geschenkt', onPressed: _go({'type': 'tellStories', 'cards': doves}));
      }(),
    ..._sell(),
    if (s.option('redeemTrophies') case final o?)
      _Row(image: 'ui/symbole/trophaee', text: 'Trophäen einlösen', sub: '${number((o['trophies'] as List).length * trophyValue)} Miskhals', onPressed: _go({'type': 'redeemTrophies', 'trophies': o['trophies']})),
    if (s.option('deposit') != null || s.option('withdraw') != null) _Bank(key: const ValueKey('bank'), money: me.money, vault: me.vault, act: enabled ? act : null),
    for (final o in s.all('offerTrade'))
      _Row(portrait: s.seat(o['seat'] as int).color, text: 'Mit ${s.name(o['seat'] as int)} tauschen', sub: 'Noch ${o['left']} ${o['left'] == 1 ? 'Angebot' : 'Angebote'} bei diesem Besuch', onPressed: enabled ? () => _offer(context, o['seat'] as int) : null),
    if (s.options.length == 1) const Text('Hier kannst du gerade nichts kaufen oder verkaufen.', style: body),
  ];

  void _offer(BuildContext context, int seat) {
    final them = g.player(seat);
    var giveMoney = 0, wantMoney = 0;
    final give = {for (final x in Good.values) x: 0}, want = {for (final x in Good.values) x: 0};
    showBoard<void>(
      context,
      heading: 'Tausch mit ${s.name(seat)}',
      width: 540,
      builder: (context) => StatefulBuilder(
        builder: (context, refresh) {
          List<Widget> side(PlayerState p, Map<Good, int> goods, int coins, void Function(int) setCoins) => [
            if (p.money > 0) Amount(label: 'Miskhals', icon: 'zeichen/geldbeutel', value: coins, max: p.money, step: 1000, onChanged: (n) => refresh(() => setCoins(n))),
            for (final x in Good.values)
              if (p.goods[x]! > 0) Amount(label: goodText[x]!.$2, icon: 'waren/${goodArt[x]}-1', value: goods[x]!, max: p.goods[x]!, onChanged: (n) => refresh(() => goods[x] = n)),
          ];
          final ready = (giveMoney > 0 || give.values.any((n) => n > 0)) && (wantMoney > 0 || want.values.any((n) => n > 0));
          Json pack(int m, Map<Good, int> goods) => {'money': m, 'goods': {for (final e in goods.entries) e.key.name: e.value}};
          return Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              const Text('Du gibst', style: strong),
              ...side(me, give, giveMoney, (n) => giveMoney = n),
              const SizedBox(height: 12),
              const Text('Du bekommst', style: strong),
              ...side(them, want, wantMoney, (n) => wantMoney = n),
              const SizedBox(height: 12),
              if (!ready) const Hint('Wähle auf beiden Seiten mindestens etwas aus.'),
              const SizedBox(height: 8),
              GameButton('Angebot machen', icon: 'handel', tone: Tone.green, onPressed: ready
                  ? () {
                      Navigator.pop(context);
                      act({'type': 'offerTrade', 'seat': seat, 'give': pack(giveMoney, give), 'want': pack(wantMoney, want)});
                    }
                  : null),
            ],
          );
        },
      ),
    );
  }
}

class _Scene extends StatelessWidget {
  const _Scene(this.name);
  final String name;

  @override
  Widget build(BuildContext context) => Container(
    foregroundDecoration: BoxDecoration(borderRadius: BorderRadius.circular(7), border: Border.all(color: ink, width: 2.5)),
    clipBehavior: Clip.antiAlias,
    decoration: BoxDecoration(borderRadius: BorderRadius.circular(7)),
    child: AspectRatio(aspectRatio: 3.2, child: Image(image: art('szenen/$name'), fit: BoxFit.cover, excludeFromSemantics: true)),
  );
}

class _CardLine extends StatelessWidget {
  const _CardLine(this.id);
  final int id;

  @override
  Widget build(BuildContext context) => Row(
    crossAxisAlignment: CrossAxisAlignment.start,
    children: [CardFace(id, width: 104), const SizedBox(width: 13), Expanded(child: ExcludeSemantics(child: Text(cardById(id).type.text, style: body.copyWith(fontSize: 18))))],
  );
}

/// Auswahlzeile mit Bild, Text und Erklärung
/// Farbe und Strich eines Wegs, wie er auf der Karte liegt: der erste durchgezogen, der zweite gestrichelt
class _Band extends StatelessWidget {
  const _Band(this.index);
  final int index;

  @override
  Widget build(BuildContext context) => Row(
    mainAxisSize: MainAxisSize.min,
    spacing: 4,
    children: [
      for (final width in index.isEven ? const [42.0] : const [19.0, 19.0]) Container(width: width, height: 13, decoration: BoxDecoration(color: courseColors[index % 2], border: Border.all(color: ink, width: 1.6), borderRadius: BorderRadius.circular(3))),
    ],
  );
}

class _Row extends StatelessWidget {
  const _Row({required this.text, required this.onPressed, this.sub, this.image, this.icon, this.portrait, this.lead});
  final String text;
  final String? sub, image, icon, portrait;
  final Widget? lead;
  final VoidCallback? onPressed;

  @override
  Widget build(BuildContext context) => Press(
    onPressed: onPressed,
    label: '$text${sub == null ? '' : ', $sub'}',
    builder: (context, over, down) => AnimatedOpacity(
      duration: pace(context, 160),
      opacity: onPressed == null ? .55 : 1,
      child: AnimatedContainer(
        duration: pace(context, 130),
        constraints: const BoxConstraints(minHeight: 52),
        padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
        decoration: BoxDecoration(
          color: down ? const Color(0xffe2c480) : over ? const Color(0xfffff6dc) : const Color(0x77fff6dc),
          borderRadius: BorderRadius.circular(8),
          border: Border.all(color: over ? wine : const Color(0xff6b4a33), width: 2),
        ),
        child: Row(
          children: [
            if (portrait != null) Portrait(portrait!, size: 42),
            if (image != null) SizedBox(width: 42, child: Sym(image!, size: 36)),
            ?lead,
            const SizedBox(width: 10),
            Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, mainAxisSize: MainAxisSize.min, children: [Text(text, style: strong), if (sub != null) Text(sub!, style: body.copyWith(fontSize: 15.5))])),
            if (icon != null) Sym(icon!, size: 28),
          ],
        ),
      ),
    ),
  );
}

/// Gewählte Menge, wenn sich nach einem Handel die Obergrenze ändert: „alles“ bleibt alles, der Rest wird höchstens gekappt.
int _refit(int n, int before, int now) => n == before ? now : math.min(n, now);

String _each(BuildContext context, int price) => Dense.of(context) ? 'je ${number(price)}' : '${number(price)} je Stück';

class _Buy extends StatefulWidget {
  const _Buy({super.key, required this.good, required this.price, required this.max, required this.submit});
  final Good good;
  final int price, max;
  final void Function(int)? submit;

  @override
  State<_Buy> createState() => _BuyState();
}

class _BuyState extends State<_Buy> {
  late int _n = widget.max;

  @override
  void didUpdateWidget(_Buy old) {
    super.didUpdateWidget(old);
    _n = _refit(_n, old.max, widget.max);
  }

  @override
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      Amount(label: goodText[widget.good]!.$2, icon: 'waren/${goodArt[widget.good]}-1', note: _each(context, widget.price), value: _n, max: widget.max, onChanged: (n) => setState(() => _n = n)),
      GameButton(_n == 0 ? 'Kaufen' : 'Kaufen für ${number(_n * widget.price)}', icon: 'geld', tone: Tone.green, onPressed: _n == 0 || widget.submit == null ? null : () => widget.submit!(_n)),
    ],
  );
}

class _GoodsForm extends StatefulWidget {
  const _GoodsForm({super.key, required this.max, required this.button, required this.icon, required this.submit, this.prices, this.all = false});
  final Map<Good, int> max;
  final Map<Good, int>? prices;
  final String button, icon;
  final void Function(Map<String, int>)? submit;
  final bool all;

  @override
  State<_GoodsForm> createState() => _GoodsFormState();
}

class _GoodsFormState extends State<_GoodsForm> {
  late final _n = {for (final g in Good.values) g: widget.all ? widget.max[g]! : 0};

  @override
  void didUpdateWidget(_GoodsForm old) {
    super.didUpdateWidget(old);
    for (final g in Good.values) {
      _n[g] = widget.all ? _refit(_n[g]!, old.max[g]!, widget.max[g]!) : math.min(_n[g]!, widget.max[g]!);
    }
  }

  @override
  Widget build(BuildContext context) {
    final sum = widget.prices == null ? 0 : Good.values.fold(0, (s, g) => s + _n[g]! * widget.prices![g]!), any = _n.values.any((n) => n > 0);
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        for (final g in Good.values)
          if (widget.max[g]! > 0) Amount(label: goodText[g]!.$2, icon: 'waren/${goodArt[g]}-1', note: widget.prices == null ? null : _each(context, widget.prices![g]!), value: _n[g]!, max: widget.max[g]!, onChanged: (n) => setState(() => _n[g] = n)),
        GameButton(sum > 0 ? '${widget.button} für ${number(sum)}' : widget.button, icon: widget.icon, tone: Tone.green, onPressed: any && widget.submit != null ? () => widget.submit!({for (final e in _n.entries) e.key.name: e.value}) : null),
      ],
    );
  }
}

class _Bank extends StatefulWidget {
  const _Bank({super.key, required this.money, required this.vault, required this.act});
  final int money, vault;
  final void Function(Json)? act;

  @override
  State<_Bank> createState() => _BankState();
}

class _BankState extends State<_Bank> {
  late int _in = widget.money, _out = 0;

  @override
  void didUpdateWidget(_Bank old) {
    super.didUpdateWidget(old);
    _in = _refit(_in, old.money, widget.money);
    _out = math.min(_out, widget.vault);
  }

  @override
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      if (widget.money > 0) ...[
        Amount(label: 'Hinterlegen', icon: 'zeichen/truhe', note: 'In Basra ist es sicher', value: _in, max: widget.money, step: 1000, onChanged: (n) => setState(() => _in = n)),
        GameButton('${number(_in)} hinterlegen', onPressed: _in == 0 || widget.act == null ? null : () => widget.act!({'type': 'deposit', 'amount': _in})),
      ],
      if (widget.vault > 0) ...[
        Amount(label: 'Abheben', icon: 'zeichen/geldbeutel', note: '${number(widget.vault)} liegen in Basra', value: _out, max: widget.vault, step: 1000, onChanged: (n) => setState(() => _out = n)),
        GameButton('${number(_out)} abheben', onPressed: _out == 0 || widget.act == null ? null : () => widget.act!({'type': 'withdraw', 'amount': _out})),
      ],
    ],
  );
}

class _Deal extends StatelessWidget {
  const _Deal(this.offer, {required this.good});
  final Object? offer;
  final bool good;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 9),
    decoration: BoxDecoration(color: good ? const Color(0x3a35a35c) : const Color(0x33b8322a), borderRadius: BorderRadius.circular(8), border: Border.all(color: good ? const Color(0xff1f5a35) : wine, width: 2)),
    child: Text(hoardText(offer), style: strong.copyWith(fontSize: 19)),
  );
}

/// Beide Auslagen eines Zweikampfs, auch für Zuschauer
class DuelTable extends StatelessWidget {
  const DuelTable(this.s, {super.key});
  final Snapshot s;

  @override
  Widget build(BuildContext context) {
    final j = s.game!.phase.json;
    return Column(
      children: [
        for (final (seat, cards, prize) in [(j['attacker'] as int, ints(j['attackerCards']), j['attackerPrize'] as String?), (j['defender'] as int, ints(j['defenderCards']), j['defenderPrize'] as String?)])
          Padding(
            padding: const EdgeInsets.only(bottom: 8),
            child: Row(
              children: [
                Portrait(s.seat(seat).color, size: 46),
                const SizedBox(width: 8),
                Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [Text(s.name(seat), maxLines: 1, overflow: TextOverflow.ellipsis, style: strong), Text(prize == null ? 'kämpft um die Ehre' : 'will ${prizeText(prize)}', style: body.copyWith(fontSize: 15))])),
                for (final id in cards) Padding(padding: const EdgeInsets.only(left: 3), child: CardFace(id, width: 44)),
                if (cards.isEmpty) Text('noch nichts gelegt', style: body.copyWith(fontSize: 15)),
              ],
            ),
          ),
      ],
    );
  }
}
