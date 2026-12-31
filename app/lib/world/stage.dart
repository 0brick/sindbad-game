import 'dart:convert';
import 'dart:math' as math;
import 'dart:typed_data' show Uint8List;
import 'dart:ui' show Offset, Size;

import 'package:flutter/services.dart' show rootBundle;
import 'package:flutter_scene/noise.dart';
import 'package:flutter_scene/scene.dart';
import 'package:vector_math/vector_math.dart' as vm;

import 'fields.dart';
import 'ink.dart';
import 'models.dart';
import 'outline_pass.dart';
import 'plan.dart';
import 'rig.dart';
import 'seaway.dart';

enum Quality { low, medium, high }

const _figureModel = {
  'spider': ('spinne', .74), 'giant': ('riese', .50), 'genie': ('geist', .62), 'serpent': ('seeschlange', .66),
  'pirates-1': ('pirat', .44), 'pirates-2': ('pirat', .44), 'pirates-3': ('pirat', .44), 'pirates-4': ('pirat', .44),
};

/// Ein Schiff auf der Karte
class Ship {
  Ship(this.seat, this.actor, this.at, this.heading);
  final int seat;
  final Actor actor;
  Offset at;
  double heading;

  /// 0 auf dem Meer, 1 untergegangen
  double sunk = 0;
  double sinkTo = 0;

  /// 1 sichtbar, 0 im Nebel verschwunden
  double shown = 1, showTo = 1;
  List<Offset>? _path;
  Glide _glide = Glide(0);
  double _clock = 0, _pace = 1, _spin = 0;
  bool _coasting = false;
  void Function()? _arrived;
  Node get node => actor.node;
  bool get sailing => _path != null;
  bool get moving => sailing || _spin != 0 || (shown - showTo).abs() > .001 || (sunk - sinkTo).abs() > .001;

  /// Fahrt von 0 bis 1
  double way = 0;
}

class _Drifter {
  _Drifter(this.node, this.kind, this.base, this.phase) : size = node.scale.x;
  final Node node;
  final String kind;
  final vm.Vector3 base;
  final double phase, size;
}

/// Die 3D-Welt: Tisch, Seekarte und alles, was darauf lebt. Kennt keine Regeln und keine Bedienung.
class Stage {
  Stage._(this.quality, this.models, this._sea, this._land, this._outlines, this.outline);

  final Quality quality;
  final Models models;
  final FmatMaterial _sea, _land;
  final Map<String, dynamic> _outlines;
  final OutlinePass? outline;
  final scene = Scene(), rig = Rig();
  final ships = <int, Ship>{};
  final figures = <String, Actor>{};
  final _figureNodes = <String, List<Node>>{};
  final _sun = DirectionalLight(castsShadow: true, intensity: 3);
  final _lantern = PointLight(color: vm.Vector3(1, .62, .28), intensity: 0, range: 70);
  final _map = Node(name: 'karte');
  final _sprites = <(Node, Offset, double)>[];
  final _drifters = <_Drifter>[];
  /// Antippbare Stellen und das Feld, das dort gewählt wird
  final _marks = <(Offset, String)>[];
  final _marked = <Node>[], _gems = <Node>[];

  /// Ringe mit ihrer Größe
  final _rings = <(Node, double)>[];
  final _treasures = <String, Node>{};
  final _actors = <Actor>[];
  final _lamps = <(Node, PointLight)>[];
  late final Geometry _ringGeometry, _gemGeometry, _poleGeometry;
  late final Node _gem;

  Plan? plan;
  Fields? fields;
  double time = 0;

  /// Größe der Ansicht in echten Bildpunkten
  double _dark = -1;
  Size view = const Size(1280, 800);

  /// Bildpunkte je Einheit der Oberfläche für die Welt. Auf dichten Bildschirmen reichen weniger, als das Gerät hat;
  /// Schrift und Tafeln zeichnet Flutter weiter in voller Schärfe.
  static double density(Quality quality, Size size, double ratio) {
    final most = switch (quality) { Quality.low => .9e6, Quality.medium => 1.6e6, Quality.high => 3.4e6 };
    return math.min(ratio, math.sqrt(most / math.max(1, size.width * size.height)));
  }

  /// Tageszeit: 0 Morgen, 0.5 Abend, 0.75 Mitternacht. Läuft weich auf `dayTo` zu.
  double day = .12, dayTo = .12;
  double _grown = 1;
  int? activeSeat;

  static Future<Stage> load(Quality quality, {void Function(double)? onProgress}) async {
    await Scene.initializeStaticResources();
    onProgress?.call(.2);
    final models = await Models.load();
    final [sea, land, table] = await Future.wait([for (final f in ['karte', 'gelaende', 'tisch']) loadFmatMaterial('assets/stoffe/$f.fmat')]);
    final outlines = jsonDecode(await rootBundle.loadString('assets/modelle/umrisse.json')) as Map<String, dynamic>;
    onProgress?.call(.4);
    final stage = Stage._(quality, models, sea, land, outlines, await OutlinePass.load());
    await stage._furnish(table);
    onProgress?.call(.7);
    return stage;
  }

