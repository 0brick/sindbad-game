import 'dart:math' as math;
import 'dart:typed_data';
import 'dart:ui' show Offset;

import 'package:flutter_scene/gpu.dart' as gpu;
import 'package:flutter_scene/scene.dart';

import 'plan.dart';

double smooth(double a, double b, double x) {
  final t = ((x - a) / (b - a)).clamp(0.0, 1.0);
  return t * t * (3 - 2 * t);
}

/// Weiches Zufallsfeld auf Ganzzahlgitter, −1 bis 1. Eigene Fassung, weil die der Engine im Browser abweicht.
double noise2(double x, double y, int seed) {
  double corner(int i, int j) {
    var n = (i * 374761 + j * 668265 + seed * 9871) & 0x3ffffff;
    n = ((n ^ (n >> 13)) * 1274) & 0x3ffffff;
    n = ((n ^ (n >> 11)) * 2683) & 0x3ffffff;
    return (n ^ (n >> 7)) % 20001 / 10000 - 1;
  }

  final i = x.floor(), j = y.floor(), u = smooth(0, 1, x - i), v = smooth(0, 1, y - j);
  return (corner(i, j) * (1 - u) + corner(i + 1, j) * u) * (1 - v) + (corner(i, j + 1) * (1 - u) + corner(i + 1, j + 1) * u) * v;
}

/// Abstandsfelder des Plans: daraus entstehen Festland, Küstenlinien und Brandung.
class Fields {
  Fields(this.plan, Map<String, dynamic> outlines) : w = ((plan.half.dx + margin) * 2 / cell).round(), h = ((plan.half.dy + margin) * 2 / cell).round() {
    final n = w * h, desert = Uint8List(n), jungle = Uint8List(n);
    _fill(desert, plan.desert);
    _fill(jungle, plan.jungle);
    final basins = [for (final b in plan.basins.values) plan.toWorld(b)];
    final cities = [for (final s in plan.sprites) if (s.model.startsWith('stadt-')) (plan.toWorld(s.at), s.turn.abs() > 45)];
    final land = Uint8List(n), wooded = Uint8List(n);
    for (var j = 0, i = 0; j < h; j++) {
      for (var k = 0; k < w; k++, i++) {
        if (desert[i] + jungle[i] == 0) continue;
        final p = Offset((k + .5) * cell - w * cell / 2, (j + .5) * cell - h * cell / 2);
        // Das Hafenbecken schneidet ins Land, aber nicht unter die Häuser
        final harbour = basins.any((b) => (p - b).distance < 1.95 * plan.scale) && !cities.any((c) {
                  final d = p - c.$1, across = c.$2 ? d.dy : d.dx, deep = c.$2 ? d.dx : d.dy;
                  return across.abs() < 3.4 && deep.abs() < 1.15;
                });
        if (!harbour) land[i] = 1;
        wooded[i] = jungle[i];
      }
    }
    inland = _signed(land);
    wood = _blur(_blur(Float32List.fromList([for (final v in wooded) v.toDouble()])));
    final solid = Uint8List.fromList(land);
    _fill(solid, [
      for (final s in plan.sprites)
        // Was selbst schwimmt, zieht keine Uferlinie
        if (!s.model.startsWith('schiff-') && s.model != 'wal')
          if (outlines[s.model] case final List<dynamic> hull)
          [
            for (final q in hull)
              () {
                final a = -s.turn * math.pi / 180, x = (q[0] as num) * s.scale, z = (q[1] as num) * s.scale;
                return s.at + Offset((x * math.cos(a) + z * math.sin(a)) * Plan.unit, (z * math.cos(a) - x * math.sin(a)) * Plan.unit);
              }(),
          ],
    ], each: true);
    shore = _signed(solid);
    _flat = [
      for (final s in plan.sprites)
        if (s.model.startsWith(RegExp('stadt-|hafen-klein|karawane|zelte|oase|ruine|hoehle|steg'))) (plan.toWorld(s.at), s.model.startsWith('stadt-') ? 4.2 : 1.5),
    ];
  }

  static const cell = .1;

  /// So weit ragt das Blatt über die Karte hinaus
  static const margin = 3.0;

  final Plan plan;
  final int w, h;

