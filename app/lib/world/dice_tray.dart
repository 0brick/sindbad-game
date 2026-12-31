import 'dart:math' as math;

import 'package:flutter/services.dart';
import 'package:flutter/widgets.dart';
import 'package:flutter_scene/scene.dart';
import 'package:vector_math/vector_math.dart' as vm;

import 'dice_physics.dart';
import 'fields.dart' show smooth;
import 'models.dart';

/// Würfelschale mit einem Würfel, den man greift, schüttelt und wirft.
///
/// Der Server bestimmt die Zahl. Der Wurf selbst ist echte Physik; der Würfel wird im Flug so in sich
/// gedreht, dass am Ende die Zahl des Servers oben liegt. Solange sie fehlt, fliegt er in Zeitlupe weiter.
class DiceController extends ChangeNotifier {
  DiceController._(this.scene, this._die, this._rimLight);

  static const radius = 3.0;
  static const _hand = 2.7;

  final Scene scene;

  /// Weckt die Ansicht. Solange nichts rollt, kostet die Schale keine Rechenzeit.
  final view = SceneViewController();
  final Node _die;
  final DirectionalLight _rimLight;

  static Future<DiceController> load() async {
    final models = await Models.load();
    for (final m in [models.matt, models.shine]) {
      m.parameters.setFloat('schraffur', 0);
    }
    final scene = Scene()
      ..environment = EnvironmentMap.fromSky(GradientSkySource(zenithColor: vm.Vector3(.9, .8, .66), horizonColor: vm.Vector3(.7, .5, .32), groundColor: vm.Vector3(.2, .1, .07)))
      ..environmentIntensity = .55;
    final light = DirectionalLight(direction: vm.Vector3(.45, -1, -.35).normalized(), color: vm.Vector3(1, .86, .66), intensity: 3.6, castsShadow: true, shadowMaxDistance: 24, shadowCascadeCount: 1, shadowMapResolution: 1024);
    scene
      ..directionalLight = light
      ..add(Node(name: 'schale', mesh: Mesh(_bowl(), models.matt)));
    final die = await models.get('wuerfel', scale: .94);
    scene.add(die);
    return DiceController._(scene, die, light).._reset();
  }

  /// Kurzes Poltern mit der Wucht des Aufschlags
  void Function(double force)? onHit;

  /// Klappern beim Schütteln
  void Function()? onRattle;

  /// Der Würfel ist aus der Hand, der Server soll jetzt würfeln.
  void Function()? onThrown;
  void Function(int value)? onSettled;

  /// Der Server hat zum Wurf nichts gesagt.
  void Function()? onLost;

  /// Darf gerade gegriffen werden?
  bool armed = false;
  bool _held = false, _auto = false;
  double _heldFor = 0;
  vm.Vector3 _at = vm.Vector3.zero(), _speed = vm.Vector3.zero(), _spin = vm.Vector3.zero(), _goal = vm.Vector3.zero();
  vm.Quaternion _turn = vm.Quaternion.identity();
  final _trail = <(double, vm.Vector3)>[];
  double _clock = 0, _lastRattle = 0;

  DiceThrow? _throw;
  double _t = 0, _swap = 0, _tumbleEnd = 0, _waited = 0;
  int? _value;
  int _nextHit = 0;
  bool _settled = false;

  /// Lage, in der der Würfel zuletzt gezeichnet wurde
  Object? _posed;

  bool get held => _held;
  bool get flying => _throw != null && !_settled;
  bool get settled => _settled;

  /// Liegt alles still? Dann bleibt das letzte Bild einfach stehen.
  bool get resting {
    if (_held || flying) return false;
    if ((_lean - (_settled ? 1 : 0)).abs() > .004) return false;
    return _settled || (_at.y < .505 && _speed.x.abs() + _speed.z.abs() < .02 && _speed.y.abs() < 1 && _spin.length < .05 && (_turn.y - _rest.y).abs() + (_turn.w - _rest.w).abs() < .002);
  }

