import 'dart:async';
import 'dart:convert';
import 'dart:ui' show AppExitResponse;

import 'package:flutter/foundation.dart' show kDebugMode, kIsWeb;
import 'package:flutter/services.dart';
import 'package:flutter_scene/scene.dart' show RenderView, SceneView;
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'audio/sound.dart';
import 'game/director.dart';
import 'net/connection.dart';
import 'net/servers.dart';
import 'net/updates.dart';
import 'settings.dart';
import 'ui/cards.dart';
import 'ui/dialogs.dart';
import 'ui/game_screen.dart';
import 'ui/home.dart';
import 'ui/kit.dart';
import 'ui/lobby.dart';
import 'ui/watch.dart';
import 'world/dice_tray.dart';
import 'world/effects.dart';
import 'world/plan.dart';
import 'world/stage.dart';

/// Alles, was die Bildschirme gemeinsam brauchen
class App extends InheritedWidget {
  const App({super.key, required this.state, required super.child});
  final AppState state;
  static AppState of(BuildContext context) => context.getInheritedWidgetOfExactType<App>()!.state;

  @override
  bool updateShouldNotify(App old) => false;
}

class AppState extends ChangeNotifier {
  AppState(this.settings, this.servers, this.updates) {
    sound
      ..music = settings.music
      ..effects = settings.effects;
    settings.addListener(() {
      sound
        ..music = settings.music
        ..effects = settings.effects;
    });
  }

  static Future<AppState> open() async {
    final prefs = await SharedPreferences.getInstance();
    await CardArt.load();
    return AppState(Settings(prefs), Servers(prefs), Updates(prefs));
  }

  /// Unter /viewgame zeigt die Webfassung nur die Übersicht einer Partie für alle im Raum.
  final viewing = kIsWeb && Uri.base.pathSegments.where((s) => s.isNotEmpty).lastOrNull == 'viewgame';

  final Settings settings;
  final Servers servers;
  final Updates updates;
  final sound = Sound();
  Stage? stage;
  late Effects effects;
  late DiceController dice;
  double progress = 0;
  bool systemCalm = false, stageFailed = false;
  bool get calm => settings.calm ?? systemCalm;

  /// Zählt Bilder; daran hängt, was über der Karte schwebt
  final frame = ValueNotifier(0);

  Connection? connection;
  Director? director;
  bool _titleShown = false;
  Timer? _tour;

  /// Lädt die 3D-Welt mit der Karte für den Startbildschirm.
  Future<void> loadStage() async {
    progress = 0;
    stage = null;
    stageFailed = false;
    notifyListeners();
    try {
      final pictures = warmUp();
      final next = await Stage.load(settings.quality, onProgress: _report(0, .6));
      dice = await DiceController.load();
      effects = Effects(next);
      final json = jsonDecode(await rootBundle.loadString('assets/titelkarte.json')) as Map<String, dynamic>;
      await next.setPlan(Plan(json), onProgress: _report(.6, .4));
      // Shader hinter dem Ladebild übersetzen, sonst stockt das Spiel, wenn etwas zum ersten Mal ins Bild kommt
      const slice = Duration(milliseconds: 50);
      next.rig.update(0);
      await next.scene.warmUp([RenderView(camera: next.rig.camera)], includeOffscreen: true, sliceBudget: slice);
      await dice.scene.warmUp([RenderView(camera: dice.camera(1))], sliceBudget: slice);
      await pictures;
      stage = next;
      _titleShown = true;
      _startTour();
    } on Object catch (e, trace) {
      debugPrint('3D nicht möglich: $e\n$trace');
      stageFailed = true;
    }
    progress = 1;
    notifyListeners();
  }

  void Function(double) _report(double from, double share) => (p) {
    progress = from + share * p;
    notifyListeners();
  };

  Future<void> _showTitleMap() async {
    if (_titleShown || stage == null) return;
    _titleShown = true;
    await stage!.setPlan(Plan(jsonDecode(await rootBundle.loadString('assets/titelkarte.json')) as Map<String, dynamic>));
    if (connection == null) _startTour();
  }

