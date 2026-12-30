import 'dart:math' as math;
import 'dart:ui' show Offset;

import 'fields.dart' show smooth;
import 'plan.dart';

/// Kurs einer Fahrt von `at` nach `to` über die Felder `path`, das erste ist der Ausgangspunkt.
List<Offset> course(Plan plan, double Function(Offset) shore, List<String> path, Offset at, Offset to) {
  final legs = [
    for (var i = 1; i < path.length; i++)
      [
        // An den Enden liegen die gezeichneten Wege unter den Inseln
        for (final r in plan.routes.where((r) => r.from == path[i - 1] && r.to == path[i]).take(1))
          for (var t = 2; t <= 8; t++) plan.toWorld(r.at(t / 10)),
      ],
  ];
  final rough = [at];
  for (final (i, leg) in legs.indexed) {
    if (i > 0) rough.add(_pass(plan, shore, path[i], rough.last, leg.firstOrNull ?? to));
    rough.addAll(leg);
  }
  return seaway([...rough, to], shore);
}

/// Wo die Fahrt an einem Zwischenfeld vorbeiführt: auf der Seite mit dem kleinsten Umweg
Offset _pass(Plan plan, double Function(Offset) shore, String field, Offset from, Offset to) {
  final c = plan.toWorld(plan.nodes[field]!.at);
  var best = c, least = double.infinity;
  for (final r in const [1.3, 1.7, 2.2, 2.8]) {
    for (var i = 0; i < 16; i++) {
      final p = c + Offset.fromDirection(i * math.pi / 8, r * plan.scale), cost = (p - from).distance + (p - to).distance + 4 * math.max(0, shore(p) + .75);
      if (cost < least) (least, best) = (cost, p);
    }
  }
  return best;
}

/// Glättet einen groben Seeweg wie ein gespanntes Band, das überall `clear` Abstand zum Ufer hält.
///
/// `shore` ist der Abstand zum Ufer, an Land positiv. Anfang und Ende bleiben liegen, die Punkte kommen gleich weit auseinander zurück.
List<Offset> seaway(List<Offset> rough, double Function(Offset) shore, {double clear = .6, double step = .16}) {
  var band = _even(rough, step);
  final last = band.length - 1;
  for (var round = 0; round < 4; round++) {
    final course = band;
    for (var pass = 0; pass < 40; pass++) {
      final next = [...band];
      for (var i = 1; i < last; i++) {
        // Der Zug der Nachbarn glättet, ein wenig Treue hält das Band auf dem gezeichneten Weg
        var p = Offset.lerp(band[i], (band[i - 1] + band[i + 1]) / 2, .9)!;
        p = Offset.lerp(p, course[i], .02)!;
        // Liegeplätze sind nah am Ufer, dort gilt der Abstand erst nach und nach
        final room = clear * smooth(0, 1.6, math.min(i, last - i) * step), near = shore(p) + room;
        if (near > 0) {
          const e = .12;
          final away = Offset(shore(p - const Offset(e, 0)) - shore(p + const Offset(e, 0)), shore(p - const Offset(0, e)) - shore(p + const Offset(0, e)));
          if (away.distance > 1e-6) p += away / away.distance * math.min(near, .2);
        }
        next[i] = p;
      }
      band = next;
    }
  }
  // Wo das Ufer drückt, bleiben kleine Ecken
  for (var pass = 0; pass < 12; pass++) {
    band = [band.first, for (var i = 1; i < last; i++) (band[i - 1] + band[i] * 2 + band[i + 1]) / 4, band.last];
  }
  return _even(band, step);
}

/// Dieselbe Linie mit Punkten in gleichem Abstand
List<Offset> _even(List<Offset> line, double step) {
  final along = [0.0];
  for (var i = 1; i < line.length; i++) {
    along.add(along.last + (line[i] - line[i - 1]).distance);
  }
  final n = math.max(2, (along.last / step).round()), out = [line.first];
  for (var k = 1, i = 1; k < n; k++) {
    final at = along.last * k / n;
    while (along[i] < at) {
      i++;
    }
    out.add(Offset.lerp(line[i - 1], line[i], (at - along[i - 1]) / math.max(1e-9, along[i] - along[i - 1]))!);
  }
  return out..add(line.last);
}

/// Fahrt über eine Strecke: weich anfahren, gleichmäßig fahren, weich ausrollen
class Glide {
  Glide(this.length, {double speed = 5.2, this.ramp = 1.3}) : _speed = math.min(speed, length / ramp) {
    seconds = _speed <= 0 ? 0 : length / _speed + ramp;
  }
  final double length, ramp, _speed;
  late final double seconds;

  static double _run(double u) => u * u * u - u * u * u * u / 2;

  /// Zurückgelegte Strecke nach `t` Sekunden
  double at(double t) {
    if (t >= seconds) return length;
    final out = seconds - t;
    if (out < ramp) return length - _speed * ramp * _run(out / ramp);
    return _speed * (t < ramp ? ramp * _run(math.max(0, t) / ramp) : t - ramp / 2);
  }

  /// Fahrt von 0 bis 1
  double way(double t) => smooth(0, ramp, t) * smooth(0, ramp, seconds - t);
}