  static final _rest = vm.Quaternion.axisAngle(vm.Vector3(0, 1, 0), .5);

  @override
  void notifyListeners() {
    view.requestFrame();
    super.notifyListeners();
  }

  void _reset() {
    _throw = null;
    _value = null;
    _settled = false;
    _held = false;
    _at = vm.Vector3(0, .5, .2);
    _speed = vm.Vector3.zero();
    _spin = vm.Vector3.zero();
    _turn = _rest.clone();
  }

  /// Legt den Würfel bereit.
  void arm() {
    _reset();
    armed = true;
    notifyListeners();
  }

  void disarm() {
    armed = false;
    _held = false;
    notifyListeners();
  }

  bool grab(vm.Vector3 at, {bool auto = false}) {
    if (!armed || _held || flying) return false;
    _held = true;
    _auto = auto;
    _heldFor = 0;
    _goal = vm.Vector3(at.x, _hand, at.z);
    _trail.clear();
    notifyListeners();
    return true;
  }

  void drag(vm.Vector3 to) {
    if (_held) _goal = vm.Vector3(to.x, _hand, to.z);
  }

  /// Loslassen. Gibt `false` zurück, wenn der Würfel nur angetippt wurde und liegen bleibt.
  bool release() {
    if (!_held) return false;
    _held = false;
    final recent = _trail.where((e) => _clock - e.$1 < .11).toList();
    var throwSpeed = recent.length < 2 ? vm.Vector3.zero() : (recent.last.$2 - recent.first.$2) / math.max(.016, recent.last.$1 - recent.first.$1);
    if (throwSpeed.length < 4) {
      if (_heldFor < .35) {
        notifyListeners();
        return false;
      }
      // Ohne Schwung losgelassen: je länger geschüttelt, desto kräftiger der Wurf nach vorn
      throwSpeed = vm.Vector3(math.sin(_clock * 7) * 3, 0, -6 - 3 * math.min(2, _heldFor));
    }
    final speed = throwSpeed.length.clamp(6.0, 21.0), v = throwSpeed.normalized() * speed;
    final r = math.Random();
    _start(
      DiceThrow.run(
        from: _at.clone(),
        velocity: vm.Vector3(v.x, 1.2, v.z),
        turn: _turn,
        spin: vm.Vector3(v.z * 1.5, 0, -v.x * 1.5) + vm.Vector3(r.nextDouble() - .5, r.nextDouble() - .5, r.nextDouble() - .5) * 9,
        radius: radius,
      ),
    );
    armed = false;
    onThrown?.call();
    notifyListeners();
    return true;
  }

  /// Zeigt den Wurf eines anderen Spielers.
  void play(int value, int seed) {
    _reset();
    armed = false;
    _start(DiceThrow.random(seed, radius));
    _value = value;
    _swap = 1;
    notifyListeners();
  }

  /// Die Zahl vom Server
  set result(int value) => _value = value;

  void _start(DiceThrow thrown) {
    _throw = thrown;
    _t = 0;
    _swap = 0;
    _waited = 0;
    _nextHit = 0;
    _settled = false;
    _value = null;
    // Bis hierhin taumelt er noch so stark, dass eine zusätzliche Drehung nicht auffällt
    _tumbleEnd = 0;
    for (var i = 1; i < thrown.poses.length; i++) {
      final up = faces.values.map((f) => turned(thrown.poses[i].turn, f).y).reduce(math.max);
      if (up < .94) _tumbleEnd = i / DiceThrow.rate;
    }
  }