  /// Auf dem Startbildschirm wandert der Blick langsam über die Karte.
  void _startTour() {
    final s = stage!, plan = s.plan!, stops = ['basra', 'bur', 'souan', 'ayr', 'nhill'];
    var i = 0;
    s
      ..dayTo = .3
      ..activeSeat = null;
    s.rig.flyTo(Offset.zero, distance: 52, yaw: 0, seconds: 0);
    void next() {
      if (connection != null || calm) return;
      final stop = stops[i++ % stops.length];
      s.rig.flyTo(plan.toWorld(plan.nodes[stop]!.at) * .8, distance: i.isEven ? 24 : 32, yaw: i.isEven ? .22 : -.18, seconds: 17);
      s.dayTo = (s.dayTo + .10) % 1;
    }

    _tour?.cancel();
    _tour = Timer.periodic(const Duration(seconds: 18), (_) => next());
    next();
  }

  /// Setzt sich an einen Platz.
  void enter(SavedSeat seat) {
    if (stage != null) _open(Connection(seat));
  }

  /// Schaut einer Partie auf dem Server zu, von dem diese Seite kommt.
  void watch(String code) {
    if (stage == null) return;
    settings.watchCode = code;
    _close();
    _open(Connection.watch(Servers.origin, code));
  }

  void _open(Connection c) {
    _tour?.cancel();
    connection = c;
    final d = director = Director(stage: stage!, effects: effects, sound: sound, dice: dice, calm: () => calm, tells: () => settings.narrator)..act = c.act;
    c
      ..onBoard = (json) {
        _titleShown = false;
        // Nur zu Beginn wächst die Karte vor aller Augen; die Ansicht mit dem Ereignis folgt unmittelbar
        d.board(json, fresh: d.shown?.status == 'lobby');
      }
      ..onSnapshot = d.add
      ..onRejected = ((_) => d.refused())
      ..addListener(_watch);
    unawaited(sound.play('title', Mood.calm));
    notifyListeners();
  }

  void _watch() {
    // Freigegebene, verlassene und gelöschte Plätze gelten nicht mehr
    if (connection case Connection(link: Link.ended, :final seat?)) unawaited(servers.forget(seat.token));
    notifyListeners();
  }

  /// Zurück zum Startbildschirm. Der Platz bleibt gemerkt.
  void leave() {
    _close();
    unawaited(sound.play('title', Mood.calm));
    unawaited(_showTitleMap());
    notifyListeners();
  }

  void _close() {
    connection
      ?..removeListener(_watch)
      ..dispose();
    director?.dispose();
    connection = null;
    director = null;
  }
}

class SindbadApp extends StatelessWidget {
  const SindbadApp(this.state, {super.key});
  final AppState state;

  @override
  Widget build(BuildContext context) => App(
    state: state,
    child: MaterialApp(title: 'Sindbad', debugShowCheckedModeBanner: false, theme: appTheme(), home: const Shell()),
  );
}

/// Die 3D-Karte liegt immer unten, darüber der jeweilige Bildschirm.
class Shell extends StatefulWidget {
  const Shell({super.key});

  @override
  State<Shell> createState() => _ShellState();
}

