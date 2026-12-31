import 'dart:convert';
import 'dart:math' as math;

import 'package:flutter/services.dart' show rootBundle;
import 'package:flutter_scene/scene.dart';
import 'package:vector_math/vector_math.dart' as vm;

/// Lädt Modelle und gibt ihnen den Tuschelook. Jede Datei wird nur einmal gelesen.
class Models {
  Models._(this.matt, this.shine, this.glow, this.bolt, this.jewel, this.courses, this._steps);

  final FmatMaterial matt, shine, glow, bolt, jewel;

  /// Leuchtfarben der beiden Wege an einer Gabelung, passend zu `courseColors` der Oberfläche
  final List<FmatMaterial> courses;

  /// Je Modell mit gröberen Fassungen: Halbmesser und Dreiecke von fein nach grob
  final Map<String, List<num>> _steps;

  /// Modelle auf der Karte, deren Netz sich nach ihrer Größe im Bild richtet
  final details = <Detail>[];

  static Future<Models> load() async {
    final [matt, shine, glow, bolt, jewel, east, west] = await Future.wait([for (var i = 0; i < 7; i++) loadFmatMaterial('assets/stoffe/tusche.fmat')]);
    shine.parameters.setFloat('metall', 1);
    glow.parameters.setVec4('glut', vm.Vector4(1.0, .62, .14, 1));
    bolt.parameters.setVec4('glut', vm.Vector4(1.6, 2.2, 3.2, 1));
    jewel.parameters.setVec4('glut', vm.Vector4(1, .5, .06, .4));
    east.parameters.setVec4('glut', vm.Vector4(1, .72, .05, 1));
    west.parameters.setVec4('glut', vm.Vector4(.85, .04, .38, 1));
    final steps = jsonDecode(await rootBundle.loadString('assets/modelle/stufen.json')) as Map<String, dynamic>;
    return Models._(matt, shine, glow, bolt, jewel, [east, west], {for (final MapEntry(:key, :value) in steps.entries) key: (value as List).cast<num>()});
  }

  Future<Node> get(String name, {double scale = 1, bool shadow = true}) async {
    final steps = _steps[name];
    final [node, ...coarse] = await Future.wait([
      for (final file in [name, if (steps != null && steps.length > 3) '$name-mittel', if (steps != null) '$name-fern']) loadScene('assets/modelle/$file.glb'),
    ]);
    for (final n in [node, ...coarse]) {
      _dress(n, shadow);
    }
    if (steps != null) {
      final body = _body(node)!;
      details.add(Detail(body, [body.mesh!, for (final c in coarse) _body(c)!.mesh!], [for (final n in steps.skip(1)) n.toInt()], steps.first * scale));
    }
    return Node(name: name)
      ..scale = vm.Vector3.all(scale)
      ..add(node);
  }

  /// Vergisst die Netze unter einem Knoten, der von der Karte verschwindet. Sonst wüchse die Liste mit jeder Truhe und Taube.
  void release(Node gone) => details.removeWhere((d) => d.under(gone));

  /// Der Knoten, an dem das Netz hängt
  static Node? _body(Node node) => node.mesh != null ? node : node.children.map(_body).nonNulls.firstOrNull;

  void _dress(Node node, bool shadow) {
    if (node.mesh case final mesh?) {
      // Die Dateien kennen zwei Stoffe: „matt“ zuerst, „glanz“ danach, falls etwas metallisch ist
      for (final (i, p) in mesh.primitives.indexed) {
        p.material = i == 0 ? matt : shine;
      }
      if (!shadow) node.shadowCastingMode = ShadowCastingMode.off;
    }
    for (final child in node.children) {
      _dress(child, shadow);
    }
  }
}

/// Tauscht das Netz eines Modells gegen ein gröberes, sobald seine Dreiecke im Bild zu klein würden, um sie zu sehen.
class Detail {
  Detail(this._node, this._meshes, this._triangles, this._radius);
  final Node _node;
  final List<Mesh> _meshes;
  final List<int> _triangles;
  final double _radius;
  int _level = 0;

  /// Bildpunkte, die ein Dreieck im Schnitt mindestens füllen darf, bevor ein feineres Netz lohnt
  static const _dots = 11.0;

  bool under(Node node) {
    for (Node? n = _node; n != null; n = n.parent) {
      if (n == node) return true;
    }
    return false;
  }

  /// `focal` ist die Größe einer Welteinheit in Bildpunkten bei Abstand 1.
  void update(vm.Vector3 eye, double focal) {
    final at = _node.globalTransform.getTranslation(), size = 2 * _radius * focal / math.max(.5, at.distanceTo(eye) - _radius), want = size * size * .5 / _dots;
    final next = pick(_triangles, want, _level);
    if (next != _level) _node.mesh = _meshes[_level = next];
  }

  /// Das gröbste Netz, das noch `want` Dreiecke hat. Etwas Spiel um die Grenze, damit nichts hin und her springt.
  static int pick(List<int> triangles, double want, int now) {
    var next = 0;
    for (var i = 1; i < triangles.length; i++) {
      if (triangles[i] >= want * (i <= now ? .85 : 1.1)) next = i;
    }
    return next;
  }
}

/// Spielt benannte Abläufe eines Modells und blendet zwischen ihnen über.
class Actor {
  Actor(this.node, {required String idle, this.blend = 5}) : _idle = idle {
    _current = idle;
    _clip(idle)?.weight = 1;
  }

  /// Legt einen Ablauf erst an, wenn er gebraucht wird: Auch ungenutzte rechnet die Bibliothek in jedem Bild durch.
  AnimationClip? _clip(String name) {
    if (_clips[name] case final clip?) return clip;
    final model = node.children.first, animation = model.parsedAnimations.where((a) => a.name == name).firstOrNull;
    if (animation == null) return null;
    return _clips[name] = model.createAnimationClip(animation)
      ..loop = true
      ..weight = 0
      ..play();
  }

  /// Außerhalb des Bildes ruht das Modell und kostet nichts.
  set seen(bool on) => node.children.first.visible = on;

  final Node node;

  /// Wie schnell ein Ablauf in den nächsten übergeht, in Anteilen je Sekunde
  final double blend;
  final String _idle;
  final _clips = <String, AnimationClip>{};
  late String _current;
  double _left = double.infinity;

  /// Läuft gerade ein einmaliger Ablauf, etwa ein Angriff?
  bool get acting => _acting;
  bool _acting = false;

  /// Wechselt in den Dauerablauf `name`.
  void loop(String name) {
    final clip = _clip(name);
    if (clip == null) return;
    _current = name;
    _acting = false;
    _left = double.infinity;
    clip.loop = true;
  }

  /// Spielt `name` einmal ab und kehrt dann in die Ruhe zurück, außer `hold` hält die letzte Haltung.
  void once(String name, {bool hold = false}) {
    final clip = _clip(name);
    if (clip == null) return;
    clip
      ..loop = false
      ..seek(0)
      ..play();
    _current = name;
    _acting = true;
    _left = hold ? double.infinity : 1.15;
  }

  void update(double dt) {
    _left -= dt;
    if (_left <= 0) loop(_idle);
    for (final MapEntry(:key, value: clip) in _clips.entries) {
      final want = key == _current ? 1.0 : 0.0;
      clip.weight = (clip.weight + (want - clip.weight).clamp(-dt * blend, dt * blend)).clamp(0.0, 1.0);
    }
  }
}