  void tick(double dt) {
    dt = math.min(dt, .3);
    if (_throw case final thrown?) {
      _clock += dt;
      _fly(thrown, dt);
    } else {
      // Die Feder zur Hand bleibt nur in kleinen Schritten stabil, auch wenn wenige Bilder kommen
      for (var left = dt; left > 0; left -= .02) {
        final step = math.min(left, .02);
        _clock += step;
        _hold(step);
      }
      if (resting) {
        // Das unsichtbare Nachfedern endet hier, sonst käme die Ansicht nie zur Ruhe
        _at.y = .5;
        _speed.setZero();
        _spin.setZero();
        _turn = _rest.clone();
      }
    }
    // Jede Zuweisung weckt die Ansicht, auch eine ohne Unterschied
    final pose = (_at.x, _at.y, _at.z, _turn.x, _turn.y, _turn.z, _turn.w);
    if (pose == _posed) return;
    _posed = pose;
    _die
      ..position = _at
      ..rotation = _turn;
  }

  void _hold(double dt) {
    if (_held) {
      _heldFor += dt;
      final idle = _trail.length > 1 && (_trail.last.$2 - _trail.first.$2).length < .25;
      // Wer nur festhält, bei dem schüttelt die Hand von selbst
      final wobble = (_auto || idle) && _heldFor > .15 ? vm.Vector3(math.sin(_clock * 31) * .42, math.sin(_clock * 43) * .16, math.cos(_clock * 27) * .34) : vm.Vector3.zero();
      final want = _goal + wobble, before = _speed.clone();
      _speed += ((want - _at) * 420.0 - _speed * 34.0) * dt;
      _spin += vm.Vector3(_speed.z, _speed.x * .4, -_speed.x) * (dt * 14) - _spin * (dt * 3.2);
      if (before.dot(_speed) < 0 && _speed.length > 1.2 && _clock - _lastRattle > .07) {
        _lastRattle = _clock;
        onRattle?.call();
      }
      _trail.add((_clock, _goal.clone()));
      while (_trail.length > 30 || (_trail.isNotEmpty && _clock - _trail.first.$1 > .3)) {
        _trail.removeAt(0);
      }
    } else {
      // Zurück auf den Boden der Schale
      _speed.y -= 30 * dt;
      _speed.x *= math.exp(-dt * 6);
      _speed.z *= math.exp(-dt * 6);
      _spin.scale(math.exp(-dt * 10));
      if (_at.y <= .5 && _speed.y < 0) {
        if (_speed.y < -4) onHit?.call(-_speed.y * .5);
        _speed.y *= -.25;
        _at.y = .5;
      }
      _turn = _towards(_turn, _rest, 1 - math.exp(-dt * 9));
    }
    _at = _at + _speed * dt;
    _at.y = math.max(.5, _at.y);
    final w = _spin.length * dt;
    if (w > 1e-6) _turn = (vm.Quaternion.axisAngle(_spin.normalized(), w) * _turn)..normalize();
  }

  void _fly(DiceThrow thrown, double dt) {
    if (_settled) return;
    if (_value == null) {
      // Ohne Antwort vom Server darf der Würfel nicht zur Ruhe kommen
      final left = _tumbleEnd - .30 - _t;
      _waited += dt;
      dt *= smooth(-.02, .35, left).clamp(.03, 1.0);
      _t = math.min(_t + dt, math.max(_t, _tumbleEnd - .22));
    } else {
      _swap = math.min(1, _swap + dt / .24);
      _t += dt;
    }
    while (_nextHit < thrown.hits.length && thrown.hits[_nextHit].at <= _t) {
      onHit?.call(thrown.hits[_nextHit++].force);
    }
    final pose = thrown.at(_t);
    _at = pose.at.clone();
    _turn = pose.turn;
    if (_value case final v?) {
      final swap = swapFaces(thrown.up, v), e = _swap * _swap * (3 - 2 * _swap);
      _turn = pose.turn * _towards(vm.Quaternion.identity(), swap, e);
      if (e < 1) {
        var low = double.infinity;
        for (var c = 0; c < 8; c++) {
          low = math.min(low, _at.y + turned(_turn, vm.Vector3(c & 1 == 0 ? .5 : -.5, c & 2 == 0 ? .5 : -.5, c & 4 == 0 ? .5 : -.5)).y);
        }
        if (low < 0) _at.y -= low;
      }
      if (_t >= thrown.seconds && _swap >= 1) {
        _settled = true;
        onSettled?.call(v);
        notifyListeners();
      }
    } else if (_waited > 12) {
      // Keine Antwort: zurück in die Schale, der Spielstand kommt mit der nächsten Verbindung
      _reset();
      onLost?.call();
      notifyListeners();
    }
  }