  /// Rauschen für Meer, Land und Tisch: drei Zufallsfelder und in Alpha drei Oktaven über 20 Einheiten.
  /// Einmal gerechnet statt für jeden Bildpunkt in jedem Bild.
  static Texture2D _noise() {
    const n = 512;
    final random = math.Random(21), clouds = FastNoiseLite(seed: 21)
      ..noiseType = NoiseType.openSimplex2
      ..fractalType = FractalType.fbm
      ..frequency = 1
      ..octaves = 3;
    final px = Uint8List(n * n * 4);
    for (var j = 0, i = 0; j < n; j++) {
      for (var k = 0; k < n; k++, i += 4) {
        px[i] = random.nextInt(256);
        px[i + 1] = random.nextInt(256);
        px[i + 2] = random.nextInt(256);
        px[i + 3] = ((clouds.getNoise2(((k + .5) / n - .5) * 20, ((j + .5) / n - .5) * 20) + 1) * 127.5).round().clamp(0, 255);
      }
    }
    return Texture2D.fromPixels(px, n, n, content: TextureContent.data, sampling: const TextureSampling(mipmaps: false));
  }

  Future<void> _furnish(FmatMaterial table) async {
    final noise = _noise();
    for (final m in [_sea, _land, table]) {
      m.parameters.setTextureSource('rauschen', noise);
    }
    final high = quality == Quality.high;
    _sun
      ..shadowMapResolution = high ? 2048 : 1024
      ..shadowCascadeCount = high ? 3 : 2
      ..shadowMaxDistance = 110
      ..shadowSoftness = .05;
    scene.directionalLight = _sun;
    scene.environment = EnvironmentMap.fromSky(GradientSkySource(zenithColor: vm.Vector3(.62, .72, .84), horizonColor: vm.Vector3(.92, .80, .62), groundColor: vm.Vector3(.30, .20, .13)));
    scene.toneMapping = ToneMappingMode.pbrNeutral;
    // Kommt das Gerät nicht mit, sinkt die Auflösung der Welt in kleinen Schritten und steigt wieder, sobald Luft ist
    scene.renderQuality
      ..adaptive = true
      ..adaptiveTiers = false
      ..targetFrameRate = 50
      ..minRenderScale = quality == Quality.low ? .55 : .7;
    scene.antiAliasingMode = quality == Quality.low ? AntiAliasingMode.fxaa : AntiAliasingMode.auto;
    scene.fog
      ..enabled = true
      ..mode = FogMode.exponentialSquared
      ..color = vm.Vector3(.028, .016, .012)
      ..density = .0065;
    scene.postProcess
      ..bloom.enabled = quality != Quality.low
      ..bloom.intensity = .12
      ..bloom.threshold = 1.05
      ..vignette.enabled = true
      ..vignette.intensity = .42
      ..vignette.radius = .82
      ..colorGrading.enabled = true
      ..colorGrading.saturation = 1.06
      ..colorGrading.contrast = 1.04;
    scene.ambientOcclusion
      ..enabled = high
      ..radius = .5
      ..intensity = .9;
    if (outline case final o? when quality != Quality.low) scene.addRenderPass(o);

    // Große Flächen zuletzt: Was darauf steht oder liegt, verdeckt sie, und Verdecktes wird gar nicht erst berechnet
    scene.add(
      Node(name: 'tisch', mesh: Mesh(PlaneGeometry(width: 260, depth: 200), table))
        ..position = vm.Vector3(0, -.34, 0)
        ..renderOrder = 3,
    );
    scene.add(_map);
    scene.add(
      Node(name: 'laternenlicht')
        ..position = vm.Vector3(-33, 13, -15)
        ..addComponent(PointLightComponent(_lantern)),
    );
    // Gerät auf dem Tisch, rund um das Blatt
    for (final (name, x, z, scale, turn) in const [
      ('laterne', -34.0, -15.0, 9.0, .3), ('zirkel', 31.5, 4.0, 5.2, 2.4), ('kompass', 33.5, -13.0, 4.2, -.4), ('rolle', 6.0, -26.5, 6.5, .12),
      ('becher', -34.5, 6.0, 5.2, 0.0), ('muenzen', 32.5, 15.0, 3.6, .8), ('truhe', -35.0, 19.0, 7.0, .9), ('muenze', 28.0, 23.5, 1.9, .5), ('muenze', -26.0, 23.6, 1.9, 2.0),
    ]) {
      final prop = await models.get(name, scale: scale);
      prop
        ..position = vm.Vector3(x, name == 'muenzen' ? .8 : -.34, z)
        ..rotation = vm.Quaternion.axisAngle(vm.Vector3(0, 1, 0), turn);
      _still(prop);
      scene.add(prop);
    }
    _ringGeometry = _annulus(.94, 1.06);
    _gemGeometry = _gemMesh();
    _poleGeometry = _poleMesh();
    _gem = Node(name: 'am-zug', mesh: Mesh(_gemGeometry, models.jewel))
      ..shadowCastingMode = ShadowCastingMode.off
      ..visible = false;
    scene.add(_gem);
  }

  static void _still(Node node) {
    node.shadowStatic = true;
    node.children.forEach(_still);
  }

