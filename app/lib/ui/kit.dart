import 'dart:async';

import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:material_ui/material_ui.dart';

import '../app.dart';

const ink = Color(0xff2a1710), cream = Color(0xfffff3d6), gold = Color(0xfff0c25a), wine = Color(0xff9e2219), faded = Color(0xff6b4a33), night = Color(0xff1c100b);
const shipColors = <String, Color>{'rot': Color(0xffd23b2e), 'blau': Color(0xff3f7fd6), 'gelb': Color(0xffe8b52a), 'gruen': Color(0xff35a35c), 'weiss': Color(0xfff1ece0)};

/// Farben der beiden Wege an einer Gabelung, passend zu `Models.courses` auf der Karte
const courseColors = [Color(0xffffd95e), Color(0xfff546a8)];

const title = TextStyle(fontFamily: 'Aref Ruqaa', fontWeight: FontWeight.w700, fontSize: 26, height: 1.15, color: ink);
const body = TextStyle(fontFamily: 'Alegreya Sans', fontWeight: FontWeight.w500, fontSize: 17, height: 1.3, color: ink);
const strong = TextStyle(fontFamily: 'Alegreya Sans', fontWeight: FontWeight.w700, fontSize: 17, height: 1.25, color: ink);
const onDark = [Shadow(color: Color(0xd0140a06), blurRadius: 5, offset: Offset(0, 1)), Shadow(color: Color(0xc0140a06), blurRadius: 2)];

ThemeData appTheme() => ThemeData(
  colorScheme: ColorScheme.fromSeed(seedColor: const Color(0xffb8322a), surface: const Color(0xffefdcb0), onSurface: ink),
  fontFamily: 'Alegreya Sans',
  scaffoldBackgroundColor: night,
  textSelectionTheme: const TextSelectionThemeData(cursorColor: wine, selectionColor: Color(0x55b8322a), selectionHandleColor: wine),
  tooltipTheme: TooltipThemeData(
    decoration: BoxDecoration(color: const Color(0xf02a1710), borderRadius: BorderRadius.circular(6)),
    textStyle: body.copyWith(color: cream, fontSize: 15),
  ),
);

/// Dauer eines Übergangs; mit „Weniger Bewegung“ keine
Duration pace(BuildContext context, [int ms = 280]) => App.of(context).calm ? Duration.zero : Duration(milliseconds: ms);

/// Blendet um, sobald `child` einen anderen Schlüssel trägt, und zieht dabei die eigene Größe nach, damit die Nachbarn gleiten statt springen.
/// `null` heißt: nichts zeigen. Wechselt nur der Inhalt unter demselben Schlüssel, bleibt er stehen.
class Morph extends StatelessWidget {
  const Morph({super.key, this.child, this.at = Alignment.bottomCenter, this.from = Offset.zero, this.scale = 1, this.clip = Clip.none, this.ms = 280});
  final Widget? child;

  /// Kante, an der alter und neuer Inhalt anliegen
  final Alignment at;

  /// Von hier gleitet der Inhalt herein, in Anteilen seiner Größe
  final Offset from;
  final double scale;
  final Clip clip;
  final int ms;

  static Widget _layer(Widget child, bool gone) => IgnorePointer(
    key: child.key,
    ignoring: gone,
    child: ExcludeSemantics(excluding: gone, child: ExcludeFocus(excluding: gone, child: child)),
  );

  @override
  Widget build(BuildContext context) {
    final time = pace(context, ms), now = child ?? const SizedBox(key: ValueKey('nichts'), width: double.infinity);
    if (time == Duration.zero) return child ?? const SizedBox.shrink();
    return AnimatedSize(
      duration: time,
      curve: Curves.easeInOutCubic,
      alignment: at,
      clipBehavior: clip,
      child: AnimatedSwitcher(
        duration: time,
        switchInCurve: Curves.easeOutCubic,
        switchOutCurve: Curves.easeInCubic,
        layoutBuilder: (current, previous) => _Layers(at: at, children: [for (final p in previous) _layer(p, true), if (current != null) _layer(current, false)]),
        transitionBuilder: (child, a) {
          var moving = child;
          if (scale != 1) moving = ScaleTransition(scale: a.drive(Tween(begin: scale, end: 1)), child: moving);
          if (from != Offset.zero) moving = SlideTransition(position: a.drive(Tween(begin: from, end: Offset.zero)), child: moving);
          return FadeTransition(opacity: a, child: moving);
        },
        child: now,
      ),
    );
  }
}