  static vm.Quaternion _towards(vm.Quaternion a, vm.Quaternion b, double t) {
    final s = a.x * b.x + a.y * b.y + a.z * b.z + a.w * b.w < 0 ? -1.0 : 1.0, dot = (a.x * b.x + a.y * b.y + a.z * b.z + a.w * b.w).abs().clamp(0.0, 1.0);
    final angle = math.acos(dot), f = angle < 1e-3 ? 1 - t : math.sin((1 - t) * angle) / math.sin(angle), g = angle < 1e-3 ? t : math.sin(t * angle) / math.sin(angle);
    return vm.Quaternion(a.x * f + b.x * s * g, a.y * f + b.y * s * g, a.z * f + b.z * s * g, a.w * f + b.w * s * g)..normalize();
  }

  PerspectiveCamera camera(double aspect) {
    // Liegt der Würfel, beugt man sich zu ihm hinunter
    final close = _settled ? 1.0 : 0.0;
    _lean += (close - _lean) * .06;
    final target = vm.Vector3(_at.x * .35 * _lean, .3 + .2 * _lean, _at.z * .35 * _lean), far = (aspect < 1 ? 13.6 / math.max(aspect, .55) : 13.6) * (1 - .2 * _lean);
    final pitch = vm.radians(58 + 6 * _lean);
    return PerspectiveCamera(position: target + vm.Vector3(0, math.sin(pitch), math.cos(pitch)) * far, target: target, fovRadiansY: vm.radians(34), fovNear: .5, fovFar: 60);
  }

  double _lean = 0;

  /// Punkt in Handhöhe unter einem Bildpunkt
  vm.Vector3 handAt(Offset point, Size view) {
    final ray = camera(view.aspectRatio).screenPointToRay(vm.Vector2(point.dx, point.dy), Size2D(view.width, view.height));
    final p = ray.origin + ray.direction * ((_hand - ray.origin.y) / ray.direction.y), r = math.sqrt(p.x * p.x + p.z * p.z), most = radius + .5;
    return r > most ? vm.Vector3(p.x / r * most, _hand, p.z / r * most) : p;
  }

  set danger(bool on) {
    _rimLight.color = on ? vm.Vector3(1, .52, .40) : vm.Vector3(1, .86, .66);
    view.requestFrame();
  }

