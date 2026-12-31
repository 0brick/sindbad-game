import 'dart:math' as math;
import 'dart:ui' show Offset, Size;

import 'package:flutter_scene/scene.dart';
import 'package:vector_math/vector_math.dart' as vm;

import 'fields.dart';

/// Kamera über dem Tisch: schwenken, zoomen, drehen. Nah am Meer blickt sie flach, aus der Höhe fast senkrecht.
class Rig {
  static const near = 7.0, far = 66.0, fov = 34 * math.pi / 180;

  Offset target = Offset.zero, _wantTarget = Offset.zero;
  double distance = far, _wantDistance = far, yaw = 0, _wantYaw = 0;
  Offset limit = const Offset(25, 17.5);

  /// Der Teil des Bildes, den keine Tafel verdeckt: seine Mitte in halben Bildhöhen, gemessen von der Bildmitte, und sein Anteil an Breite und Höhe
  static const whole = (at: Offset.zero, share: Size(1, 1));
  ({Offset at, Size share}) free = whole;
  Offset _shift = Offset.zero;

  /// Ruckeln bei Treffern, klingt von selbst ab
  double shake = 0;
  double _time = 0;
  ({Offset target, double distance, double yaw, Offset pan, double zoom, double turn, double t, double seconds})? _from;

  /// Was die Kamera im Blick behält, solange niemand die Karte verschiebt
  Offset Function()? _follow;

  /// Geschwindigkeit im letzten Bild. Ein neuer Flug übernimmt sie, statt aus dem Stand zu beginnen.
  Offset _pan = Offset.zero;
  double _zoom = 0, _turn = 0;

  static double _pitch(double distance) => vm.radians(36 + 30 * smooth(10, 58, distance));
  double get pitch => _pitch(distance);

  /// Verschiebt den Ausschnitt um eine Strecke auf der Karte.
  void pan(Offset world) {
    _from = null;
    _follow = null;
    _wantTarget = _clamp(_wantTarget - world);
  }

  void zoom(double factor, [Offset? towards]) {
    _from = null;
    final before = _wantDistance;
    _wantDistance = (_wantDistance * factor).clamp(near, far);
    if (towards != null && _follow == null) _wantTarget = _clamp(towards + (_wantTarget - towards) * (_wantDistance / before));
  }

  void rotate(double angle) {
    _from = null;
    _wantYaw += angle;
  }

  /// Lässt los, was die Kamera verfolgt, und bleibt stehen.
  void release() => _follow = null;

  /// Fliegt in einem Bogen zu einer Stelle. Mit `follow` bleibt die Kamera danach an dem, was sich dort bewegt.
  void flyTo(Offset to, {double? distance, double? yaw, double seconds = 1.4, Offset Function()? follow}) {
    _follow = follow;
    _from = seconds <= 0 ? null : (target: target, distance: this.distance, yaw: this.yaw, pan: _pan, zoom: _zoom, turn: _turn, t: 0, seconds: seconds);
    _wantTarget = _clamp(to);
    _wantDistance = (distance ?? _wantDistance).clamp(near, far);
    // Den kürzeren Drehsinn nehmen
    final turn = (yaw ?? _wantYaw) - this.yaw;
    _wantYaw = this.yaw + math.atan2(math.sin(turn), math.cos(turn));
    if (_from == null) {
      target = _wantTarget;
      this.distance = _wantDistance;
      this.yaw = _wantYaw;
    }
  }

  /// Kleinster Abstand, aus dem bei Blick auf `mid` nach Norden alle Punkte mit Rand ins Bild passen
  static double fit(Iterable<Offset> points, Offset mid, double aspect, [Size share = const Size(1, 1)]) {
    const step = 1.0;
    final tan = math.tan(fov / 2);
    var d = 15.0;
    bool inside(Offset p) {
      final look = _pitch(d), q = p - mid, depth = d - q.dy * math.cos(look);
      return depth > 0 && q.dx.abs() < .76 * share.width * depth * tan * aspect && q.dy.abs() * math.sin(look) < .68 * share.height * depth * tan;
    }

    while (d < far && !points.every(inside)) {
      d += step;
    }
    return math.min(d, far);
  }