/// Zieht die eigene Höhe nach, wenn der Inhalt wächst oder schrumpft, damit alles darunter mitgleitet.
class Settle extends StatelessWidget {
  const Settle({super.key, required this.child});
  final Widget child;

  @override
  Widget build(BuildContext context) {
    final time = pace(context);
    return time == Duration.zero ? child : AnimatedSize(duration: time, curve: Curves.easeInOutCubic, alignment: Alignment.topCenter, child: child);
  }
}

/// Liegt übereinander wie ein Stack, ist aber nur so groß wie das letzte Kind. Was ausblendet, hält so keinen Platz frei.
class _Layers extends MultiChildRenderObjectWidget {
  const _Layers({required this.at, required super.children});
  final Alignment at;

  @override
  RenderObject createRenderObject(BuildContext context) => _RenderLayers(at);

  @override
  void updateRenderObject(BuildContext context, _RenderLayers layers) => layers.at = at;
}

class _RenderLayers extends RenderBox with ContainerRenderObjectMixin<RenderBox, StackParentData>, RenderBoxContainerDefaultsMixin<RenderBox, StackParentData> {
  _RenderLayers(this._at);
  Alignment _at;
  set at(Alignment v) {
    if (v == _at) return;
    _at = v;
    markNeedsLayout();
  }

  @override
  void setupParentData(RenderBox child) {
    if (child.parentData is! StackParentData) child.parentData = StackParentData();
  }

  @override
  Size computeDryLayout(BoxConstraints constraints) => lastChild?.getDryLayout(constraints) ?? constraints.smallest;

  @override
  void performLayout() {
    for (var c = firstChild; c != null; c = childAfter(c)) {
      c.layout(constraints, parentUsesSize: true);
    }
    size = lastChild?.size ?? constraints.smallest;
    for (var c = firstChild; c != null; c = childAfter(c)) {
      (c.parentData! as StackParentData).offset = _at.alongOffset(size - c.size as Offset);
    }
  }

  @override
  bool hitTestChildren(BoxHitTestResult result, {required Offset position}) => defaultHitTestChildren(result, position: position);

  @override
  void paint(PaintingContext context, Offset offset) => defaultPaint(context, offset);
}

/// Zahl, die zum neuen Wert hinzählt
class Count extends StatelessWidget {
  const Count(this.value, {super.key, this.style, this.show});
  final int value;
  final TextStyle? style;
  final String Function(int)? show;

  @override
  Widget build(BuildContext context) => TweenAnimationBuilder(
    tween: Tween<double>(end: value.toDouble()),
    duration: pace(context, 700),
    curve: Curves.easeOutCubic,
    builder: (_, v, _) => Text(show?.call(v.round()) ?? '${v.round()}', maxLines: 1, overflow: TextOverflow.ellipsis, style: style),
  );
}

/// Handy im Querformat: breit, aber zu niedrig für die große Ansicht
bool isFlat(Size s) => (s.width < 900 || s.height < 540) && s.width > s.height * 1.25;

/// Verkleinert eine Tafel fürs Handy und sagt ihren Bausteinen, dass sie zusammenrücken sollen.
class Dense extends InheritedWidget {
  Dense({super.key, required double width, required double height, required Widget child})
    : super(child: FittedBox(child: ConstrainedBox(constraints: BoxConstraints(minWidth: width / scale, maxWidth: width / scale, maxHeight: height / scale), child: child)));
  static const scale = .86;
  static bool of(BuildContext context) => context.dependOnInheritedWidgetOfExactType<Dense>() != null;

  @override
  bool updateShouldNotify(Dense old) => false;
}

AssetImage art(String path) => AssetImage('assets/bilder/$path.webp');

/// Lädt Tafeln, Knöpfe und Bildnisse vorab, damit kein Fenster erst nackt erscheint.
Future<void> warmUp() async {
  final all = (await AssetManifest.loadFromAssetBundle(rootBundle)).listAssets();
  await Future.wait([
    for (final path in all)
      for (final image in [
        if (path.startsWith('assets/bilder/ui/') || path.startsWith('assets/bilder/portraets/')) AssetImage(path),
        // Gestreckte Tafeln benutzen eine eigene Auflösung und damit einen eigenen Platz im Bildspeicher
        if (path.startsWith('assets/bilder/ui/') && !path.contains('symbole')) ExactAssetImage(path, scale: 2),
      ])
        () {
          final done = Completer<void>();
          void ready() => done.isCompleted ? null : done.complete();
          image.resolve(ImageConfiguration.empty).addListener(ImageStreamListener((_, _) => ready(), onError: (_, _) => ready()));
          return done.future;
        }(),
  ]);
}

