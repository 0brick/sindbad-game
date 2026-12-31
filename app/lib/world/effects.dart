import 'dart:math' as math;
import 'dart:typed_data';
import 'dart:ui' show Offset;

import 'package:flutter_scene/gpu.dart' as gpu;
import 'package:flutter_scene/scene.dart';
import 'package:vector_math/vector_math.dart' as vm;

import 'models.dart';
import 'stage.dart';

/// Kurze Erscheinungen auf der Karte: Gischt, Gold, Rauch, Blitze. Jede räumt sich selbst wieder weg.
class Effects {
  Effects(this.stage) {
    stage.scene.add(_root);
    _wake = ParticleSystem(
      maxParticles: 420,
      shape: _WakeShape(stage),
      spawner: Spawner(),
      lifetime: const UniformFloat(.9, 1.7),
      startSpeed: const UniformFloat(.05, .3),
      startSize: const UniformFloat(.10, .26),
      startRotation: const UniformFloat(0, 6.28),
      modules: [SizeOverLifeModule(CurveFloat(ParticleCurve(const [ParticleKeyframe(0, .5), ParticleKeyframe(1, 2.2)]))), _fade(vm.Vector4(1, 1, 1, .62), vm.Vector4(.85, .97, 1, 0))],
    );
    _root.add(Node(name: 'kielwasser')..addComponent(ParticleEmitterComponent(system: _wake, material: _soft())));
  }

  final Stage stage;
  final _root = Node(name: 'effekte');
  final _running = <(Node, double Function(double dt), void Function()?)>[];
  final _random = math.Random();
  late final ParticleSystem _wake;

  static final _dot = _texture(64, (x, y) {
    final r = math.sqrt(x * x + y * y);
    return (1, 1, 1, math.pow(math.max(0, 1 - r), 1.4).toDouble());
  });
  // Tropfen, Schaum und Funken haben eine Tuschekante wie der Rest der Welt
  static final _drop = _texture(64, (x, y) {
    final r = math.sqrt(x * x + y * y), ink = r > .70 ? 1.0 : 0.0;
    return (1 - .75 * ink, 1 - .62 * ink, 1 - .45 * ink, r < .86 ? 1 : math.max(0, (1 - r) / .14));
  });
  static final _coin = _texture(64, (x, y) {
    final r = math.sqrt(x * x + y * y), alpha = r < .94 ? 1.0 : math.max(0, (1 - r) / .06);
    if (r > .82) return (.22, .10, .02, alpha);
    if (r > .55 && r < .68) return (.62, .36, .05, alpha);
    return (x + y).abs() < .22 && r < .5 ? (1.0, .92, .55, alpha) : (.95, .68, .14, alpha);
  });
  static final _star = _texture(64, (x, y) {
    final r = math.sqrt(x * x + y * y), rays = math.max(0, 1 - r) / (1 + 90 * (x * y).abs());
    return (1, 1, 1, math.min(1, rays * 1.1 + math.max(0, 1 - r * 3.2) * .8));
  });

  static Texture2D _texture(int n, (num, num, num, num) Function(double x, double y) f) {
    final b = Uint8List(n * n * 4);
    for (var j = 0; j < n; j++) {
      for (var i = 0; i < n; i++) {
        final (r, g, bl, a) = f((i + .5) / n * 2 - 1, (j + .5) / n * 2 - 1);
        final at = (j * n + i) * 4;
        b[at] = (r * 255).round().clamp(0, 255);
        b[at + 1] = (g * 255).round().clamp(0, 255);
        b[at + 2] = (bl * 255).round().clamp(0, 255);
        b[at + 3] = (a * 255).round().clamp(0, 255);
      }
    }
    return Texture2D.fromPixels(b, n, n, sampling: const TextureSampling(mipmaps: true, addressMode: gpu.SamplerAddressMode.clampToEdge));
  }

  static SpriteMaterial _soft([Texture2D? t, bool add = false]) => SpriteMaterial(colorTexture: t ?? _dot)..blending = add ? MaterialBlending.additive : MaterialBlending.normal;
  static ColorOverLifeModule _fade(vm.Vector4 a, vm.Vector4 b, [double hold = .35]) => ColorOverLifeModule(GradientColor(ColorGradient([ColorStop(0, a), ColorStop(hold, a), ColorStop(1, b)])));

  void _spawn(vm.Vector3 at, ParticleSystem system, SpriteMaterial material, double seconds) {
    final node = Node(name: 'teilchen')
      ..position = at
      ..addComponent(ParticleEmitterComponent(system: system, material: material));
    _run(node, seconds);
  }