  /// Bewegt sich der Ausschnitt so, dass man es sieht? Das letzte unmerkliche Nachlaufen zählt nicht.
  bool get moving {
    final far = distance * .002;
    return _from != null || shake > 0 || (target - _wantTarget).distance > far || (distance - _wantDistance).abs() > far || (yaw - _wantYaw).abs() > .002 || (_shift - free.at).distance > .004;
  }

  void update(double dt) {
    _time += dt;
    _shift = Offset.lerp(_shift, free.at, 1 - math.exp(-dt * 5))!;
    shake = math.max(0, shake - dt * 1.6);
    final before = (target, distance, yaw);
    if (_follow case final at?) {
      final now = _clamp(at());
      // Der Ausschnitt fährt mit, ein Rest an Abstand klingt darunter ab
      if (_from == null) target += now - _wantTarget;
      _wantTarget = now;
    }
    if (_from case final f?) {
      final t = math.min(1.0, f.t + dt / f.seconds), e = t * t * t * (t * (6 * t - 15) + 10);
      // Lange Flüge steigen unterwegs auf, damit man sieht, wohin es geht
      final lift = math.sin(e * math.pi) * math.min(14.0, (_wantTarget - f.target).distance * .35);
      // Mitgebrachter Schwung läuft in gut einer Sekunde aus
      final out = math.min(1.2, f.seconds), u = math.min(1.0, t * f.seconds / out), drift = out * (u - u * u * u * (6 - u * (8 - 3 * u)));
      target = Offset.lerp(f.target, _wantTarget, e)! + f.pan * drift;
      distance = f.distance + (_wantDistance - f.distance) * e + lift + f.zoom * drift;
      yaw = f.yaw + (_wantYaw - f.yaw) * e + f.turn * drift;
      _from = t >= 1 ? null : (target: f.target, distance: f.distance, yaw: f.yaw, pan: f.pan, zoom: f.zoom, turn: f.turn, t: t, seconds: f.seconds);
    } else {
      final k = 1 - math.exp(-dt * 11);
      target = Offset.lerp(target, _wantTarget, k)!;
      distance += (_wantDistance - distance) * k;
      yaw += (_wantYaw - yaw) * k;
    }
    if (dt > 0) {
      _pan = (target - before.$1) / dt;
      _zoom = (distance - before.$2) / dt;
      _turn = (yaw - before.$3) / dt;
    }
  }

  PerspectiveCamera get camera {
    final p = pitch, j = shake * shake * distance * .012;
    // Rückt das Ziel in die Mitte der freien Fläche. Aus der Höhe bleibt der obere Kartenrand im Bild
    final half = distance * math.tan(fov / 2), right = _shift.dx * half, back = -_shift.dy * (1 - .6 * smooth(34, 60, distance)) * half / math.sin(p);
    final at = target + Offset(math.sin(yaw) * back - math.cos(yaw) * right, math.cos(yaw) * back + math.sin(yaw) * right);
    final look = vm.Vector3(at.dx + math.sin(_time * 61) * j, math.sin(_time * 53) * j, at.dy + math.cos(_time * 47) * j);
    final eye = look + vm.Vector3(math.sin(yaw) * math.cos(p), math.sin(p), math.cos(yaw) * math.cos(p)) * distance;
    return PerspectiveCamera(position: eye, target: look, fovRadiansY: fov, fovNear: .3, fovFar: 260);
  }

  /// Stelle auf dem Meer unter einem Bildpunkt
  Offset? ground(Offset point, Size view) {
    final ray = camera.screenPointToRay(vm.Vector2(point.dx, point.dy), Size2D(view.width, view.height));
    if (ray.direction.y > -.02) return null;
    final p = ray.origin + ray.direction * (-ray.origin.y / ray.direction.y);
    return Offset(p.x, p.z);
  }

  Offset _clamp(Offset p) => Offset(p.dx.clamp(-limit.dx, limit.dx), p.dy.clamp(-limit.dy, limit.dy));
}