/// Streckbares Bild aus assets/bilder/ui. Die Schnitte stehen in karten.json und sind hier als Rand hinterlegt.
BoxDecoration sliced(String name, Size size, EdgeInsets cut) => BoxDecoration(
  image: DecorationImage(image: ExactAssetImage('assets/bilder/ui/$name.webp', scale: 2), centerSlice: Rect.fromLTRB(cut.left, cut.top, size.width - cut.right, size.height - cut.bottom), filterQuality: FilterQuality.medium),
);

enum Board { parchment, wood, dark }

/// Tafel aus Pergament, Holz oder Nachtblau
class Panel extends StatelessWidget {
  const Panel({super.key, required this.child, this.board = Board.parchment, this.padding});
  final Widget child;
  final Board board;
  final EdgeInsets? padding;

  @override
  Widget build(BuildContext context) => DecoratedBox(
    decoration: sliced(
      switch (board) {
        Board.parchment => 'tafel-pergament',
        Board.wood => 'tafel-holz',
        Board.dark => 'tafel-dunkel',
      },
      const Size(192, 192),
      const EdgeInsets.all(40),
    ),
    child: DefaultTextStyle.merge(
      style: body.copyWith(color: board == Board.parchment ? ink : cream),
      child: Padding(padding: padding ?? (Dense.of(context) ? const EdgeInsets.fromLTRB(22, 18, 22, 18) : const EdgeInsets.fromLTRB(26, 24, 26, 24)), child: child),
    ),
  );
}

class Sym extends StatelessWidget {
  const Sym(this.name, {super.key, this.size = 28});

  /// Pfad unter assets/bilder; ohne Schrägstrich aus ui/symbole
  final String name;
  final double size;

  @override
  Widget build(BuildContext context) => Image(image: art(name.contains('/') ? name : 'ui/symbole/$name'), width: size, height: size, fit: BoxFit.contain, excludeFromSemantics: true, filterQuality: FilterQuality.medium);
}

/// Gemeinsames Verhalten aller Knöpfe: Zeiger, Tastatur, Fokusring, Klick
class Press extends StatefulWidget {
  const Press({super.key, required this.onPressed, required this.builder, this.label, this.selected, this.radius = 14, this.autofocus = false, this.sound = 'knopf'});
  final VoidCallback? onPressed;
  final Widget Function(BuildContext, bool over, bool down) builder;
  final String? label;
  final bool? selected;
  final double radius;
  final bool autofocus;
  final String sound;

  @override
  State<Press> createState() => _PressState();
}

class _PressState extends State<Press> {
  bool _over = false, _down = false, _focus = false;

  void _tap() {
    App.of(context).sound.fx(widget.sound, volume: .5);
    widget.onPressed?.call();
  }

  @override
  Widget build(BuildContext context) {
    final on = widget.onPressed != null;
    return Semantics(
      button: true,
      enabled: on,
      label: widget.label,
      selected: widget.selected,
      excludeSemantics: widget.label != null,
      onTap: on ? _tap : null,
      child: FocusableActionDetector(
        enabled: on,
        autofocus: widget.autofocus,
        mouseCursor: on ? SystemMouseCursors.click : SystemMouseCursors.basic,
        onShowHoverHighlight: (v) => setState(() => _over = v),
        onShowFocusHighlight: (v) => setState(() => _focus = v),
        // Im Browser meldet Flutter die Eingabetaste als eigene Absicht
        actions: {ActivateIntent: CallbackAction<ActivateIntent>(onInvoke: (_) => _tap()), ButtonActivateIntent: CallbackAction<ButtonActivateIntent>(onInvoke: (_) => _tap())},
        child: GestureDetector(
          behavior: HitTestBehavior.opaque,
          onTapDown: on ? (_) => setState(() => _down = true) : null,
          onTapUp: on ? (_) => setState(() => _down = false) : null,
          onTapCancel: on ? () => setState(() => _down = false) : null,
          onTap: on ? _tap : null,
          child: DecoratedBox(
            position: DecorationPosition.foreground,
            decoration: BoxDecoration(
              borderRadius: BorderRadius.circular(widget.radius),
              border: _focus ? Border.all(color: cream, width: 3, strokeAlign: BorderSide.strokeAlignOutside) : null,
              boxShadow: _focus ? const [BoxShadow(color: ink, spreadRadius: 5, blurStyle: BlurStyle.outer, blurRadius: 1)] : null,
            ),
            child: widget.builder(context, _over || _focus, _down),
          ),
        ),
      ),
    );
  }
}

