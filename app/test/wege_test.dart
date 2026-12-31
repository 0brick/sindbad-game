import 'dart:convert';
import 'dart:io';
import 'dart:math' as math;
import 'dart:ui' show Offset, Size;

import 'package:flutter_scene/scene.dart' show Size2D;
import 'package:flutter_test/flutter_test.dart';
import 'package:sindbad/model.dart';
import 'package:sindbad/world/plan.dart';
import 'package:sindbad/world/rig.dart';
import 'package:vector_math/vector_math.dart' as vm;

/// Vorausschau an Gabelungen: Wege bis zum Ende der Fahrt und der Kameraabstand, der sie ganz zeigt
void main() {
  final book = jsonDecode(File('test/ansichten.json').readAsStringSync()) as Json, plan = Plan(book['plan'] as Json);
  final forks = [for (final e in plan.nodes.entries) if (e.value.next.length > 1) e.key];

  /// Alle Endfelder, Zug für Zug nach den Regeln des Servers durchprobiert
  Set<String> sail(String at, int steps) => steps == 0 || at == 'basra' ? {at} : {for (final n in plan.nodes[at]!.next) ...sail(n, steps - 1)};

  test('jeder Weg endet genau dort, wo die Fahrt enden kann', () {
    expect(forks, isNotEmpty);
    for (final from in forks) {
      for (final first in plan.nodes[from]!.next) {
        for (var steps = 1; steps <= 6; steps++) {
          final c = plan.course(from, first, steps), reason = '$from über $first, $steps Felder';
          expect(c.ends, sail(first, steps - 1), reason: reason);
          expect(c.legs.where((l) => l.$1 == 'basra'), isEmpty, reason: reason);
          // Lückenlos: jede Strecke liegt auf dem Plan und schließt an eine andere an
          for (final (a, b) in c.legs) {
            expect(plan.routes.where((r) => r.from == a && r.to == b), hasLength(1), reason: reason);
            expect(a == from || c.legs.any((l) => l.$2 == a), isTrue, reason: reason);
          }
        }
      }
    }
  });

  test('die Ansicht nennt die Wege in der Reihenfolge der Aktionen', () {
    final s = Snapshot((book['views'] as Json)['route'] as Json);
    expect(s.courses(plan).map((c) => c.first), s.all('chooseRoute').map((o) => o['node']));
    expect(Snapshot((book['views'] as Json)['turn'] as Json).courses(plan), isEmpty);
  });

  test('das Ziel steht in der Mitte der freien Fläche, ohne Tafeln in der Bildmitte', () {
    const view = Size(844, 390);
    for (final yaw in const [0.0, .6]) {
      for (final (free, middle) in const [(Rig.whole, Offset(422, 195)), ((at: Offset(-.4, -.25), share: Size(.4, .7)), Offset(344, 146))]) {
        final rig = Rig()
          ..free = free
          ..flyTo(const Offset(3, 2), distance: 16, yaw: yaw, seconds: 0);
        for (var i = 0; i < 300; i++) {
          rig.update(1 / 60);
        }
        final at = rig.camera.worldToScreen(vm.Vector3(3, 0, 2), Size2D(view.width, view.height))!;
        expect((Offset(at.x, at.y) - middle).distance, lessThan(12), reason: '$free, Drehung $yaw: ${at.x}, ${at.y}');
      }
    }
  });

  test('die Kamera zeigt beide Wege ganz, auch im Hochformat', () {
    for (final (aspect, steps) in [(16 / 9, 6), (.46, 3), (2.1, 6)]) {
      for (final from in forks) {
        final points = [plan.spot(from), for (final n in plan.nodes[from]!.next) for (final (_, to) in plan.course(from, n, steps).legs) plan.spot(to)];
        final xs = points.map((p) => p.dx), ys = points.map((p) => p.dy);
        final mid = Offset(xs.reduce(math.min) + xs.reduce(math.max), ys.reduce(math.min) + ys.reduce(math.max)) / 2;
        final rig = Rig()..flyTo(mid, distance: Rig.fit(points, mid, aspect), yaw: 0, seconds: 0);
        if (rig.distance >= Rig.far) continue; // Weiter weg geht es nicht
        final view = Size(1000 * aspect, 1000);
        for (final p in points) {
          final at = rig.camera.worldToScreen(vm.Vector3(p.dx, 0, p.dy), Size2D(view.width, view.height))!;
          expect(view.contains(Offset(at.x, at.y)), isTrue, reason: '$from bei $aspect');
        }
      }
    }
  });
}