  /// Legt eine neue Karte auf den Tisch. Mit `grow` wächst sie von Basra aus aus dem Papier.
  Future<void> setPlan(Plan next, {bool grow = false, void Function(double)? onProgress}) async {
    plan = next;
    markFields(const []);
    models.release(_map);
    _map.removeAll();
    _sprites.clear();
    _drifters.clear();
    _treasures.clear();
    ships.clear();
    figures.clear();
    _figureNodes.clear();
    _diving.clear();
    _actors.clear();
    _lamps.clear();
    rig.limit = next.half;
    final f = fields = Fields(next, _outlines);
    onProgress?.call(.2);
    final sheet = next.half + const Offset(Fields.margin, Fields.margin), home = next.toWorld(next.nodes['basra']!.at);
    _sea.parameters
      ..setVec2('halb', vm.Vector2(next.half.dx, next.half.dy))
      ..setVec2('blatt', vm.Vector2(sheet.dx, sheet.dy))
      ..setVec2('ursprung', vm.Vector2(home.dx, home.dy))
      ..setTextureSource('feld', f.shoreTexture())
      ..setTextureSource('tinte', await inkTexture(next, width: switch (quality) { Quality.low => 2048, Quality.medium => 3072, Quality.high => 4096 }));
    _land.parameters.setVec2('ursprung', vm.Vector2(home.dx, home.dy));
    onProgress?.call(.5);
    _map
      ..add(Node(name: 'blatt', mesh: Mesh(_sheet(sheet), _sea))..renderOrder = 2)
      ..add(Node(name: 'festland', mesh: Mesh(f.terrain(), _land))..renderOrder = 1);

    final random = math.Random(next.seed.hashCode);
    await Future.wait([
      for (final s in next.sprites)
        if (s.model != 'rauch' && s.model != 'kompassrose')
          () async {
            final node = await models.get(s.model, scale: s.scale), p = next.toWorld(s.at), y = f.height(p.dx, p.dy);
            node
              ..position = vm.Vector3(p.dx, y > 0 ? y - .02 : 0, p.dy)
              ..rotation = vm.Quaternion.axisAngle(vm.Vector3(0, 1, 0), -s.turn * math.pi / 180);
            _map.add(node);
            // Nachts brennt in Städten und kleinen Häfen Licht
            if (s.model.startsWith(RegExp('stadt-|insel-gelb|hafen-klein'))) {
              final city = s.model.startsWith('stadt-'), lamp = PointLight(color: vm.Vector3(1, .58, .22), intensity: 0, range: city ? 9 : 5);
              final light = Node(name: 'licht')
                ..position = vm.Vector3(p.dx, city ? 2.6 : 1.9, p.dy + (city ? .6 : .9))
                ..addComponent(PointLightComponent(lamp));
              _lamps.add((light, lamp));
              _map.add(light);
            }
            if (s.model.startsWith('schiff-') || s.model == 'wal' || s.model == 'fische') {
              _drifters.add(_Drifter(node, s.model.split('-').first, node.position, random.nextDouble() * 20));
            } else {
              _sprites.add((node, p, s.scale));
            }
          }(),
      for (final MapEntry(:key, :value) in next.basins.entries)
        for (final side in const [-1, 1])
          () async {
            final sea = next.nodes[key]!.sea ?? const Offset(0, 1), a = math.atan2(sea.dy, sea.dx) + side * 1.86, c = next.toWorld(value);
            final buoy = await models.get('boje', scale: .62 * next.scale);
            // Die Stange unter der Laterne ist im Modell zu dünn und fehlt dort
            buoy.add(Node(mesh: Mesh(_poleGeometry, models.matt))..position = vm.Vector3(0, .5, 0));
            buoy.position = vm.Vector3(c.dx + math.cos(a) * 1.8 * next.scale, 0, c.dy + math.sin(a) * 1.8 * next.scale);
            _map.add(buoy);
            _drifters.add(_Drifter(buoy, 'boje', buoy.position, random.nextDouble() * 9));
          }(),
      for (var i = 0; i < 7; i++)
        () async {
          final gull = await models.get('moewe', scale: .17), actor = Actor(gull, idle: 'flug');
          _map.add(gull);
          _actors.add(actor);
          _drifters.add(_Drifter(gull, 'moewe', vm.Vector3((random.nextDouble() * 1.7 - .85) * next.half.dx, 2.6 + random.nextDouble() * 2.2, (random.nextDouble() * 1.7 - .85) * next.half.dy), i * 7.3));
        }(),
      for (var i = 0; i < 5; i++)
        () async {
          final cloud = await models.get('wolke', scale: .8 + random.nextDouble() * .5);
          _map.add(cloud);
          _drifters.add(_Drifter(cloud, 'wolke', vm.Vector3((i / 5 * 2 - 1) * (next.half.dx + 6), 6 + random.nextDouble() * 2, (i.isEven ? -1 : 1) * next.half.dy * (.82 + random.nextDouble() * .3)), i * 13.0));
        }(),
    ]);
    onProgress?.call(.9);
    _grown = grow ? 0 : 1;
    _applyGrowth();
  }

  // ------------------------------------------------------------ Figuren, Schiffe, Schätze