  /// Abstand zur Küste in Welteinheiten, im Land positiv. `shore` zählt auch die Inseln als Land.
  late final Float32List inland, shore;

  /// Anteil Dschungel
  late final Float32List wood;
  late final List<(Offset, double)> _flat;

  double sample(Float32List f, double x, double z) {
    final u = ((x + w * cell / 2) / cell - .5).clamp(0.0, w - 1.001), v = ((z + h * cell / 2) / cell - .5).clamp(0.0, h - 1.001);
    final i = u.floor(), j = v.floor(), a = u - i, b = v - j, k = j * w + i;
    return (f[k] * (1 - a) + f[k + 1] * a) * (1 - b) + (f[k + w] * (1 - a) + f[k + w + 1] * a) * b;
  }

  double edge(double x, double z) => math.min(plan.half.dx - x.abs(), plan.half.dy - z.abs());

  /// Höhe des Geländes. Ebene Bauplätze, dazwischen Hügel, am Blattrand flach wie Papier.
  double height(double x, double z) {
    final d = sample(inland, x, z);
    if (d <= -.45) return -.3;
    var y = d < 0 ? -.3 * smooth(0, .45, -d) : .27 * smooth(0, .38, d);
    if (d > .8) {
      var free = 1.0;
      for (final (p, r) in _flat) {
        free = math.min(free, smooth(r * .75, r * 1.5, (Offset(x, z) - p).distance));
      }
      final hills = math.max(0.0, .35 + .75 * noise2(x * .34, z * .34, 3) + .32 * noise2(x * .9, z * .9, 4) + .12 * noise2(x * 2.3, z * 2.3, 6));
      y += free * smooth(.8, 3.6, d) * hills * 1.15;
    }
    final e = smooth(.1, 1.8, edge(x, z) + .3 * noise2(x * .6, z * .6, 8));
    return y * e + .012 * (1 - e) * (d > 0 ? 1 : 0);
  }

  /// Einfärbung fürs Wassermaterial: Abstand zum Ufer, nahe der Küste feiner aufgelöst
  Texture2D shoreTexture() {
    final px = Uint8List(w * h * 4);
    for (var i = 0; i < shore.length; i++) {
      final d = -shore[i], s = d.sign * math.sqrt(math.min(1, d.abs() / 8));
      px[i * 4] = px[i * 4 + 1] = px[i * 4 + 2] = ((s + 1) * 127.5).round();
      px[i * 4 + 3] = 255;
    }
    return Texture2D.fromPixels(px, w, h, content: TextureContent.data, sampling: const TextureSampling(mipmaps: false, addressMode: gpu.SamplerAddressMode.clampToEdge));
  }

  /// Dreiecksnetz des Festlands
  MeshGeometry terrain() {
    const step = 2;
    final cols = (w - 1) ~/ step + 1, rows = (h - 1) ~/ step + 1, index = Int32List(cols * rows)..fillRange(0, cols * rows, -1);
    final pos = <double>[], uv = <double>[], uv1 = <double>[], tri = <int>[];
    int vertex(int c, int r) {
      final k = r * cols + c;
      if (index[k] >= 0) return index[k];
      final x = (c * step + .5) * cell - w * cell / 2, z = (r * step + .5) * cell - h * cell / 2;
      pos.addAll([x, height(x, z), z]);
      uv.addAll([sample(inland, x, z), sample(wood, x, z)]);
      uv1.addAll([edge(x, z), 0]);
      return index[k] = pos.length ~/ 3 - 1;
    }

    bool near(int c, int r) {
      final x = (c * step + .5) * cell - w * cell / 2, z = (r * step + .5) * cell - h * cell / 2;
      return inland[(r * step) * w + c * step] > -.4 && edge(x, z) > -.05;
    }

    for (var r = 0; r < rows - 1; r++) {
      for (var c = 0; c < cols - 1; c++) {
        if (!(near(c, r) && near(c + 1, r) && near(c, r + 1) && near(c + 1, r + 1))) continue;
        final a = vertex(c, r), b = vertex(c + 1, r), d = vertex(c, r + 1), e = vertex(c + 1, r + 1);
        tri.addAll([a, d, b, b, d, e]);
      }
    }
    return MeshGeometry.fromArrays(positions: Float32List.fromList(pos), texCoords: Float32List.fromList(uv), texCoords1: Float32List.fromList(uv1), indices: tri);
  }

