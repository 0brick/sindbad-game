import 'dart:math' as math;
import 'dart:ui' as ui;

import 'package:flutter/painting.dart';
import 'package:flutter_scene/gpu.dart' as gpu;
import 'package:flutter_scene/scene.dart';

import 'fields.dart';
import 'plan.dart';

const _ink = Color(0xff2b1b22), _navy = Color(0xff1f3a72), _red = Color(0xff9e2219), _cream = Color(0xfffaf0d2), _gold = Color(0xffc9922f);
const cityNames = {'basra': 'BASRA', 'nhill': 'NHILL', 'ayr': 'AYR', 'souan': 'SOUAN', 'bur': 'BUR'};

/// Zeichnet die Tusche der Seekarte: Seewege, Hafenbögen, Windstrahlen, Rose, Rahmen und Schrift.
Future<Texture2D> inkTexture(Plan plan, {required int width}) async {
  final sheet = Size((plan.half.dx + Fields.margin) * 2, (plan.half.dy + Fields.margin) * 2);
  final px = width / sheet.width, height = (sheet.height * px).round();
  final recorder = ui.PictureRecorder(), canvas = Canvas(recorder);
  canvas.scale(px);
  canvas.translate(sheet.width / 2, sheet.height / 2);
  _paint(canvas, plan, sheet);
  final image = await recorder.endRecording().toImage(width, height);
  final data = await image.toByteData(format: ui.ImageByteFormat.rawStraightRgba);
  image.dispose();
  return Texture2D.fromPixels(data!.buffer.asUint8List(), width, height, sampling: const TextureSampling(addressMode: gpu.SamplerAddressMode.clampToEdge));
}

Paint _line(Color color, double width) => Paint()
  ..color = color
  ..strokeWidth = width
  ..style = PaintingStyle.stroke
  ..strokeCap = StrokeCap.round
  ..strokeJoin = StrokeJoin.round;

TextPainter _text(String text, double size, Color color, {double spacing = 0, FontWeight weight = FontWeight.w700, FontStyle? style, String family = 'Aref Ruqaa'}) => TextPainter(
  text: TextSpan(
    text: text,
    style: TextStyle(fontFamily: family, fontSize: size, color: color, letterSpacing: spacing, fontWeight: weight, fontStyle: style, height: 1),
  ),
  textDirection: TextDirection.ltr,
)..layout();

void _centered(Canvas canvas, TextPainter text, Offset at, [double turn = 0]) {
  canvas.save();
  canvas.translate(at.dx, at.dy);
  canvas.rotate(turn);
  text.paint(canvas, Offset(-text.width / 2, -text.height / 2));
  canvas.restore();
}