  /// Zeigt genau die Figuren, die noch nicht besiegt sind.
  Future<void> setFigures(Map<String, String> at) async {
    for (final id in [..._figureNodes.keys]) {
      if (!at.containsKey(id)) removeFigure(id);
    }
    await Future.wait([
      for (final MapEntry(key: id, value: field) in at.entries)
        if (!_figureNodes.containsKey(id))
          () async {
            _figureNodes[id] = [];
            final (model, scale) = _figureModel[id]!;
            final k = plan!.scale, pirates = id.startsWith('pirates'), c = plan!.toWorld(plan!.nodes[field]!.at);
            for (final (name, size, dx, dz) in [
              (model, scale, pirates ? 1.32 : 0.0, pirates ? .40 : (model == 'seeschlange' ? .1 : .05)),
              if (pirates) ('kumpan', .40, 1.75, .12),
              if (pirates) ('kumpan', .38, .98, .66),
            ]) {
              final node = await models.get(name, scale: size * k), x = c.dx + dx * k, z = c.dy + dz * k;
              node
                ..position = vm.Vector3(x, model == 'seeschlange' ? -.05 : _ground(x, z), z)
                ..rotation = vm.Quaternion.axisAngle(vm.Vector3(0, 1, 0), pirates ? -.35 : -.5);
              _map.add(node);
              final actor = Actor(node, idle: 'ruhe');
              _actors.add(actor);
              figures.putIfAbsent(id, () => actor);
              _figureNodes[id]!.add(node);
            }
          }(),
    ]);
  }

  final _diving = <Node>{};

  /// Lässt eine Figur im Wasser versinken, bis [removeFigure] sie wegräumt.
  void dive(String id) => _diving.addAll(_figureNodes[id] ?? const []);

  void removeFigure(String id) {
    figures.remove(id);
    for (final node in _figureNodes.remove(id) ?? const <Node>[]) {
      _actors.removeWhere((a) => a.node == node);
      _drop(node);
      _diving.remove(node);
    }
  }

  /// Boden unter einem Punkt, auch auf Inselmodellen
  double _ground(double x, double z) {
    final hit = scene.raycast(vm.Ray.originDirection(vm.Vector3(x, 12, z), vm.Vector3(0, -1, 0)), maxDistance: 20, where: (n) => !n.name.startsWith('wolke'));
    return hit == null ? 0 : math.max(0, hit.worldPoint.y);
  }

  /// Liegeplatz eines Schiffs auf einem Feld: vor der Insel oder im Hafenbecken, für jeden Platz ein eigener
  Offset berth(String field, int seat) {
    final node = plan!.nodes[field]!, k = plan!.scale, c = plan!.toWorld(node.at), slot = seat - 2;
    if (plan!.basins[field] case final basin?) return plan!.toWorld(basin) + Offset(slot * .62, slot.isEven ? .28 : -.38) * k;
    if (node.kind == 'cave') return c + Offset(slot * 1.15, 2.35 + (slot.isEven ? 0 : .35)) * k;
    return c + Offset(slot * .92, 1.42 + (slot.isEven ? 0 : .42)) * k;
  }

  Future<void> addShip(int seat, String color, String field) async {
    final node = await models.get('feluke-$color', scale: .46 * plan!.scale);
    _map.add(node);
    final ship = ships[seat] = Ship(seat, Actor(node, idle: 'anker', blend: 1.4), berth(field, seat), math.pi * .62);
    _actors.add(ship.actor);
    _place(ship);
  }

  void removeShip(int seat) {
    final ship = ships.remove(seat);
    if (ship == null) return;
    _actors.remove(ship.actor);
    _drop(ship.node);
  }

  /// Nimmt ein Modell samt seinen Netzen von der Karte.
  void _drop(Node node) {
    models.release(node);
    _map.remove(node);
  }

  /// Fährt den Seeweg ab. `arrived` kommt am Ziel.
  void sail(int seat, List<String> path, void Function() arrived, {double pace = 1}) {
    final ship = ships[seat];
    if (ship == null || path.length < 2) return arrived();
    final line = course(plan!, (p) => fields!.sample(fields!.shore, p.dx, p.dy), path, ship.at, berth(path.last, seat));
    var length = 0.0;
    for (var i = 1; i < line.length; i++) {
      length += (line[i] - line[i - 1]).distance;
    }
    ship
      .._path = line
      .._glide = Glide(length)
      .._clock = 0
      .._pace = pace
      .._coasting = false
      .._arrived = arrived;
    ship.actor.loop('fahrt');
  }

  /// Punkt auf dem Bildschirm über einer Stelle der Karte, `null` hinter der Kamera
  Offset? project(vm.Vector3 p, Size view) {
    final s = rig.camera.worldToScreen(p, Size2D(view.width, view.height));
    return s == null ? null : Offset(s.x, s.y);
  }

  void jumpTo(int seat, String field) {
    final ship = ships[seat];
    if (ship == null) return;
    ship
      ..at = berth(field, seat)
      .._path = null
      ..way = 0
      .._spin = 0;
    ship.actor.loop('anker');
  }