  /// Füllt Flächen zeilenweise. Mit `each` zählt jede Fläche für sich, sonst gelten innere Ringe als Loch.
  void _fill(Uint8List mask, List<List<Offset>> rings, {bool each = false}) {
    if (each) {
      for (final ring in rings) {
        _fill(mask, [ring]);
      }
      return;
    }
    final world = [for (final ring in rings) [for (final p in ring) plan.toWorld(p)]];
    for (var j = 0; j < h; j++) {
      final z = (j + .5) * cell - h * cell / 2, cuts = <double>[];
      for (final ring in world) {
        for (var i = 0; i < ring.length; i++) {
          final a = ring[i], b = ring[(i + 1) % ring.length];
          if ((a.dy > z) != (b.dy > z)) cuts.add(a.dx + (z - a.dy) / (b.dy - a.dy) * (b.dx - a.dx));
        }
      }
      cuts.sort();
      for (var i = 0; i + 1 < cuts.length; i += 2) {
        final from = math.max(0, ((cuts[i] + w * cell / 2) / cell - .5).ceil()), to = math.min(w - 1, ((cuts[i + 1] + w * cell / 2) / cell - .5).floor());
        for (var k = from; k <= to; k++) {
          mask[j * w + k] = 1;
        }
      }
    }
  }

  Float32List _signed(Uint8List mask) {
    final toLand = _distance(mask, 1), toSea = _distance(mask, 0), out = Float32List(mask.length);
    for (var i = 0; i < out.length; i++) {
      out[i] = (mask[i] == 1 ? toSea[i] - .5 : .5 - toLand[i]) * cell;
    }
    return _blur(out);
  }

  Float32List _blur(Float32List f) {
    final out = Float32List.fromList(f);
    for (var j = 1; j < h - 1; j++) {
      for (var i = 1, k = j * w + 1; i < w - 1; i++, k++) {
        out[k] = (f[k] * 4 + (f[k - 1] + f[k + 1] + f[k - w] + f[k + w]) * 2 + f[k - w - 1] + f[k - w + 1] + f[k + w - 1] + f[k + w + 1]) / 16;
      }
    }
    return out;
  }

  /// Genauer Abstand zur nächsten Zelle mit dem Wert `value`, in Zellen (Felzenszwalb und Huttenlocher).
  Float32List _distance(Uint8List mask, int value) {
    const far = 1e9;
    final g = Float64List(w * h), out = Float32List(w * h), n = math.max(w, h);
    final f = Float64List(n), d = Float64List(n), v = Int32List(n), z = Float64List(n + 1);
    for (var i = 0; i < g.length; i++) {
      g[i] = mask[i] == value ? 0 : far;
    }
    void line(int start, int stride, int count) {
      for (var q = 0; q < count; q++) {
        f[q] = g[start + q * stride];
      }
      var k = 0;
      v[0] = 0;
      z[0] = -far;
      z[1] = far;
      for (var q = 1; q < count; q++) {
        var s = ((f[q] + q * q) - (f[v[k]] + v[k] * v[k])) / (2 * q - 2 * v[k]);
        while (s <= z[k]) {
          k--;
          s = ((f[q] + q * q) - (f[v[k]] + v[k] * v[k])) / (2 * q - 2 * v[k]);
        }
        v[++k] = q;
        z[k] = s;
        z[k + 1] = far;
      }
      k = 0;
      for (var q = 0; q < count; q++) {
        while (z[k + 1] < q) {
          k++;
        }
        d[q] = (q - v[k]) * (q - v[k]) + f[v[k]];
      }
      for (var q = 0; q < count; q++) {
        g[start + q * stride] = d[q];
      }
    }

    for (var x = 0; x < w; x++) {
      line(x, w, h);
    }
    for (var y = 0; y < h; y++) {
      line(y * w, 1, w);
    }
    for (var i = 0; i < out.length; i++) {
      out[i] = math.sqrt(math.min(g[i], 1e6));
    }
    return out;
  }
}