  void _run(Node node, double seconds, {void Function(double t)? each, void Function()? done}) {
    var t = 0.0;
    _root.add(node);
    _running.add((
      node,
      (dt) {
        t += dt;
        each?.call(math.min(1, t / seconds));
        return seconds - t;
      },
      done,
    ));
  }

  ParticleSystem _burst(int count, {required EmitterShape shape, required FloatDistribution speed, required FloatDistribution size, required FloatDistribution life, double fall = 0, double over = .05, List<ParticleModule> modules = const [], ColorDistribution? color, double spin = 0}) => ParticleSystem(
    maxParticles: count + 8,
    shape: shape,
    spawner: over <= .05 ? Spawner(bursts: [ParticleBurst(time: 0, count: count)]) : Spawner(rate: count / over),
    looping: false,
    duration: math.max(.05, over),
    lifetime: life,
    startSpeed: speed,
    startSize: size,
    startRotation: const UniformFloat(0, 6.28),
    startAngularVelocity: UniformFloat(-spin, spin),
    startColor: color,
    gravity: vm.Vector3(0, -fall, 0),
    modules: [if (spin > 0) const RotationModule(), ...modules],
    seed: _random.nextInt(1 << 30),
  );

  /// Aufspritzendes Wasser bei Ankunft
  void splash(vm.Vector3 at, {double power = 1}) {
    _spawn(
      at,
      _burst((46 * power).round(), shape: ConeEmitterShape(angle: .95, radius: .45 * power), speed: UniformFloat(1.2 * power, 3.4 * power), size: const UniformFloat(.07, .20), life: const UniformFloat(.5, 1), fall: 7, modules: [_fade(vm.Vector4(.92, .99, 1, 1), vm.Vector4(.75, .95, 1, 0), .6)]),
      _soft(_drop),
      1.2,
    );
    _spawn(
      at + vm.Vector3(0, .05, 0),
      _burst(16, shape: const SphereEmitterShape(radius: .5), speed: const UniformFloat(.2, .7), size: const UniformFloat(.4, .9), life: const UniformFloat(.9, 1.5), modules: [SizeOverLifeModule(CurveFloat(ParticleCurve(const [ParticleKeyframe(0, .4), ParticleKeyframe(1, 1.8)]))), _fade(vm.Vector4(1, 1, 1, .5), vm.Vector4(1, 1, 1, 0), .1)]),
      _soft(),
      1.7,
    );
  }

  /// Münzen springen auf und regnen herab
  void gold(vm.Vector3 at, {int count = 42}) {
    _spawn(at + vm.Vector3(0, .5, 0), _burst(count, shape: const ConeEmitterShape(angle: .42, radius: .15), speed: const UniformFloat(3.6, 6.2), size: const UniformFloat(.17, .27), life: const UniformFloat(1.1, 1.8), fall: 8.5, over: .5, spin: 5, modules: [_fade(vm.Vector4(1.1, 1.05, 1, 1), vm.Vector4(1, 1, 1, 0), .82)]), _soft(_coin), 2.4);
    sparkle(at, color: vm.Vector4(1, .80, .30, 1), count: 18);
  }

  void sparkle(vm.Vector3 at, {vm.Vector4? color, int count = 30}) {
    final c = color ?? vm.Vector4(1, .95, .75, 1);
    _spawn(
      at + vm.Vector3(0, .8, 0),
      _burst(count, shape: const SphereEmitterShape(radius: 1), speed: const UniformFloat(.15, .8), size: const UniformFloat(.22, .62), life: const UniformFloat(.5, 1.3), over: .7, spin: 1.5, modules: [SizeOverLifeModule(CurveFloat(ParticleCurve(const [ParticleKeyframe(0, 0), ParticleKeyframe(.3, 1), ParticleKeyframe(1, 0)]))), _fade(c * 1.6, vm.Vector4(c.x, c.y, c.z, 0), .5)]),
      _soft(_star, true),
      2.2,
    );
  }

  void smoke(vm.Vector3 at, {bool dark = true, int count = 26, double size = 1}) {
    final c = dark ? vm.Vector4(.16, .13, .13, .75) : vm.Vector4(.95, .97, 1, .7);
    _spawn(
      at + vm.Vector3(0, .3, 0),
      _burst(count, shape: SphereEmitterShape(radius: .55 * size, hemisphere: true), speed: const UniformFloat(.3, 1.2), size: UniformFloat(.6 * size, 1.3 * size), life: const UniformFloat(.9, 1.9), over: .35, fall: -.7, modules: [LinearDragModule(1.2), SizeOverLifeModule(CurveFloat(ParticleCurve(const [ParticleKeyframe(0, .4), ParticleKeyframe(1, 1.7)]))), _fade(c, vm.Vector4(c.x, c.y, c.z, 0), .25)]),
      _soft(),
      2.6,
    );
  }