class _ShellState extends State<Shell> with WidgetsBindingObserver {
  late final AppState app = App.of(context);

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    WidgetsBinding.instance.addPostFrameCallback((_) {
      final loaded = app.loadStage();
      if (!kDebugMode) _offerUpdate(loaded);
      app.servers
        ..pingAll()
        ..addOrigin();
    });
    HardwareKeyboard.instance.addHandler(_wake);
  }

  /// Fragt beim Start nach einer neuen Fassung. Wer schon spielt, wird nicht unterbrochen und findet sie in den Einstellungen.
  Future<void> _offerUpdate(Future<void> loaded) async {
    final wanted = await app.updates.check();
    await loaded;
    if (wanted && mounted && app.connection == null) await showUpdate(context);
  }

  bool _wake([Object? _]) {
    app.sound.start();
    return false;
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState s) {
    app.sound.pause(s == AppLifecycleState.hidden || s == AppLifecycleState.paused);
    if (s == AppLifecycleState.resumed) app.connection?.retryNow();
  }

  @override
  Future<AppExitResponse> didRequestAppExit() async => AppExitResponse.exit;

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    HardwareKeyboard.instance.removeHandler(_wake);
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    app.systemCalm = MediaQuery.disableAnimationsOf(context);
    return Listener(
      onPointerDown: _wake,
      child: Scaffold(
        body: ListenableBuilder(
          listenable: app,
          builder: (context, _) {
            final stage = app.stage, c = app.connection, director = app.director;
            final size = MediaQuery.sizeOf(context), density = stage == null ? null : Stage.density(stage.quality, size, MediaQuery.devicePixelRatioOf(context));
            if (density != null) stage!.view = size * density;
            return Stack(
              fit: StackFit.expand,
              children: [
                if (stage != null)
                  // Die Welt ändert sich in jedem Bild. Eigene Ebenen ersparen es, dabei alle Tafeln neu aufzuzeichnen
                  RepaintBoundary(
                    child: ExcludeSemantics(
                      child: SceneView(
                        stage.scene,
                        pixelRatio: density,
                        cameraBuilder: (_) => stage.rig.camera,
                        onTick: (_, dt) {
                          stage.tick(dt);
                          app.effects.tick(dt);
                          app.sound.seaNear = ((40 - stage.rig.distance) / 32).clamp(0, 1);
                          app.frame.value++;
                        },
                      ),
                    ),
                  ),
                // Blendet über der fertigen Karte aus
                Morph(ms: 700, child: stage == null ? LoadingScreen(app, key: const ValueKey('laden')) : null),
                RepaintBoundary(
                  child: Morph(
                    ms: 420,
                    child: app.viewing
                        ? (stage != null || app.stageFailed ? WatchView(app, key: const ValueKey('zuschauen')) : null)
                        : c == null
                        ? (stage != null || app.stageFailed ? const HomeScreen(key: ValueKey('start')) : null)
                        : PopScope(
                            key: ObjectKey(c),
                            canPop: false,
                            onPopInvokedWithResult: (done, _) {
                              if (!done) app.leave();
                            },
                            child: ListenableBuilder(
                              listenable: Listenable.merge([c, director]),
                              builder: (context, _) => Morph(
                                ms: 420,
                                child: switch (c.snapshot?.status) {
                                  _ when c.link == Link.ended || c.neverOpened => Farewell(c, app.leave, key: const ValueKey('ende')),
                                  null => Waiting('Verbinde mit ${c.seat!.title} …', key: const ValueKey('warten'), onCancel: app.leave),
                                  'lobby' => LobbyScreen(c, app, key: const ValueKey('hafen')),
                                  _ => GameScreen(c, director!, app, key: const ValueKey('partie')),
                                },
                              ),
                            ),
                          ),
                  ),
                ),
              ],
            );
          },
        ),
      ),
    );
  }
}

class LoadingScreen extends StatelessWidget {
  const LoadingScreen(this.app, {super.key});
  final AppState app;

  @override
  Widget build(BuildContext context) => DecoratedBox(
    decoration: BoxDecoration(image: DecorationImage(image: art('szenen/titel'), fit: BoxFit.cover)),
    child: app.stageFailed
        ? const SizedBox.expand()
        : Align(
            alignment: const Alignment(0, .82),
            child: Semantics(
              label: 'Die Karte wird ausgerollt',
              value: '${(app.progress * 100).round()} %',
              child: ExcludeSemantics(
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Text('Die Karte wird ausgerollt …', style: title.copyWith(color: cream, shadows: onDark, fontSize: 22)),
                    const SizedBox(height: 10),
                    SizedBox(
                      width: 256,
                      height: 32,
                      child: Stack(
                        children: [
                          Image(image: art('ui/balken-rahmen'), fit: BoxFit.fill, width: 256, height: 32),
                          Positioned(left: 12, top: 9, child: Container(width: 232 * app.progress.clamp(.02, 1), height: 13, decoration: BoxDecoration(color: gold, borderRadius: BorderRadius.circular(4)))),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
  );
}