  /// Gedrechselte Schale: Holzrand, innen Leder mit eingelegtem Stern
  static Geometry _bowl() {
    final b = GeometryBuilder(deduplicate: false);
    const n = 96;
    const profile = <(double, double)>[(3.0, 0), (3.10, .06), (3.16, .55), (3.24, .82), (3.42, .95), (3.62, .88), (3.72, .60), (3.62, .15), (3.35, -.35), (3.0, -.5)];
    vm.Vector4 wood(int i, int j) {
      final g = .5 + .5 * math.sin(j * 9.1 + math.sin(i * .39) * 2.2), k = j == 4 ? 1.25 : 1.0;
      return j == 3 || j == 5 ? vm.Vector4(.62, .36, .08, 1) : vm.Vector4((.23 + .09 * g) * k, (.10 + .04 * g) * k, (.040 + .015 * g) * k, 1);
    }

    for (var j = 0; j < profile.length; j++) {
      for (var i = 0; i <= n; i++) {
        final a = i * 2 * math.pi / n;
        final (r, y) = profile[j];
        b.color(wood(i, j));
        b.addVertex(vm.Vector3(math.cos(a) * r, y, math.sin(a) * r));
      }
    }
    for (var j = 0; j < profile.length - 1; j++) {
      for (var i = 0; i < n; i++) {
        final p = j * (n + 1) + i, q = p + n + 1;
        b
          ..addTriangle(p, p + 1, q)
          ..addTriangle(q, p + 1, q + 1);
      }
    }
    final start = b.vertexCount;
    const rings = 26;
    for (var j = 0; j <= rings; j++) {
      for (var i = 0; i <= n; i++) {
        final a = i * 2 * math.pi / n, r = 3.02 * j / rings, wedge = (a / (math.pi / 4)) % 1, spike = 1 - (wedge - .5).abs() * 2;
        final star = r < 2.15 * (1 - spike * .72) && r > .28, ring = (r - 2.45).abs() < .08 || r < .28;
        final grain = 1 + .10 * math.sin(i * 12.7 + j * 7.3);
        b.color(star || ring ? vm.Vector4(.50, .27, .07, 1) : vm.Vector4(.17 * grain, .028 * grain, .026 * grain, 1));
        b.addVertex(vm.Vector3(math.cos(a) * r, 0, math.sin(a) * r));
      }
    }
    for (var j = 0; j < rings; j++) {
      for (var i = 0; i < n; i++) {
        final p = start + j * (n + 1) + i, q = p + n + 1;
        if (j > 0) b.addTriangle(p, p + 1, q);
        b.addTriangle(q, p + 1, q + 1);
      }
    }
    return b.build();
  }
}

/// Zeigt die Schale und nimmt Griff und Wurf entgegen: Maus, Finger oder Leertaste halten.
class DiceView extends StatelessWidget {
  const DiceView(this.dice, {super.key, this.focusNode, required this.label, this.onTapped});
  final DiceController dice;
  final FocusNode? focusNode;
  final String label;

  /// Nur angetippt statt gehalten
  final VoidCallback? onTapped;

  @override
  Widget build(BuildContext context) => LayoutBuilder(
    builder: (context, box) {
      final size = box.biggest;
      void up() {
        if (dice.held && !dice.release()) onTapped?.call();
      }

      return Semantics(
        button: true,
        enabled: dice.armed,
        label: label,
        // Vorleseprogramme können nicht halten: Aktivieren wirft
        onTap: dice.armed
            ? () {
                dice.grab(vm.Vector3(0, 0, 1), auto: true);
                Future.delayed(const Duration(milliseconds: 700), dice.release);
              }
            : null,
        child: Focus(
          focusNode: focusNode,
          autofocus: true,
          onKeyEvent: (_, e) {
            if (e.logicalKey != LogicalKeyboardKey.space && e.logicalKey != LogicalKeyboardKey.enter) return KeyEventResult.ignored;
            if (e is KeyDownEvent) dice.grab(vm.Vector3(0, 0, 1.2), auto: true);
            if (e is KeyUpEvent) up();
            return dice.armed || dice.held ? KeyEventResult.handled : KeyEventResult.ignored;
          },
          child: Listener(
            behavior: HitTestBehavior.opaque,
            onPointerDown: (e) => dice.grab(dice.handAt(e.localPosition, size)),
            onPointerMove: (e) => dice.drag(dice.handAt(e.localPosition, size)),
            onPointerUp: (_) => up(),
            onPointerCancel: (_) => up(),
            // Zwei verschieden große Ansichten je Bild zwingen den Browser, seine Zeichenfläche jedes Mal neu anzulegen.
            // Deshalb zeichnet die Schale nur in Bewegung, und ihr Bild bleibt auch stehen, wenn sich daneben etwas ändert.
            child: RepaintBoundary(
              child: SceneView(
                dice.scene,
                controller: dice.view,
                renderMode: SceneRenderMode.onDemand,
                cameraBuilder: (_) => dice.camera(size.aspectRatio),
                onTick: (_, dt) {
                  dice.tick(dt);
                  if (!dice.resting) dice.view.requestFrame(settleFrames: 2);
                },
              ),
            ),
          ),
        ),
      );
    },
  );
}
