import 'dart:math' as math;

import 'package:vector_math/vector_math.dart' as vm;

/// Augenzahl je Seite des Modells wuerfel.glb: +y 1, −y 6, +z 2, −z 5, +x 4, −x 3
final faces = <int, vm.Vector3>{1: vm.Vector3(0, 1, 0), 6: vm.Vector3(0, -1, 0), 2: vm.Vector3(0, 0, 1), 5: vm.Vector3(0, 0, -1), 4: vm.Vector3(1, 0, 0), 3: vm.Vector3(-1, 0, 0)};

/// Dreht `v` um `q`. `Quaternion.rotated` aus vector_math dreht andersherum als die Engine.
vm.Vector3 turned(vm.Quaternion q, vm.Vector3 v) {
  final u = vm.Vector3(q.x, q.y, q.z), t = u.cross(v) * 2.0;
  return v + t * q.w + u.cross(t);
}

/// Oben liegende Augenzahl bei dieser Drehung
int faceUp(vm.Quaternion q) => faces.entries.reduce((a, b) => turned(q, a.value).y >= turned(q, b.value).y ? a : b).key;

/// Drehung des Würfels in sich, die `from` nach oben bringt, wo sonst `to` läge. Ein Vielfaches von 90 Grad.
vm.Quaternion swapFaces(int up, int wanted) {
  final a = faces[wanted]!, b = faces[up]!, dot = a.dot(b);
  if (dot > .5) return vm.Quaternion.identity();
  final axis = dot < -.5 ? (b.x.abs() < .5 ? vm.Vector3(1, 0, 0) : vm.Vector3(0, 0, 1)) : a.cross(b).normalized();
  return vm.Quaternion.axisAngle(axis, dot < -.5 ? math.pi : math.pi / 2);
}

class DiePose {
  DiePose(this.at, this.turn);
  final vm.Vector3 at;
  final vm.Quaternion turn;
}

/// Ein fertig berechneter Wurf: Lage alle 1/120 Sekunde, bis der Würfel liegt.
class DiceThrow {
  DiceThrow._(this.poses, this.hits, this.up);

  final List<DiePose> poses;

  /// Zeitpunkt und Wucht jedes hörbaren Aufschlags
  final List<({double at, double force})> hits;

  /// Diese Zahl läge ohne Zutun des Servers oben
  final int up;
  static const rate = 120;
  double get seconds => (poses.length - 1) / rate;

  DiePose at(double t) {
    final x = (t * rate).clamp(0.0, poses.length - 1.0), i = math.min(x.floor(), poses.length - 2), f = x - i, a = poses[i], b = poses[i + 1];
    return DiePose(a.at + (b.at - a.at) * f, _slerp(a.turn, b.turn, f));
  }

  static vm.Quaternion _slerp(vm.Quaternion a, vm.Quaternion b, double t) {
    final s = a.x * b.x + a.y * b.y + a.z * b.z + a.w * b.w < 0 ? -1.0 : 1.0;
    return vm.Quaternion(a.x + (b.x * s - a.x) * t, a.y + (b.y * s - a.y) * t, a.z + (b.z * s - a.z) * t, a.w + (b.w * s - a.w) * t)..normalize();
  }

  /// Wirft einen Würfel mit Kantenlänge 1 in eine runde Schale mit Innenradius `radius`.
  ///
  /// Starrer Körper mit acht Ecken: Jede Ecke stößt an Boden und Rand ab, mit Reibung und Verlust.
  static DiceThrow run({required vm.Vector3 from, required vm.Vector3 velocity, required vm.Quaternion turn, required vm.Vector3 spin, required double radius}) {
    const h = 1 / 960, gravity = 30.0, inverseInertia = 6.0, side = .5, bounce = .42, friction = .34;
    final p = from.clone(), v = velocity.clone(), w = spin.clone();
    var q = turn.normalized();
    final corners = [for (final x in [-side, side]) for (final y in [-side, side]) for (final z in [-side, side]) vm.Vector3(x, y, z)];
    final poses = [DiePose(p.clone(), q.clone())], hits = <({double at, double force})>[];
    var calm = 0, lastHit = -1.0;

    // Stoß an einer Ecke `r` mit Flächenrichtung `n`; gibt die Wucht zurück
    double impulse(vm.Vector3 r, vm.Vector3 n, double restitution) {
      final speed = v + w.cross(r), vn = speed.dot(n);
      if (vn >= 0) return 0;
      final rn = r.cross(n), j = -(1 + (vn < -1.2 ? restitution : 0)) * vn / (1 + inverseInertia * rn.length2);
      v.add(n * j);
      w.add(rn * (inverseInertia * j));
      final tangent = speed - n * vn, slide = tangent.length;
      if (slide > 1e-6) {
        final t = tangent / slide, rt = r.cross(t), stop = slide / (1 + inverseInertia * rt.length2), f = math.min(friction * j, stop);
        v.sub(t * f);
        w.sub(rt * (inverseInertia * f));
      }
      return -vn;
    }

    for (var step = 1; step < 960 * 7; step++) {
      v.y -= gravity * h;
      p.add(v * h);
      final angle = w.length * h;
      if (angle > 1e-9) q = (vm.Quaternion.axisAngle(w.normalized(), angle) * q)..normalize();
      var force = 0.0, deepest = 0.0, contacts = 0;
      final push = vm.Vector3.zero();
      for (final c in corners) {
        final r = turned(q, c), x = p + r;
        if (x.y < .002) {
          contacts++;
          deepest = math.max(deepest, -x.y);
          force = math.max(force, impulse(r, vm.Vector3(0, 1, 0), bounce));
        }
        final out = math.sqrt(x.x * x.x + x.z * x.z);
        if (out > radius) {
          final n = vm.Vector3(-x.x / out, 0, -x.z / out);
          if (out - radius > push.length) push.setFrom(n * (out - radius));
          force = math.max(force, impulse(r, n, bounce));
        }
      }
      p
        ..y += deepest * .6
        ..add(push * .6);
      if (contacts > 0) {
        w.scale(1 - 1.1 * h);
        v.scale(1 - .5 * h);
      }
      if (force > 1.3 && step * h - lastHit > .035) {
        hits.add((at: step * h, force: force));
        lastHit = step * h;
      }
      // Liegt er flach und still, ist der Wurf vorbei. Steht er auf einer Kante, bekommt er einen kleinen Stups.
      final still = v.length2 < .02 && w.length2 < .05;
      final flat = faces.values.any((f) => turned(q, f).y > .9995);
      calm = still ? calm + 1 : 0;
      if (calm > 90 && !flat) {
        w.add(vm.Vector3(.7, .1, -.5));
        calm = 0;
      }
      if (step % 8 == 0) poses.add(DiePose(p.clone(), q.clone()));
      if (calm > 60 && flat) break;
    }
    return DiceThrow._(poses, hits, faceUp(q));
  }

  /// Würfe für andere Spieler und für die Tastatur, aus einer Zahl abgeleitet
  static DiceThrow random(int seed, double radius) {
    final r = math.Random(seed);
    double x(double a, double b) => a + (b - a) * r.nextDouble();
    return run(
      from: vm.Vector3(x(-1.2, 1.2), 3.2, radius * .7),
      velocity: vm.Vector3(x(-3, 3), x(-1, 1.5), x(-11, -8)),
      turn: vm.Quaternion.axisAngle(vm.Vector3(x(-1, 1), x(-1, 1), x(.1, 1)).normalized(), x(0, 6)),
      spin: vm.Vector3(x(-22, -9), x(-8, 8), x(-10, 10)),
      radius: radius,
    );
  }
}