  Future<void> setTreasures(Iterable<String> at) async {
    for (final id in [..._treasures.keys]) {
      if (!at.contains(id)) _drop(_treasures.remove(id)!);
    }
    for (final id in at) {
      if (_treasures.containsKey(id)) continue;
      final p = plan!.toWorld(plan!.nodes[id]!.at) + Offset(-1.15, .45) * plan!.scale;
      final node = _treasures[id] = Node(name: 'schatz-$id');
      node.add(await models.get('truhe', scale: .62 * plan!.scale));
      node.position = vm.Vector3(p.dx, math.max(.02, _ground(p.dx, p.dy)), p.dy);
      _map.add(node);
    }
  }

  /// Hebt wählbare Felder hervor. Mit `courses` in derselben Reihenfolge auch die Wege dorthin und weiter bis zum Ende der Fahrt.
  void markFields(Iterable<String> ids, {List<Course> courses = const []}) {
    for (final node in _marked) {
      _map.remove(node);
    }
    _marked.clear();
    _marks.clear();
    _rings.clear();
    _gems.clear();
    final k = plan?.scale ?? 1;
    Node add(Geometry geometry, Material material, Offset at, double y) {
      final node = Node(mesh: Mesh(geometry, material))
        ..position = vm.Vector3(at.dx, y, at.dy)
        ..shadowCastingMode = ShadowCastingMode.off;
      _map.add(node);
      _marked.add(node);
      return node;
    }

    for (final (i, id) in ids.indexed) {
      final p = plan!.spot(id), course = courses.elementAtOrNull(i);
      _marks.add((p, id));
      _rings.add((add(_ringGeometry, course == null ? models.glow : models.courses[i % 2], p, .06), 1));
      if (course == null) {
        _gems.add(add(_gemGeometry, models.jewel, p, 2.7)..scale = vm.Vector3.all(.5));
        continue;
      }
      bool shared(bool Function(Course) test) => courses.any((c) => c != course && test(c));
      for (final leg in course.legs) {
        // Teilen sich beide Wege eine Strecke, laufen sie nebeneinander
        final lane = shared((c) => c.legs.contains(leg)) ? (i.isEven ? -.24 : .24) * k : 0.0;
        if (_ribbon(leg, lane: lane, dashed: i.isOdd) case final band?) add(band, models.courses[i % 2], Offset.zero, .05);
      }
      for (final end in course.ends) {
        final both = shared((c) => c.ends.contains(end)), at = plan!.spot(end);
        _gems.add(add(_gemGeometry, models.courses[i % 2], at + Offset(both ? (i.isEven ? -.5 : .5) * k : 0, 0), 2.7)..scale = vm.Vector3.all(.5));
        // Enden beide am selben Feld, liegt ein Ring im anderen
        if (end != id) _rings.add((add(_ringGeometry, models.courses[i % 2], at, .06), both && i.isOdd ? .84 : 1));
        // Wo beide enden können, sagt das Ziel nichts über den Weg
        if (!both && end != id && !courses.any((c) => c.first == end)) _marks.add((at, id));
      }
    }
  }

  /// Hervorgehobenes Feld unter einem Bildpunkt; ein Fahrtziel steht für den Weg dorthin
  String? markAt(Offset point, Size view) {
    final p = rig.ground(point, view);
    if (p == null) return null;
    String? best;
    var near = 3.2;
    for (final (at, id) in _marks) {
      final d = (at - p).distance;
      if (d < near) (near, best) = (d, id);
    }
    return best;
  }

  // ------------------------------------------------------------ Ablauf je Bild

  /// 0 bis 1 während die Karte aus dem Papier wächst
  double get grown => _grown;
  void grow([double seconds = 7]) => _growSpeed = 1 / seconds;
  double _growSpeed = 1 / 7;

  void _applyGrowth() {
    _sea.parameters.setFloat('wuchs', _grown);
    _land.parameters.setFloat('wuchs', _grown);
    final home = plan!.toWorld(plan!.nodes['basra']!.at);
    for (final (node, p, scale) in _sprites) {
      final far = (p - home).distance / 58, t = ((_grown * 1.2 - far - .06) / .12).clamp(0.0, 1.0);
      // Kurz über das Ziel hinaus, dann zurück: die Häuser springen auf wie in einem Aufklappbuch
      final s = t == 0 ? 0.0 : 1 + 2.4 * math.pow(t - 1, 3) + 1.4 * math.pow(t - 1, 2);
      node
        ..visible = s > .01
        ..scale = vm.Vector3.all(math.max(.01, s * scale));
    }
    final done = _grown >= 1;
    for (final d in _drifters) {
      d.node.visible = _grown > .8;
    }
    if (done) {
      for (final (node, _, _) in _sprites) {
        _still(node);
      }
    }
  }

  /// Bewegt sich gerade etwas, dem das Auge folgt? Wellen, Möwen und schaukelnde Boote zählen nicht.
  bool get lively => _grown < 1 || rig.moving || _diving.isNotEmpty || ships.values.any((s) => s.moving) || _actors.any((a) => a.acting);