enum Tone { red, green, wood }

class GameButton extends StatelessWidget {
  const GameButton(this.text, {super.key, required this.onPressed, this.tone = Tone.wood, this.icon, this.autofocus = false, this.sub, this.wide = true});
  final String text;
  final String? icon, sub;
  final VoidCallback? onPressed;
  final Tone tone;
  final bool autofocus, wide;

  @override
  Widget build(BuildContext context) => Press(
    onPressed: onPressed,
    autofocus: autofocus,
    builder: (context, over, down) {
      final name = switch (tone) {
        Tone.red => 'rot',
        Tone.green => 'gruen',
        Tone.wood => 'holz',
      };
      final state = onPressed == null
          ? 'gesperrt'
          : down
          ? 'gedrueckt'
          : over
          ? 'darueber'
          : 'normal';
      final style = strong.copyWith(color: cream, fontSize: 18.5, shadows: onDark);
      return AnimatedContainer(
        duration: pace(context, 130),
        constraints: const BoxConstraints(minHeight: 54),
        width: wide ? double.infinity : null,
        padding: EdgeInsets.fromLTRB(26, down ? 11 : 8, 26, down ? 9 : 12),
        decoration: sliced('knopf-$name-$state', const Size(192, 64), const EdgeInsets.symmetric(vertical: 24, horizontal: 28)),
        child: Row(
          mainAxisSize: wide ? MainAxisSize.max : MainAxisSize.min,
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            if (icon != null) Padding(padding: const EdgeInsets.only(right: 9), child: Sym(icon!, size: 26)),
            Flexible(
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Text(text, textAlign: TextAlign.center, style: style),
                  if (sub != null)
                    Text(
                      sub!,
                      textAlign: TextAlign.center,
                      style: style.copyWith(fontSize: 15, fontWeight: FontWeight.w500),
                    ),
                ],
              ),
            ),
          ],
        ),
      );
    },
  );
}

class RoundButton extends StatelessWidget {
  const RoundButton(this.icon, this.label, {super.key, required this.onPressed, this.size = 52, this.badge, this.autofocus = false});
  final String icon, label;
  final VoidCallback? onPressed;
  final double size;
  final String? badge;
  final bool autofocus;

  @override
  Widget build(BuildContext context) => Tooltip(
    message: label,
    excludeFromSemantics: true,
    child: Press(
      onPressed: onPressed,
      label: label,
      radius: size,
      autofocus: autofocus,
      builder: (context, over, down) => SizedBox.square(
        dimension: size,
        child: Stack(
          alignment: const Alignment(0, -.12),
          clipBehavior: Clip.none,
          children: [
            AnimatedContainer(
              duration: pace(context, 130),
              decoration: BoxDecoration(
                image: DecorationImage(
                  image: art(
                    'ui/knopf-rund-${onPressed == null
                        ? 'gesperrt'
                        : down
                        ? 'gedrueckt'
                        : over
                        ? 'darueber'
                        : 'normal'}',
                  ),
                  fit: BoxFit.contain,
                ),
              ),
            ),
            Sym(icon, size: size * .52),
            if (badge != null)
              Positioned(
                right: -4,
                top: -4,
                child: Container(
                  padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 1),
                  decoration: BoxDecoration(
                    color: wine,
                    borderRadius: BorderRadius.circular(10),
                    border: Border.all(color: cream, width: 1.5),
                  ),
                  child: Text(badge!, style: strong.copyWith(color: cream, fontSize: 13)),
                ),
              ),
          ],
        ),
      ),
    ),
  );
}

/// Banner mit gefalteten Enden
class Ribbon extends StatelessWidget {
  const Ribbon(this.text, {super.key, this.color = 'rot', this.size = 27});
  final String text, color;
  final double size;

  @override
  Widget build(BuildContext context) => Container(
    height: 72,
    padding: const EdgeInsets.fromLTRB(82, 4, 82, 18),
    decoration: sliced('band-$color', const Size(320, 72), const EdgeInsets.symmetric(horizontal: 100, vertical: 35)),
    alignment: Alignment.center,
    child: FittedBox(
      child: Text(
        text,
        maxLines: 1,
        style: title.copyWith(color: cream, fontSize: size, shadows: onDark),
      ),
    ),
  );
}

