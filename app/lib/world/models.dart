import 'package:flutter_scene/scene.dart';
import 'package:vector_math/vector_math.dart' as vm;

/// Lädt Modelle und gibt ihnen den Tuschelook. Jede Datei wird nur einmal gelesen.
class Models {
  Models._(this.matt, this.shine, this.glow, this.bolt, this.jewel, this.courses);

  final FmatMaterial matt, shine, glow, bolt, jewel;

  /// Leuchtfarben der beiden Wege an einer Gabelung, passend zu `courseColors` der Oberfläche
  final List<FmatMaterial> courses;

  static Future<Models> load() async {
    final [matt, shine, glow, bolt, jewel, east, west] = await Future.wait([for (var i = 0; i < 7; i++) loadFmatMaterial('assets/stoffe/tusche.fmat')]);
    shine.parameters.setFloat('metall', 1);
    glow.parameters.setVec4('glut', vm.Vector4(1.0, .62, .14, 1));
    bolt.parameters.setVec4('glut', vm.Vector4(1.6, 2.2, 3.2, 1));
    jewel.parameters.setVec4('glut', vm.Vector4(1, .5, .06, .4));
    east.parameters.setVec4('glut', vm.Vector4(1, .72, .05, 1));
    west.parameters.setVec4('glut', vm.Vector4(.85, .04, .38, 1));
    return Models._(matt, shine, glow, bolt, jewel, [east, west]);
  }

  Future<Node> get(String name, {double scale = 1, bool shadow = true}) async {
    final node = await loadScene('assets/modelle/$name.glb');
    _dress(node, shadow);
    return Node(name: name)
      ..scale = vm.Vector3.all(scale)
      ..add(node);
  }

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

/// Spielt benannte Abläufe eines Modells und blendet zwischen ihnen über.
class Actor {
  Actor(this.node, {required String idle, this.blend = 5}) : _idle = idle {
    for (final a in node.children.first.parsedAnimations) {
      final clip = node.children.first.createAnimationClip(a)
        ..loop = true
        ..weight = a.name == idle ? 1 : 0;
      clip.play();
      _clips[a.name] = clip;
    }
    _current = idle;
  }

  final Node node;

  /// Wie schnell ein Ablauf in den nächsten übergeht, in Anteilen je Sekunde
  final double blend;
  final String _idle;
  final _clips = <String, AnimationClip>{};
  late String _current;
  double _left = double.infinity;

  /// Wechselt in den Dauerablauf `name`.
  void loop(String name) {
    if (!_clips.containsKey(name)) return;
    _current = name;
    _left = double.infinity;
    _clips[name]!.loop = true;
  }

  /// Spielt `name` einmal ab und kehrt dann in die Ruhe zurück, außer `hold` hält die letzte Haltung.
  void once(String name, {bool hold = false}) {
    final clip = _clips[name];
    if (clip == null) return;
    clip
      ..loop = false
      ..seek(0)
      ..play();
    _current = name;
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