  /// In Ruhe kommen weniger Bilder. Der Regler für die Auflösung darf das nicht für ein überfordertes Gerät halten,
  /// und die geschenkte Zeit soll das Bild auch nicht schärfer stellen, um es bei der nächsten Fahrt zurückzunehmen.
  set resting(bool on) => scene.renderQuality
    ..targetFrameRate = on ? 25 : 50
    ..maxRenderScale = on ? scene.adaptiveRenderScale : 1;

  void tick(double dt) {
    dt = math.min(dt, .1);
    time += dt;
    if (_grown < 1 && plan != null) {
      _grown = math.min(1, _grown + dt * _growSpeed);
      _applyGrowth();
    }
    final turn = (dayTo - day + .5) % 1 - .5;
    day = (day + turn.clamp(-dt * .05, dt * .05)) % 1;
    _light();
    for (final node in _diving) {
      node.position = node.position + vm.Vector3(0, -1.5 * dt, 0);
    }
    for (final a in _actors) {
      a.update(dt);
    }
    _drift();
    for (final ship in [...ships.values]) {
      _advance(ship, dt);
    }
    double beat(int i) => .5 + .5 * math.sin(time * 3.2 + i);
    for (final (i, (node, size)) in _rings.indexed) {
      node.scale = vm.Vector3.all(size * (1.85 + .16 * beat(i)) * plan!.scale);
    }
    for (final (i, node) in _gems.indexed) {
      node
        ..position = vm.Vector3(node.position.x, 2.7 + .25 * beat(i), node.position.z)
        ..rotation = vm.Quaternion.axisAngle(vm.Vector3(0, 1, 0), time * 2);
    }
    final active = ships[activeSeat];
    _gem.visible = active != null && active.sunk < .5;
    if (active != null) {
      _gem
        ..position = vm.Vector3(active.at.dx, 2.25 + .12 * math.sin(time * 2.6), active.at.dy)
        // Aus der Nähe kleiner, damit er beim Kampf nicht die Szene verdeckt
        ..scale = vm.Vector3.all(.34 * (rig.distance / 16).clamp(.45, 1.6))
        ..rotation = vm.Quaternion.axisAngle(vm.Vector3(0, 1, 0), time * 1.7);
    }
    rig.update(dt);
    _look();
  }

  /// Was nicht im Bild ist, ruht. Was klein im Bild ist, bekommt ein gröberes Netz.
  void _look() {
    final eye = rig.camera.position, ahead = (rig.camera.target - eye).normalized(), slope = math.tan(Rig.fov / 2), corner = slope * math.sqrt(1 + view.aspectRatio * view.aspectRatio);
    for (final a in _actors) {
      final to = a.node.position - eye, depth = to.dot(ahead), side = math.sqrt(math.max(0, to.length2 - depth * depth));
      // Der Rand lässt Platz für das Modell selbst und für seinen Schatten
      a.seen = depth > -4 && side < depth * corner + 4;
    }
    for (final d in models.details) {
      d.update(eye, view.height * scene.adaptiveRenderScale / (2 * slope));
    }
  }

  double get night => 1 - smooth(.0, .06, day) * (1 - smooth(.44, .52, day)) - smooth(.97, 1, day);

  void _light() {
    final sunny = day < .5, d = (sunny ? day : day - .5) * 2, up = math.sin(d * math.pi);
    final strength = smooth(0, .16, d) * (1 - smooth(.84, 1, d)), low = 1 - smooth(.15, .7, up);
    _sun
      ..direction = -vm.Vector3(-math.cos(d * math.pi) * .95, .42 + .75 * up, .52).normalized()
      ..color = sunny ? vm.Vector3(1, .93 - .28 * low, .80 - .46 * low) : vm.Vector3(.46, .62, 1)
      ..intensity = strength * (sunny ? 3.6 : .85)
      ..shadowStrength = strength;
    final dark = night.clamp(0.0, 1.0);
    scene
      ..environmentIntensity = .62 - .47 * dark
      ..exposure = 1.02;
    _lantern.intensity = (120 + 520 * dark) * (1 + .05 * math.sin(time * 11) + .04 * math.sin(time * 17.3));
    for (final (i, (node, lamp)) in _lamps.indexed) {
      // Auch ein Licht der Stärke 0 rechnet die Grafikkarte für jeden Bildpunkt mit, ein unsichtbares nicht
      node.visible = dark > 0;
      lamp.intensity = (lamp.range > 6 ? 26 : 9) * dark * (1 + .10 * math.sin(time * 9 + i * 1.7) * math.sin(time * 5.3 + i));
    }
    scene.postProcess.colorGrading.temperature = -.10 * dark;
    // Jeder gesetzte Wert weckt alle Szenen, auch die ruhende Würfelschale
    if (dark != _dark) _sea.parameters.setFloat('nacht', _dark = dark);
  }