class Field extends StatefulWidget {
  const Field(this.label, this.controller, {super.key, this.hint, this.error, this.onSubmitted, this.onChanged, this.autofocus = false, this.maxLength, this.formatters, this.capitals = TextCapitalization.none, this.keyboard, this.spacing = 0, this.stay = false});
  final String label;
  final String? hint, error;
  final TextEditingController controller;
  final ValueChanged<String>? onSubmitted, onChanged;
  final bool autofocus;
  final int? maxLength;
  final List<TextInputFormatter>? formatters;
  final TextCapitalization capitals;
  final TextInputType? keyboard;
  final double spacing;

  /// Bleibt nach der Eingabetaste im Feld. So lässt sich ein Tippfehler ohne Maus verbessern.
  final bool stay;

  @override
  State<Field> createState() => _FieldState();
}

class _FieldState extends State<Field> {
  final _focus = FocusNode();

  @override
  void initState() {
    super.initState();
    _focus.addListener(() => setState(() {}));
  }

  @override
  void dispose() {
    _focus.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.start,
    mainAxisSize: MainAxisSize.min,
    children: [
      ExcludeSemantics(child: Text(widget.label, style: strong)),
      const SizedBox(height: 3),
      Container(
        constraints: const BoxConstraints(minHeight: 54),
        alignment: Alignment.centerLeft,
        padding: const EdgeInsets.symmetric(horizontal: 15, vertical: 4),
        decoration: sliced(
          'eingabe-${widget.error != null
              ? 'fehler'
              : _focus.hasFocus
              ? 'aktiv'
              : 'normal'}',
          const Size(192, 56),
          const EdgeInsets.all(20),
        ),
        child: Semantics(
          label: widget.label,
          child: TextField(
            controller: widget.controller,
            focusNode: _focus,
            autofocus: widget.autofocus,
            maxLength: widget.maxLength,
            inputFormatters: widget.formatters,
            textCapitalization: widget.capitals,
            keyboardType: widget.keyboard,
            autocorrect: false,
            enableSuggestions: false,
            style: strong.copyWith(fontSize: 19, letterSpacing: widget.spacing),
            decoration: InputDecoration(
              border: InputBorder.none,
              isDense: true,
              counterText: '',
              contentPadding: const EdgeInsets.symmetric(vertical: 11),
              hintText: widget.hint,
              hintStyle: body.copyWith(color: const Color(0xff765840), fontSize: 18),
            ),
            onEditingComplete: widget.stay ? () {} : null,
            onSubmitted: widget.onSubmitted,
            onChanged: widget.onChanged,
          ),
        ),
      ),
      if (widget.error case final e?)
        Padding(
          padding: const EdgeInsets.only(top: 5),
          child: Semantics(
            liveRegion: true,
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Sym('warnung', size: 20),
                const SizedBox(width: 6),
                Expanded(
                  child: Text(e, style: strong.copyWith(color: const Color(0xff8a1a12), fontSize: 16)),
                ),
              ],
            ),
          ),
        ),
    ],
  );
}

/// Menge wählen, mit Knöpfen, Tastatur und „alles“
class Amount extends StatelessWidget {
  const Amount({super.key, required this.label, required this.value, required this.max, required this.onChanged, this.step = 1, this.icon, this.note});
  final String label;
  final String? icon, note;
  final int value, max, step;
  final ValueChanged<int> onChanged;

