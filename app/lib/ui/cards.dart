import 'dart:convert';
import 'dart:math' as math;

import 'package:flutter/services.dart';
import 'package:material_ui/material_ui.dart';

import '../rules.dart';
import 'kit.dart';

/// Welche Bilder zu welcher Karte gehören, aus assets/bilder/karten.json
abstract final class CardArt {
  static Map<String, dynamic> _book = {};
  static Future<void> load() async => _book = (jsonDecode(await rootBundle.loadString('assets/bilder/karten.json')) as Map<String, dynamic>)['karten'] as Map<String, dynamic>;

  static (String motif, String field) of(GameCard c) {
    final r = _book[c.art] as Map<String, dynamic>?, motifs = (r?['motive'] as List?)?.cast<String>() ?? const ['nest'];
    return (motifs[math.max(0, c.id) % motifs.length], r?['feld'] as String? ?? '1a-1');
  }
}

/// Eine Karte, zusammengesetzt aus Motiv, Textfeld, Rahmen und Ecken
class CardFace extends StatelessWidget {
  const CardFace(this.id, {super.key, this.width = 120});
  final int id;
  final double width;

  static String describe(int id) {
    final c = cardById(id);
    return '${c.type.title}. ${c.type.text}${c.value > 0 ? ' Wert ${c.value}.' : ''}${c.dove ? ' Mit Taube.' : ''}';
  }

  @override
  Widget build(BuildContext context) {
    final c = cardById(id);
    final (motif, field) = CardArt.of(c);
    Widget at(double x, double y, double w, double h, String path) => Positioned(left: x, top: y, width: w, height: h, child: Image(image: art('karten/$path'), fit: BoxFit.fill, excludeFromSemantics: true, filterQuality: FilterQuality.medium));
    return Semantics(
      label: describe(id),
      image: true,
      child: SizedBox(
        width: width,
        height: width * 376 / 240,
        child: FittedBox(
          child: SizedBox(
            width: 240,
            height: 376,
            child: Stack(
              children: [
                at(18, 18, 204, 270, 'motive/$motif'),
                at(18, 288, 204, 70, 'felder/$field'),
                at(0, 0, 240, 376, 'rahmen'),
                if (c.value > 0) at(0, 0, 240, 376, 'ecken/wert-${c.value}'),
                if (c.type.optional) at(0, 0, 240, 376, 'ecken/frage') else if (c.dove) at(0, 0, 240, 376, 'ecken/taube'),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

/// Karte, die sich beim Erscheinen von der Rückseite aufdreht
class CardReveal extends StatelessWidget {
  const CardReveal(this.id, {super.key, this.width = 220, this.still = false});
  final int id;
  final double width;
  final bool still;

  @override
  Widget build(BuildContext context) => TweenAnimationBuilder(
    tween: Tween(begin: still ? 1.0 : 0.0, end: 1.0),
    duration: const Duration(milliseconds: 720),
    curve: Curves.easeInOutCubic,
    builder: (_, t, face) {
      final angle = (1 - t) * math.pi, back = angle > math.pi / 2;
      return Transform(
        alignment: Alignment.center,
        transform: Matrix4.identity()
          ..setEntry(3, 2, .0011)
          ..rotateY(angle)
          ..multiply(Matrix4.diagonal3Values(.72 + .28 * t, .72 + .28 * t, 1)),
        child: back ? Image(image: art('karten/rueckseite-${cardById(id).green ? 'gruen' : 'gelb'}'), width: width, height: width * 376 / 240, fit: BoxFit.fill, excludeFromSemantics: true) : face,
      );
    },
    child: CardFace(id, width: width),
  );
}

/// Handkarten als Fächer; die Karte unter dem Zeiger hebt sich.
class Hand extends StatefulWidget {
  const Hand({super.key, required this.cards, required this.onTap, required this.width, this.card = 92, this.glow = const {}});
  final List<int> cards;
  final void Function(int id) onTap;
  final double width, card;

  /// Diese Karten lassen sich gerade ausspielen.
  final Set<int> glow;

  @override
  State<Hand> createState() => _HandState();
}

class _HandState extends State<Hand> {
  int? _over;

  @override
  Widget build(BuildContext context) {
    final sorted = [...widget.cards]..sort((a, b) => cardById(a).value - cardById(b).value != 0 ? cardById(a).value - cardById(b).value : a - b), n = sorted.length;
    if (n == 0) return const SizedBox.shrink();
    final w = widget.card, h = w * 376 / 240, step = n == 1 ? 0.0 : math.min(w * .8, (widget.width - w) / (n - 1)), total = w + step * (n - 1);
    return Semantics(
      container: true,
      label: 'Deine Handkarten, $n Stück',
      child: SizedBox(
        width: total,
        height: h + 30,
        child: Stack(
          clipBehavior: Clip.none,
          children: [
            for (final (i, id) in sorted.indexed)
              () {
                final off = n == 1 ? 0.0 : i / (n - 1) * 2 - 1, up = _over == id;
                return AnimatedPositioned(
                  key: ValueKey(id),
                  duration: const Duration(milliseconds: 160),
                  curve: Curves.easeOut,
                  left: i * step,
                  top: up ? 0 : 22 + 9 * off * off * math.min(1, n / 5),
                  child: MouseRegion(
                    onEnter: (_) => setState(() => _over = id),
                    onExit: (_) => setState(() => _over = _over == id ? null : _over),
                    child: AnimatedRotation(
                      duration: const Duration(milliseconds: 160),
                      turns: up ? 0 : off * .012 * math.min(5, n) / 5 * 2,
                      child: Press(
                        onPressed: () => widget.onTap(id),
                        label: CardFace.describe(id),
                        radius: 8,
                        sound: 'karte',
                        builder: (_, over, _) => DecoratedBox(
                          decoration: BoxDecoration(borderRadius: BorderRadius.circular(8), boxShadow: [const BoxShadow(color: Color(0x90000000), blurRadius: 7, offset: Offset(0, 3)), if (widget.glow.contains(id)) BoxShadow(color: gold.withValues(alpha: .85), blurRadius: 9, spreadRadius: 1.5)]),
                          child: CardFace(id, width: w),
                        ),
                      ),
                    ),
                  ),
                );
              }(),
          ],
        ),
      ),
    );
  }
}
