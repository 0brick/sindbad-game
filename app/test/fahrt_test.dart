import 'dart:convert';
import 'dart:io';
import 'dart:math' as math;

import 'package:flutter_test/flutter_test.dart';
import 'package:sindbad/world/fields.dart';
import 'package:sindbad/world/plan.dart';
import 'package:sindbad/world/rig.dart';
import 'package:sindbad/world/seaway.dart';

void main() {
  final plan = Plan((jsonDecode(File('test/ansichten.json').readAsStringSync()) as Map)['plan'] as Map<String, dynamic>);
  final fields = Fields(plan, jsonDecode(File('assets/modelle/umrisse.json').readAsStringSync()) as Map<String, dynamic>);
  double shore(Offset p) => fields.sample(fields.shore, p.dx, p.dy);

  /// Offenes Wasser vor einem Feld, wie die Liegeplätze der Karte
  Offset near(String id) => plan.basins[id] == null ? plan.toWorld(plan.nodes[id]!.at) + const Offset(0, 1.42) * plan.scale : plan.spot(id);

  test('von jedem Feld aus führt der Kurs ohne Haken und um die Inseln herum', () {
    for (final from in plan.nodes.keys) {
      for (final arm in plan.nodes[from]!.next) {
        final path = [from, arm];
        while (path.length < 5 && path.last != 'basra') {
          path.add(plan.nodes[path.last]!.next.last);
        }
        final line = course(plan, shore, path, near(from), near(path.last)), reason = path.join(' → ');
        expect((line.first, line.last), (near(from), near(path.last)), reason: reason);
        final gaps = [for (var i = 1; i < line.length; i++) (line[i] - line[i - 1]).distance];
        expect(gaps.reduce(math.max), lessThan(gaps.reduce(math.min) * 1.35), reason: reason);
        var turned = 0.0;
        for (var i = 2; i < line.length; i++) {
          final a = line[i - 1] - line[i - 2], b = line[i] - line[i - 1];
          final turn = math.atan2(a.dx * b.dy - a.dy * b.dx, a.dx * b.dx + a.dy * b.dy).abs();
          expect(turn, lessThan(1.1), reason: '$reason, Punkt $i');
          turned += turn;
        }
        // Der frühere Kurs drehte auf drei Feldern sechsmal im Kreis
        expect(turned, lessThan(4 * math.pi), reason: reason);
        for (final (i, p) in line.indexed) {
          if (math.min(i, line.length - 1 - i) * .16 > 2) expect(shore(p), lessThan(-.2), reason: '$reason, Punkt $i');
        }
      }
    }
  });

  test('eine Fahrt nimmt weich Schwung auf und rollt weich aus', () {
    for (final length in [.4, 3.0, 25.0]) {
      final glide = Glide(length), step = glide.seconds / 400;
      expect(glide.at(0), 0);
      expect(glide.at(glide.seconds), closeTo(length, 1e-9));
      final speed = [for (var i = 0; i < 400; i++) (glide.at((i + 1) * step) - glide.at(i * step)) / step], top = speed.reduce(math.max);
      expect(speed.first, lessThan(top * .02));
      expect(speed.last, lessThan(top * .02));
      for (var i = 1; i < speed.length; i++) {
        expect((speed[i] - speed[i - 1]).abs(), lessThan(top * .04), reason: 'Länge $length, Schritt $i');
      }
    }
  });

  test('ein unterbrochener Kameraflug bremst nicht ruckartig, und die Kamera bleibt am Schiff', () {
    const dt = 1 / 60;
    final rig = Rig()..flyTo(Offset.zero, distance: 20, seconds: 0);
    var last = rig.target;
    Offset frame() {
      rig.update(dt);
      final moved = (rig.target - last) / dt;
      last = rig.target;
      return moved;
    }

    rig.flyTo(const Offset(10, 0));
    var speed = Offset.zero;
    for (var i = 0; i < 42; i++) {
      speed = frame();
    }
    expect(speed.distance, greaterThan(5));
    var ship = const Offset(10, 0);
    rig.flyTo(ship, distance: 16, follow: () => ship);
    for (var i = 0; i < 240; i++) {
      ship += const Offset(-4 * dt, 0);
      final next = frame();
      expect((next - speed).distance, lessThan(1.6), reason: 'Bild $i');
      speed = next;
    }
    expect((rig.target - ship).distance, lessThan(.01));
    // Wer die Karte schiebt, hat Vorrang
    rig.pan(const Offset(-3, 0));
    ship += const Offset(-5, 0);
    for (var i = 0; i < 60; i++) {
      frame();
    }
    expect((rig.target - ship).distance, greaterThan(4));
  });
}
