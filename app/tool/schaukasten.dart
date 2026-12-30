// Zeigt die 3D-Welt ohne Server, zum Ansehen und Messen: flutter run -t tool/schaukasten.dart
// Der Plan kommt aus ?plan=<adresse>, die Tageszeit aus ?tag=0..1, die Güte aus ?guete=low|medium|high.
import 'dart:convert';

import 'package:flutter/services.dart';
import 'package:flutter/widgets.dart';
import 'package:flutter_scene/scene.dart';
import 'package:http/http.dart' as http;
import 'package:sindbad/world/plan.dart';
import 'package:sindbad/world/stage.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  final q = Uri.base.queryParameters, clock = Stopwatch()..start();
  final stage = await Stage.load(Quality.values.byName(q['guete'] ?? 'high'));
  debugPrint('Bühne ${clock.elapsedMilliseconds} ms');
  final plan = Plan(jsonDecode((await http.get(Uri.parse(q['plan'] ?? 'http://localhost:8098/plan.json'))).body) as Map<String, dynamic>);
  await stage.setPlan(plan, grow: q['wachsen'] == '1');
  debugPrint('Plan ${clock.elapsedMilliseconds} ms');
  await stage.setFigures(plan.figures);
  for (final (i, c) in ['rot', 'blau', 'gelb', 'gruen', 'weiss'].indexed) {
    await stage.addShip(i, c, 'basra');
  }
  stage
    ..activeSeat = 0
    ..day = double.parse(q['tag'] ?? '.15')
    ..dayTo = double.parse(q['tag'] ?? '.15');
  // Ansichten „feld,abstand,drehung,tageszeit“, mit Semikolon getrennt; die Leertaste schaltet weiter
  final views = (q['bei'] ?? ',62').split(';');
  var view = 0;
  void show() {
    final at = views[view++ % views.length].split(',');
    stage.rig.flyTo(plan.nodes.containsKey(at[0]) ? plan.toWorld(plan.nodes[at[0]]!.at) : Offset.zero, distance: double.parse(at[1]), yaw: at.length > 2 ? double.parse(at[2]) : 0, seconds: 0);
    if (at.length > 3) stage.day = stage.dayTo = double.parse(at[3]);
  }

  show();
  HardwareKeyboard.instance.addHandler((e) {
    if (e is KeyDownEvent && e.logicalKey == LogicalKeyboardKey.space) show();
    return false;
  });
  if (q['fahrt'] case final String path?) {
    void go() => stage.sail(0, path.split(','), () => debugPrint('angekommen'));
    go();
  }
  if (q['marken'] case final String ids?) stage.markFields(ids.split(','));
  debugPrint('fertig ${clock.elapsedMilliseconds} ms');
  // Zeichen für Bildschirmfotos: ab jetzt steht alles
  var frames = 0, since = clock.elapsedMilliseconds;
  runApp(
    Directionality(
      textDirection: TextDirection.ltr,
      child: SceneView(
        stage.scene,
        cameraBuilder: (_) => stage.rig.camera,
        onTick: (elapsed, dt) {
          stage.tick(dt);
          if (++frames == 120) {
            final now = clock.elapsedMilliseconds;
            debugPrint('${(120000 / (now - since)).toStringAsFixed(1)} Bilder je Sekunde, ${stage.scene.renderStats.latest?.toString() ?? ''}');
            (frames, since) = (0, now);
          }
        },
      ),
    ),
  );
}