  void _drift() {
    for (final d in _drifters) {
      final t = time + d.phase, b = d.base;
      switch (d.kind) {
        case 'moewe':
          final a = t * .42 * (d.phase.floor().isEven ? 1 : -1), r = 2.4 + math.sin(t * .13);
          d.node
            ..position = vm.Vector3(b.x + math.cos(a) * r, b.y + .4 * math.sin(t * .7), b.z + math.sin(a) * r)
            ..rotation = vm.Quaternion.axisAngle(vm.Vector3(0, 1, 0), -a + (d.phase.floor().isEven ? -math.pi / 2 : math.pi / 2) + math.pi / 2);
        case 'wolke':
          final span = plan!.half.dx * 2 + 16, x = (b.x + span / 2 + t * .22) % span - span / 2;
          d.node
            ..position = vm.Vector3(x, b.y + .2 * math.sin(t * .2), b.z)
            // Aus der Nähe betrachtet stünden Wolken im Weg
            ..visible = _grown > .8 && rig.distance > 30;
        case 'schiff':
          final a = t * .05, near = smooth(18, 30, rig.distance);
          d.node
            // Zierde für den Blick von oben; im Spiel nah am Wasser stünde sie den Feluken im Weg
            ..visible = near > .02 && _grown > .8
            ..scale = vm.Vector3.all(d.size * near)
            ..position = vm.Vector3(b.x + math.sin(a) * .5, .02 * math.sin(t * 1.3), b.z + math.cos(a * 1.3) * .28)
            ..rotation = vm.Quaternion.axisAngle(vm.Vector3(0, 0, 1), .035 * math.sin(t * .9)) * vm.Quaternion.axisAngle(vm.Vector3(1, 0, 0), .03 * math.sin(t * 1.1));
        case 'wal':
          final dive = smooth(.35, .8, math.sin(t * .24));
          d.node
            ..position = vm.Vector3(b.x + math.sin(t * .05) * 1.4, -.75 * dive + .04 * math.sin(t), b.z)
            ..rotation = vm.Quaternion.axisAngle(vm.Vector3(0, 0, 1), -.3 * dive);
        case 'fische':
          final hop = math.max(0.0, math.sin(t * 1.9)) * smooth(.55, .9, math.sin(t * .31));
          d.node
            ..position = vm.Vector3(b.x + (t * .35 % 3) - 1.5, -.12 + .55 * hop, b.z)
            ..rotation = vm.Quaternion.axisAngle(vm.Vector3(0, 0, 1), .5 * math.cos(t * 1.9) * (hop > 0 ? 1 : 0));
        default:
          d.node
            ..position = vm.Vector3(b.x, b.y + .035 * math.sin(t * 1.4), b.z)
            ..rotation = vm.Quaternion.axisAngle(vm.Vector3(1, 0, .4).normalized(), .09 * math.sin(t * 1.1));
      }
    }
  }

  void _advance(Ship ship, double dt) {
    if (ship._path case final path?) {
      final glide = ship._glide;
      Offset on(double way) {
        final at = (way / glide.length * (path.length - 1)).clamp(0.0, path.length - 1.0), i = math.min(at.floor(), path.length - 2);
        return Offset.lerp(path[i], path[i + 1], at - i)!;
      }

      final done = glide.at(ship._clock), ahead = on(done + .7) - on(done - .1);
      final off = ahead.distance < 1e-3 ? 0.0 : _turn(ship.heading, math.atan2(ahead.dx, ahead.dy));
      // Liegt der Bug noch falsch, dreht die Feluke erst bei und nimmt dann Fahrt auf
      ship._clock += dt * ship._pace * (.12 + .88 * smooth(-.1, .9, math.cos(off)));
      ship
        ..at = on(glide.at(ship._clock))
        ..way = glide.way(ship._clock)
        .._spin += (off * 20 - ship._spin * 9) * dt
        ..heading += ship._spin * dt;
      if (!ship._coasting && glide.seconds - ship._clock < glide.ramp) {
        ship._coasting = true;
        ship.actor.loop('anker');
      }
      if (ship._clock >= glide.seconds) {
        ship
          ..at = path.last
          ..way = 0
          .._path = null;
        final arrived = ship._arrived;
        ship._arrived = null;
        arrived?.call();
      }
    } else if (ship._spin != 0) {
      ship._spin *= math.exp(-dt * 5);
      ship.heading += ship._spin * dt;
      if (ship._spin.abs() < 1e-3) ship._spin = 0;
    }
    ship.shown += (ship.showTo - ship.shown).clamp(-dt * 2.2, dt * 2.2);
    ship.sunk += (ship.sinkTo - ship.sunk).clamp(-dt * .5, dt * .5);
    _place(ship);
  }

  static double _turn(double from, double to) => math.atan2(math.sin(to - from), math.cos(to - from));

  void _place(Ship ship) {
    final t = time + ship.seat * 2.1, s = ship.sunk, y = vm.Vector3(0, 1, 0);
    ship.node
      ..visible = ship.shown > .02
      ..scale = vm.Vector3.all(math.max(.01, ship.shown) * .46 * plan!.scale)
      ..position = vm.Vector3(ship.at.dx, .02 + .025 * math.sin(t * 1.6) - 1.9 * s * s, ship.at.dy)
      ..rotation = vm.Quaternion.axisAngle(y, ship.heading) * vm.Quaternion.axisAngle(vm.Vector3(1, 0, 0), .035 * math.sin(t * 1.25) - .05 * ship.way - .9 * s) * vm.Quaternion.axisAngle(vm.Vector3(0, 0, 1), .055 * math.sin(t * .95) + .13 * ship._spin.clamp(-1.4, 1.4) + .5 * s);
  }

