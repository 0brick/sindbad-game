import 'dart:ui' show Offset;

import 'package:vector_math/vector_math.dart' as vm;

Offset _point(Object? p) => Offset(((p as List)[0] as num).toDouble(), (p[1] as num).toDouble());
List<List<Offset>> _rings(Object? r) => [for (final ring in r as List) [for (final p in ring as List) _point(p)]];

class PlanNode {
  PlanNode(Map<String, dynamic> j)
    : kind = j['kind'] as String,
      next = [...(j['next'] as List).cast<String>()],
      at = Offset((j['x'] as num).toDouble(), (j['y'] as num).toDouble()),
      sea = j['sea'] == null ? null : _point(j['sea']);

  /// green, yellow, monster, pirates, city oder cave
  final String kind;
  final List<String> next;
  final Offset at;

  /// Nur Städte: Richtung vom Hafenbecken aufs Meer
  final Offset? sea;
}

class PlanRoute {
  PlanRoute(Map<String, dynamic> j) : from = j['from'] as String, to = j['to'] as String, start = _point(j['start']), bend = _point(j['bend']), end = _point(j['end']);
  final String from, to;
  final Offset start, bend, end;

  Offset at(double t) => start * ((1 - t) * (1 - t)) + bend * (2 * t * (1 - t)) + end * (t * t);
}

class PlanSprite {
  PlanSprite(Map<String, dynamic> j)
    : model = (j['asset'] as String).split('/').last,
      at = Offset((j['x'] as num).toDouble(), (j['y'] as num).toDouble()),
      scale = (j['scale'] as num).toDouble(),
      turn = (j['turn'] as num? ?? 0).toDouble();
  PlanSprite.at(this.model, this.at, this.scale, this.turn);
  final String model;
  final Offset at;
  final double scale, turn;
}

/// Der vom Server erzeugte Plan einer Partie, siehe `Plan` in packages/board/src/types.ts.
class Plan {
  Plan(Map<String, dynamic> j)
    : seed = j['seed'] as String? ?? '',
      width = (j['width'] as num).toDouble(),
      height = (j['height'] as num).toDouble(),
      scale = (j['scale'] as num).toDouble(),
      nodes = {for (final e in (j['nodes'] as Map<String, dynamic>).entries) e.key: PlanNode(e.value as Map<String, dynamic>)},
      figures = (j['figures'] as Map<String, dynamic>).cast<String, String>(),
      desert = _rings(j['desert']),
      jungle = _rings(j['jungle']),
      basins = {for (final e in (j['basins'] as Map<String, dynamic>).entries) e.key: _point(e.value)},
      routes = [for (final r in j['routes'] as List) PlanRoute(r as Map<String, dynamic>)],
      sprites = [for (final s in j['sprites'] as List) PlanSprite(s as Map<String, dynamic>)] {
    _turnCities();
  }

  final String seed;
  final double width, height, scale;
  final Map<String, PlanNode> nodes;

  /// Startfeld jeder Figur
  final Map<String, String> figures;
  final List<List<Offset>> desert, jungle;
  final Map<String, Offset> basins;
  final List<PlanRoute> routes;
  final List<PlanSprite> sprites;

  /// Städte an West- und Ostküste blicken im Raum zu ihrem Hafen. Auf dem flachen Plan verdecken sie ihn, hier lägen Schiffe hinter Häusern.
  void _turnCities() {
    for (final (i, s) in sprites.indexed) {
      final city = s.model.startsWith('stadt-') ? s.model.substring(6) : null, basin = basins[city], sea = nodes[city]?.sea;
      if (basin == null || sea == null || sea.dx.abs() < .5) continue;
      sprites[i] = PlanSprite.at(s.model, basin - Offset(sea.dx.sign * 3.35 * unit * scale, 0), s.scale * .94, sea.dx.sign * -74);
    }
  }

  /// So viele Planeinheiten ergeben eine Welteinheit, passend zu den Modellen.
  static const unit = 20.0;

  Offset toWorld(Offset p) => Offset((p.dx - width / 2) / unit, (p.dy - height / 2) / unit);
  vm.Vector3 at(String node, [double y = 0]) {
    final p = toWorld(nodes[node]!.at);
    return vm.Vector3(p.dx, y, p.dy);
  }

  Offset get half => Offset(width / 2 / unit, height / 2 / unit);

  /// Seeweg über mehrere Felder als dichte Punktfolge in Weltkoordinaten
  List<Offset> voyage(List<String> path) {
    final out = [toWorld(nodes[path.first]!.at)];
    for (var i = 1; i < path.length; i++) {
      final route = routes.where((r) => r.from == path[i - 1] && r.to == path[i]).firstOrNull;
      if (route != null) {
        for (var k = 0; k <= 12; k++) {
          out.add(toWorld(route.at(k / 12)));
        }
      }
      out.add(toWorld(nodes[path[i]]!.at));
    }
    return out;
  }
}