void _paint(Canvas canvas, Plan plan, Size sheet) {
  final half = plan.half, k = plan.scale, frame = Rect.fromLTRB(-half.dx, -half.dy, half.dx, half.dy);
  final rose = plan.sprites.where((s) => s.model == 'kompassrose').firstOrNull;
  final center = rose == null ? Offset(half.dx * .7, half.dy * .7) : plan.toWorld(rose.at);

  // Windstrahlen wie auf alten Portolankarten, dazu ein feines Gradnetz
  canvas.save();
  canvas.clipRect(frame);
  for (var i = 0; i < 32; i++) {
    final a = i * math.pi / 16, long = i.isEven;
    canvas.drawLine(center, center + Offset(math.cos(a), math.sin(a)) * 80, _line((long ? _red : _navy).withValues(alpha: long ? .20 : .13), .035));
  }
  for (var x = -25.0; x <= 25; x += 5) {
    canvas.drawLine(Offset(x, -half.dy), Offset(x, half.dy), _line(_ink.withValues(alpha: .13), .03));
  }
  for (var y = -15.0; y <= 15; y += 5) {
    canvas.drawLine(Offset(-half.dx, y), Offset(half.dx, y), _line(_ink.withValues(alpha: .13), .03));
  }

  // Große Namen der beiden Meere, dorthin geschrieben, wo am meisten Platz ist
  Offset middle(bool Function(PlanNode) test) {
    final list = [for (final n in plan.nodes.values) if (test(n)) plan.toWorld(n.at)];
    return list.isEmpty ? Offset.zero : list.reduce((a, b) => a + b) / list.length.toDouble();
  }

  void sea(String name, Offset at) {
    final text = _text(name, 1.55, _cream.withValues(alpha: .20), spacing: .85);
    _centered(canvas, text, Offset(at.dx.clamp(-half.dx + text.width / 2 + 2, half.dx - text.width / 2 - 2), at.dy));
  }

  sea('DIE UNERFORSCHTE WELT', middle((n) => n.kind == 'green' || n.kind == 'monster'));
  sea('DIE BEKANNTE WELT', middle((n) => n.kind == 'yellow') + const Offset(0, 1.6));

  // Seewege: gestrichelt, mit Pfeil in Fahrtrichtung
  for (final route in plan.routes) {
    final points = [for (var i = 0; i <= 40; i++) plan.toWorld(route.at(i / 40))];
    final path = Path()..addPolygon(points, false);
    canvas.drawPath(path, _line(_cream.withValues(alpha: .28), .34 * k));
    for (final metric in path.computeMetrics()) {
      final dash = .36 * k, gap = .27 * k;
      for (var s = 0.0; s < metric.length; s += dash + gap) {
        canvas.drawPath(metric.extractPath(s, math.min(s + dash, metric.length)), _line(_navy, .15 * k));
      }
      final tangent = metric.getTangentForOffset(metric.length * .54);
      if (tangent != null) {
        canvas.save();
        canvas.translate(tangent.position.dx, tangent.position.dy);
        canvas.rotate(-tangent.angle);
        final arrow = Path()
          ..moveTo(.48 * k, 0)
          ..lineTo(-.30 * k, -.34 * k)
          ..lineTo(-.12 * k, 0)
          ..lineTo(-.30 * k, .34 * k)
          ..close();
        canvas.drawPath(arrow, _line(_cream.withValues(alpha: .75), .12 * k));
        canvas.drawPath(arrow, Paint()..color = _navy);
        canvas.restore();
      }
    }
  }

  // Hafenbögen mit dem Namen der Stadt
  for (final MapEntry(key: city, value: at) in plan.basins.entries) {
    final c = plan.toWorld(at), toSea = plan.nodes[city]!.sea ?? const Offset(0, 1);
    final angle = math.atan2(toSea.dy, toSea.dx), r = 1.8 * k, band = Rect.fromCircle(center: c, radius: r);
    canvas.drawArc(band, angle - 1.72, 3.44, false, _line(_ink, .60 * k));
    canvas.drawArc(band, angle - 1.72, 3.44, false, _line(_gold, .51 * k));
    canvas.drawArc(band, angle - 1.70, 3.40, false, _line(_red, .43 * k));
    // Auf der oberen Hälfte läuft die Schrift im Uhrzeigersinn, auf der unteren dagegen, damit sie nie auf dem Kopf steht
    final up = toSea.dy < -.3, name = cityNames[city] ?? city.toUpperCase();
    for (var i = 0; i < name.length; i++) {
      final a = angle + (i - (name.length - 1) / 2) * .235 * (up ? 1 : -1);
      _centered(canvas, _text(name[i], .42 * k, _cream, family: 'Alegreya Sans'), c + Offset(math.cos(a), math.sin(a)) * r, a + (up ? math.pi / 2 : -math.pi / 2));
    }
  }
  _rose(canvas, center, 1.75);
  canvas.restore();

  // Rahmen mit Gradeinteilung
  canvas.drawRect(frame.inflate(.10), _line(_ink, .07));
  canvas.drawRect(frame.inflate(.62), _line(_ink, .07));
  canvas.drawRect(frame.inflate(.80), _line(_ink, .16));
  for (var i = 0; i < (half.dx * 2).round(); i++) {
    for (final y in [-half.dy - .52, half.dy + .20]) {
      if (i.isEven) canvas.drawRect(Rect.fromLTWH(-half.dx + i, y, 1, .32), Paint()..color = _ink.withValues(alpha: .8));
    }
  }
  for (var i = 0; i < (half.dy * 2).floor(); i++) {
    for (final x in [-half.dx - .52, half.dx + .20]) {
      if (i.isEven) canvas.drawRect(Rect.fromLTWH(x, -half.dy + i, .32, 1), Paint()..color = _ink.withValues(alpha: .8));
    }
  }
  _centered(canvas, _text('Die Reisen Sindbads des Seefahrers', 1.15, _ink.withValues(alpha: .92)), Offset(0, half.dy + 1.72));
  _centered(canvas, _text('Karte ${plan.seed}, gezeichnet für diese eine Fahrt', .52, _ink.withValues(alpha: .8), family: 'Alegreya Sans', style: FontStyle.italic, weight: FontWeight.w400), Offset(half.dx - 6.4, half.dy + 1.72));
  // Maßstab
  final scale = Offset(-half.dx + 1.5, half.dy + 1.8);
  for (var i = 0; i < 6; i++) {
    canvas.drawRect(Rect.fromLTWH(scale.dx + i * 1.3, scale.dy, 1.3, .24), i.isEven ? (Paint()..color = _ink) : _line(_ink, .05));
  }
  _centered(canvas, _text('Tagesreisen', .5, _ink, family: 'Alegreya Sans', style: FontStyle.italic, weight: FontWeight.w400), scale + const Offset(3.9, -.35));
}

void _rose(Canvas canvas, Offset at, double r) {
  canvas.save();
  canvas.translate(at.dx, at.dy);
  canvas.drawCircle(Offset.zero, r, Paint()..color = _cream.withValues(alpha: .86));
  canvas.drawCircle(Offset.zero, r, _line(_ink, .10));
  canvas.drawCircle(Offset.zero, r * .84, _line(_gold, .08));
  for (var i = 0; i < 32; i++) {
    final a = i * math.pi / 16, d = Offset(math.cos(a), math.sin(a));
    canvas.drawLine(d * r * .88, d * r * .97, _line(_ink, .05));
  }
  for (final (n, long, colors) in [(4, .52, (_gold, _ink)), (0, .80, (_red, _navy))]) {
    for (var i = 0; i < 4; i++) {
      canvas.save();
      canvas.rotate(i * math.pi / 2 + n * math.pi / 16);
      for (final (side, color) in [(1, colors.$1), (-1, colors.$2)]) {
        final spike = Path()
          ..moveTo(0, -r * long)
          ..lineTo(side * r * .16, -r * .16)
          ..lineTo(0, 0)
          ..close();
        canvas.drawPath(spike, Paint()..color = color);
        canvas.drawPath(spike, _line(_ink, .04));
      }
      canvas.restore();
    }
  }
  canvas.drawCircle(Offset.zero, r * .10, Paint()..color = _gold);
  canvas.drawCircle(Offset.zero, r * .10, _line(_ink, .05));
  _centered(canvas, _text('N', .8, _ink), Offset(0, -r - .42));
  canvas.restore();
}