  // ------------------------------------------------------------ Netze

  /// Das Blatt: leicht gewellt, zwei Ecken rollen sich auf
  static Geometry _sheet(Offset half) {
    final b = GeometryBuilder();
    const nx = 84, nz = 62;
    double lift(double x, double z) {
      final edge = math.min(half.dx - x.abs(), half.dy - z.abs());
      var y = -.03 - .29 * (1 - smooth(0, 1.1, edge));
      for (final (sx, sz, h) in [(1, 1, 2.6), (-1, -1, 1.7)]) {
        final d = (half.dx * sx - x).abs() + (half.dy * sz - z).abs();
        y += h * math.pow(1 - smooth(0, 5.0, d), 1.5);
      }
      return y;
    }

    for (var j = 0; j <= nz; j++) {
      for (var i = 0; i <= nx; i++) {
        final x = (i / nx * 2 - 1) * half.dx, z = (j / nz * 2 - 1) * half.dy;
        b.addVertex(vm.Vector3(x, lift(x, z), z));
      }
    }
    for (var j = 0; j < nz; j++) {
      for (var i = 0; i < nx; i++) {
        final a = j * (nx + 1) + i;
        b
          ..addTriangle(a, a + nx + 1, a + 1)
          ..addTriangle(a + 1, a + nx + 1, a + nx + 2);
      }
    }
    return b.build();
  }

  static Geometry _annulus(double inner, double outer) {
    final b = GeometryBuilder();
    const n = 48;
    for (var i = 0; i <= n; i++) {
      final a = i * 2 * math.pi / n;
      for (final (r, y) in [(inner, 0.0), ((inner + outer) / 2, .05), (outer, 0.0)]) {
        b.addVertex(vm.Vector3(math.cos(a) * r, y, math.sin(a) * r));
      }
    }
    for (var i = 0; i < n; i++) {
      for (var r = 0; r < 2; r++) {
        final a = i * 3 + r, c = a + 3;
        b.addQuad(a, a + 1, c + 1, c, outwardHint: vm.Vector3(0, 1, 0));
      }
    }
    return b.build();
  }

  /// Farbband über einem Seeweg, `lane` seitlich versetzt; `null`, wenn der Plan die Strecke nicht zeichnet
  Geometry? _ribbon((String, String) leg, {required double lane, required bool dashed}) {
    final route = plan!.routes.where((r) => (r.from, r.to) == leg).firstOrNull;
    if (route == null) return null;
    const n = 48;
    final k = plan!.scale, half = (lane == 0 ? .24 : .16) * k, b = GeometryBuilder(), up = vm.Vector3(0, 1, 0);
    final points = [for (var i = 0; i <= n; i++) plan!.toWorld(route.at(i / n))];
    var gone = 0.0;
    (int, int)? last;
    for (var i = 0; i <= n; i++) {
      final along = points[math.min(n, i + 1)] - points[math.max(0, i - 1)], side = Offset(-along.dy, along.dx) / math.max(1e-6, along.distance);
      if (i > 0) gone += (points[i] - points[i - 1]).distance;
      // Der erste Strich ist nie eine Lücke, sonst fehlte kurzen Strecken das Band
      if (dashed && gone % (1.15 * k) > .75 * k) {
        last = null;
        continue;
      }
      final l = points[i] + side * (lane - half), r = points[i] + side * (lane + half);
      final now = (b.addVertex(vm.Vector3(l.dx, 0, l.dy)), b.addVertex(vm.Vector3(r.dx, 0, r.dy)));
      if (last case final p?) b.addQuad(p.$1, p.$2, now.$2, now.$1, outwardHint: up);
      last = now;
    }
    return b.build();
  }

  static Geometry _poleMesh() {
    final b = GeometryBuilder()..color(vm.Vector4(.16, .07, .03, 1));
    vm.Vector3 at(int k, double y) => vm.Vector3(math.cos(k * math.pi / 3) * .045, y, math.sin(k * math.pi / 3) * .045);
    for (var i = 0; i < 6; i++) {
      final [p, q, r, s] = [for (final v in [at(i, -.32), at(i + 1, -.32), at(i + 1, .34), at(i, .34)]) b.addVertex(v)];
      b.addQuad(p, q, r, s, outwardHint: at(i, 0) + at(i + 1, 0));
    }
    return b.build();
  }

  static Geometry _gemMesh() {
    final b = GeometryBuilder(deduplicate: false);
    const n = 6;
    for (var i = 0; i < n; i++) {
      vm.Vector3 at(int k) => vm.Vector3(math.cos(k * 2 * math.pi / n) * .62, .35, math.sin(k * 2 * math.pi / n) * .62);
      for (final tip in [vm.Vector3(0, .85, 0), vm.Vector3(0, -1, 0)]) {
        final p = at(i), q = at(i + 1), out = (p + q)..y = tip.y.sign * .5;
        b
          ..color(i.isEven ? vm.Vector4(.95, .60, .12, 1) : vm.Vector4(.66, .28, .03, 1))
          ..addTriangle(b.addVertex(tip), b.addVertex(p), b.addVertex(q), outwardHint: out);
      }
    }
    return b.build();
  }
}
