import 'dart:async';

import 'package:flutter/scheduler.dart';
import 'package:flutter/widgets.dart';
import 'package:flutter_scene/scene.dart' show SceneView, SceneViewController;

import '../app.dart';
import '../world/stage.dart';

/// Zeichnet die 3D-Welt und gibt ihr den Takt.
///
/// Fährt ein Schiff, fliegt die Kamera oder blitzt etwas, kommen bis zu 60 Bilder je Sekunde. Liegt die Karte nur da,
/// während jemand überlegt, genügt die Hälfte. Das ist der größte Teil einer Partie und spart entsprechend Strom.
class WorldView extends StatefulWidget {
  const WorldView(this.app, this.stage, {super.key, required this.density});
  final AppState app;
  final Stage stage;
  final double density;

  @override
  State<WorldView> createState() => _WorldViewState();
}

class _WorldViewState extends State<WorldView> {
  static const _slow = Duration(milliseconds: 33);

  final _view = SceneViewController(), _watch = Stopwatch()..start();
  Timer? _beat;
  double _still = 0;

  void _tick(double dt) {
    final stage = widget.stage, app = widget.app;
    _watch.reset();
    stage.tick(dt);
    app.effects.tick(dt);
    app.sound.seaNear = ((40 - stage.rig.distance) / 32).clamp(0, 1);
    app.frame.value++;
    // Zwischen zwei Bewegungen liegt oft nur ein Moment, dafür lohnt kein Wechsel
    _still = stage.lively || app.effects.running ? 0 : _still + dt;
    final resting = _still > .6;
    if (resting == (_beat != null)) return;
    stage.resting = resting;
    setState(() {
      _beat?.cancel();
      _beat = resting ? Timer.periodic(_slow, (_) => _step()) : null;
    });
  }

  /// Ein Bild in Ruhe. Anders als ein Ticker weckt der Zeitgeber das Gerät nicht bei jedem Bildwechsel des Bildschirms.
  void _step() {
    if (!SchedulerBinding.instance.framesEnabled || !TickerMode.getValuesNotifier(context).value.enabled) return;
    _tick(_watch.elapsedMicroseconds / 1e6);
    _view.requestFrame();
  }

  @override
  void dispose() {
    _beat?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => SceneView(
    widget.stage.scene,
    controller: _view,
    pixelRatio: widget.density,
    maxFrameRate: 60,
    autoTick: _beat == null,
    cameraBuilder: (_) => widget.stage.rig.camera,
    onTick: (_, dt) => _tick(dt),
  );
}