  @override
  Widget build(BuildContext context) {
    // Am Handy zählt jede Zeile: Beschriftung und Knöpfe müssen nebeneinander passen
    final dense = Dense.of(context);
    Widget button(String sym, String text, int to) => Press(
      onPressed: to == value ? null : () => onChanged(to),
      label: '$label: $text',
      builder: (context, over, _) => AnimatedOpacity(
        duration: pace(context, 130),
        opacity: to == value ? .35 : 1,
        child: AnimatedContainer(
          duration: pace(context, 130),
          width: 44,
          height: 44,
          alignment: Alignment.center,
          decoration: BoxDecoration(
            color: over ? const Color(0xff7a4a26) : const Color(0xff5b3219),
            borderRadius: BorderRadius.circular(9),
            border: Border.all(color: ink, width: 2),
          ),
          child: Sym(sym, size: 22),
        ),
      ),
    );
    return Padding(
      padding: EdgeInsets.symmetric(vertical: dense ? 0 : 4),
      // In schmalen Fenstern und bei großer Schrift rutschen die Knöpfe unter die Beschriftung
      child: Wrap(
        alignment: WrapAlignment.spaceBetween,
        crossAxisAlignment: WrapCrossAlignment.center,
        runSpacing: 3,
        children: [
          Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              if (icon != null && !(dense && step > 1)) Padding(padding: EdgeInsets.only(right: dense ? 6 : 9), child: Sym(icon!, size: dense ? 30 : 38)),
              Flexible(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(label, style: strong),
                    if (note != null) Text(note!, style: body.copyWith(fontSize: 15, color: const Color(0xff55392a))),
                  ],
                ),
              ),
            ],
          ),
          Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              button('minus', 'weniger', (value - step).clamp(0, max)),
              Semantics(
                liveRegion: true,
                label: '$label: $value von $max',
                excludeSemantics: true,
                child: SizedBox(
                  width: step > 1 ? 70 : dense ? 34 : 42,
                  child: FittedBox(
                    fit: BoxFit.scaleDown,
                    child: Text(step > 1 ? _dots(value) : '$value', textAlign: TextAlign.center, style: strong.copyWith(fontSize: 20)),
                  ),
                ),
              ),
              button('plus', 'mehr', (value + step).clamp(0, max)),
              const SizedBox(width: 4),
              Press(
                onPressed: value == max ? null : () => onChanged(max),
                label: '$label: alles',
                builder: (context, over, _) => AnimatedOpacity(
                  duration: pace(context, 130),
                  opacity: value == max ? .35 : 1,
                  child: AnimatedContainer(
                    duration: pace(context, 130),
                    height: 44,
                    alignment: Alignment.center,
                    padding: const EdgeInsets.symmetric(horizontal: 7),
                    decoration: BoxDecoration(
                      color: over ? const Color(0xff7a4a26) : const Color(0xff5b3219),
                      borderRadius: BorderRadius.circular(9),
                      border: Border.all(color: ink, width: 2),
                    ),
                    child: Text('alles', style: strong.copyWith(color: cream, fontSize: 16)),
                  ),
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }

  static String _dots(int n) => n.toString().replaceAllMapped(RegExp(r'(\d)(?=(\d{3})+$)'), (m) => '${m[1]}.');
}

/// Dialog als Tafel, schließt mit Escape und Klick daneben
Future<T?> showBoard<T>(BuildContext context, {required String heading, required Widget Function(BuildContext) builder, double width = 480}) => showGeneralDialog<T>(
  context: context,
  barrierColor: const Color(0xa6120a06),
  barrierDismissible: true,
  barrierLabel: 'Schließen',
  transitionDuration: pace(context, 240),
  transitionBuilder: (_, a, _, child) {
    final eased = CurvedAnimation(parent: a, curve: Curves.easeOutCubic, reverseCurve: Curves.easeInCubic);
    return FadeTransition(opacity: eased, child: ScaleTransition(scale: eased.drive(Tween(begin: .95, end: 1)), child: child));
  },
  pageBuilder: (context, _, _) => SafeArea(child: Dialog(
    backgroundColor: Colors.transparent,
    elevation: 0,
    insetPadding: const EdgeInsets.all(14),
    child: ConstrainedBox(
      constraints: BoxConstraints(maxWidth: width),
      child: Panel(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Row(
              children: [
                Expanded(
                  child: Semantics(header: true, child: Text(heading, style: title)),
                ),
                RoundButton('schliessen', 'Schließen', size: 46, onPressed: () => Navigator.of(context).pop()),
              ],
            ),
            const SizedBox(height: 10),
            Flexible(
              child: SingleChildScrollView(padding: const EdgeInsets.all(3), child: builder(context)),
            ),
          ],
        ),
      ),
    ),
  )),
);

class Hint extends StatelessWidget {
  const Hint(this.text, {super.key, this.icon = 'hinweis', this.dark = false});
  final String text, icon;
  final bool dark;

  @override
  Widget build(BuildContext context) => Row(
    crossAxisAlignment: CrossAxisAlignment.start,
    children: [
      Sym(icon, size: 22),
      const SizedBox(width: 8),
      Expanded(
        child: Text(text, style: body.copyWith(color: dark ? cream : ink, fontSize: 16)),
      ),
    ],
  );
}