  /// Treffer: Sterne, Splitter, Ruck
  void hit(vm.Vector3 at) {
    stage.rig.shake = 1;
    _flash(at + vm.Vector3(0, 1.5, 0), vm.Vector3(1, .75, .35), 60, .3);
    _spawn(at + vm.Vector3(0, .9, 0), _burst(30, shape: const SphereEmitterShape(radius: .3), speed: const UniformFloat(2.5, 6), size: const UniformFloat(.3, .8), life: const UniformFloat(.25, .55), spin: 6, modules: [LinearDragModule(3), _fade(vm.Vector4(2.2, 1.5, .5, 1), vm.Vector4(1, .3, .05, 0), .3)]), _soft(_star, true), .8);
  }

  /// Ein Blitz aus heiterem Himmel
  void lightning(vm.Vector3 at) {
    stage.rig.shake = 1;
    final b = GeometryBuilder(deduplicate: false);
    void arm(vm.Vector3 from, vm.Vector3 to, double w, int steps, double wild) {
      var p = from;
      for (var i = 1; i <= steps; i++) {
        final q = from + (to - from) * (i / steps) + (i == steps ? vm.Vector3.zero() : vm.Vector3((_random.nextDouble() - .5) * wild, 0, (_random.nextDouble() - .5) * wild)), r = w * (1 - .55 * i / steps);
        for (final side in [vm.Vector3(1, 0, 0), vm.Vector3(0, 0, 1)]) {
          final v = [for (final corner in [p - side * r, p + side * r, q + side * r, q - side * r]) b.addVertex(corner)];
          b
            ..addTriangle(v[0], v[1], v[2])
            ..addTriangle(v[0], v[2], v[3])
            ..addTriangle(v[2], v[1], v[0])
            ..addTriangle(v[3], v[2], v[0]);
        }
        if (steps > 6 && i % 3 == 1) arm(q, q + vm.Vector3((_random.nextDouble() - .5) * 4, -1.6, (_random.nextDouble() - .5) * 3), r * .5, 4, .7);
        p = q;
      }
    }

    arm(at + vm.Vector3((_random.nextDouble() - .5) * 5, 15, -3), at, .13, 11, 1.7);
    final node = Node(name: 'blitz', mesh: Mesh(b.build(), stage.models.bolt))..shadowCastingMode = ShadowCastingMode.off;
    _run(node, .34, each: (t) => node.visible = t < .30 || (t > .5 && t < .85));
    _flash(at + vm.Vector3(0, 5, 0), vm.Vector3(.65, .8, 1), 900, .4, 40);
    smoke(at, count: 14, size: .8);
  }

  void _flash(vm.Vector3 at, vm.Vector3 color, double power, double seconds, [double range = 14]) {
    final light = PointLight(color: color, intensity: power, range: range);
    final node = Node(name: 'blitzlicht')
      ..position = at
      ..addComponent(PointLightComponent(light));
    _run(node, seconds, each: (t) => light.intensity = power * (1 - t) * (1 - t));
  }

  /// Windstoß, der ein Schiff umkreist
  void wind(vm.Vector3 at) => _spawn(
    at,
    _burst(70, shape: _SwirlShape(), speed: const ConstantFloat(1), size: const UniformFloat(.10, .30), life: const UniformFloat(.7, 1.3), over: 1.1, modules: [TurbulenceModule(strength: 2.2, frequency: .8), _fade(vm.Vector4(1, 1, 1, .75), vm.Vector4(.9, 1, 1, 0), .3)]),
    _soft(),
    2.6,
  );

  /// Feuerwerk über Basra
  void fireworks(vm.Vector3 at) {
    for (var i = 0; i < 9; i++) {
      final when = i * .55 + _random.nextDouble() * .3, hue = [vm.Vector4(1, .75, .25, 1), vm.Vector4(1, .3, .3, 1), vm.Vector4(.3, .9, .8, 1), vm.Vector4(.6, .55, 1, 1)][i % 4];
      final p = at + vm.Vector3((_random.nextDouble() - .5) * 9, 4.5 + _random.nextDouble() * 3, (_random.nextDouble() - .5) * 5);
      _run(
        Node(name: 'zünder'),
        when + .01,
        done: () {
          _flash(p, hue.xyz, 130, .5, 22);
          _spawn(p, _burst(70, shape: const SphereEmitterShape(radius: .1, surfaceOnly: true), speed: const UniformFloat(3.2, 5.2), size: const UniformFloat(.22, .5), life: const UniformFloat(.8, 1.6), fall: 2.2, modules: [LinearDragModule(1.6), _fade(hue * 2.2, vm.Vector4(hue.x, hue.y, hue.z, 0), .4)]), _soft(_star, true), 1.8);
        },
      );
    }
  }

  /// Eine Taube steigt vom Schiff auf und dreht eine Runde über der Stadt.
  Future<void> dove(Offset from, Offset over) async {
    final node = await stage.models.get('taube', scale: .30), actor = Actor(node, idle: 'flug');
    _run(
      node,
      3.4,
      each: (t) {
        actor.update(1 / 60);
        final a = t * 7.5, r = 1.8 * math.sin(math.min(1, t * 1.6) * math.pi / 2), c = Offset.lerp(from, over, math.min(1, t * 1.5))!;
        node
          ..position = vm.Vector3(c.dx + math.cos(a) * r, .8 + 4.4 * t, c.dy + math.sin(a) * r)
          ..rotation = vm.Quaternion.axisAngle(vm.Vector3(0, 1, 0), -a)
          ..scale = vm.Vector3.all(.30 * (t > .85 ? (1 - t) / .15 : 1));
      },
    );
  }

  /// Schatztruhe springt auf, Gold quillt heraus.
  Future<void> chest(Offset at) async {
    final node = await stage.models.get('truhe', scale: .9), p = vm.Vector3(at.dx, .1, at.dy);
    gold(p, count: 60);
    _run(
      node,
      2.2,
      each: (t) {
        final pop = t < .16 ? t / .16 : 1.0, s = .95 * (1 + 2.4 * math.pow(pop - 1, 3) + 1.4 * math.pow(pop - 1, 2)) * (t > .88 ? (1 - t) / .12 : 1);
        node
          ..position = p + vm.Vector3(0, .5 + .06 * math.sin(t * 22), 0)
          ..rotation = vm.Quaternion.axisAngle(vm.Vector3(0, 1, 0), .5 * math.sin(t * 5))
          ..scale = vm.Vector3.all(math.max(.01, s));
      },
    );
  }

  bool get running => _running.isNotEmpty;

  void tick(double dt) {
    _wake.spawner.rate = 46.0 * stage.ships.values.fold(0.0, (n, s) => n + s.way);
    for (final r in [..._running]) {
      if (r.$2(dt) > 0) continue;
      _running.remove(r);
      stage.models.release(r.$1);
      _root.remove(r.$1);
      r.$3?.call();
    }
  }
}

/// Schaum hinter jedem fahrenden Schiff
class _WakeShape extends EmitterShape {
  _WakeShape(this.stage);
  final Stage stage;
  final _random = math.Random(3);

  @override
  void sample(ParticleStorage s, int i) {
    final sailing = [for (final ship in stage.ships.values) if (ship.sailing) ship];
    if (sailing.isEmpty) {
      s.posY[i] = -5;
      return;
    }
    final ship = sailing[_random.nextInt(sailing.length)], a = ship.heading, side = _random.nextBool() ? 1.0 : -1.0, back = -.9 + _random.nextDouble() * 1.4, out = .22 + .12 * _random.nextDouble();
    s.posX[i] = ship.at.dx + math.sin(a) * back + math.cos(a) * side * out;
    s.posY[i] = .06;
    s.posZ[i] = ship.at.dy + math.cos(a) * back - math.sin(a) * side * out;
    s.velX[i] = math.cos(a) * side;
    s.velY[i] = 0;
    s.velZ[i] = -math.sin(a) * side;
  }
}

class _SwirlShape extends EmitterShape {
  final _random = math.Random(5);

  @override
  void sample(ParticleStorage s, int i) {
    final a = _random.nextDouble() * 6.28, r = .9 + _random.nextDouble() * .7;
    s.posX[i] = math.cos(a) * r;
    s.posY[i] = .2 + _random.nextDouble() * 1.8;
    s.posZ[i] = math.sin(a) * r;
    s.velX[i] = -math.sin(a) * 3.6;
    s.velY[i] = .6;
    s.velZ[i] = math.cos(a) * 3.6;
  }
}
