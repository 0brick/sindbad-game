import 'dart:async';
import 'dart:math' as math;

import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:flutter_soloud/flutter_soloud.dart';

import 'puffer.dart' if (dart.library.js_interop) 'puffer_web.dart';
import 'webm.dart';

/// Themen und ihre Länge in Sekunden, wie in packages/music/src/manifest.ts
const themeSeconds = <String, int>{
  'title': 60, 'peril': 40, 'gamble': 40, 'victory': 40, 'basra': 60, 'nhill': 60, 'ayr': 60, 'souan': 60, 'bur': 60, 'thieves-cave': 40, //
  'pirates-cave': 40, 'known-sea': 60, 'unknown-sea': 60, 'spider': 40, 'giant': 40, 'genie': 40, 'serpent': 40, 'pirates': 40, 'duel': 40,
};
const _stems = ['base', 'melody', 'drums', 'danger'];

enum Mood {
  calm([1, .5, 0, 0]),
  normal([1, 1, 1, 0]),
  danger([.8, .35, 1, 1]);

  const Mood(this.gains);
  final List<double> gains;
}

class _Playing {
  _Playing(this.id, this.key, this.voices, this.gains, {required this.from, required this.delay}) : heard = from;
  final String id, key;
  final List<SoundHandle> voices;
  final List<double> gains;

  /// Stelle des Themas, an der die Datei beginnt
  final double from;

  /// Stille vor dem Einsatz. SoLoud zählt sie zur Position, bis die Schleife das erste Mal umläuft.
  double delay, reported = 0;

  /// Erklingt ab seinem Taktstrich und so lange, bis das nächste Thema einsetzt
  bool begun = false;
  _Playing? next;
  bool get over => next?.begun ?? false;

  double fade = 0, breath = 1;

  /// Durchlauf des Themas; nach zweien pausiert die Melodie einen lang
  double heard;
}

/// Musik und Geräusche. Die Musik folgt dem Referenz-Player in packages/music/src/player.ts:
/// vier Spuren je Thema, Wechsel auf den Taktstrich, Stimmungen sofort, Einwürfe drücken die Musik kurz weg.
///
/// Kein Aufruf wirft. Ohne Tonausgabe bleibt das Spiel still.
class Sound {
  static const _rate = 48000, _bar = 2.5, _pad = .25;

  final _so = SoLoud.instance;
  Future<bool>? _ready;
  bool _on = false, _hidden = false;
  double _music = .7, _effects = .8;

  /// Geladene Themen, zuletzt benutzte hinten
  final _themes = <String, Future<List<AudioSource>>>{};
  final _clips = <String, Future<AudioSource>>{};
  final _left = <String, (double, DateTime)>{};
  _Playing? _now;
  final _ending = <_Playing>[];
  String? _wanted;
  Mood _mood = Mood.normal;
  double _duck = 1, _duckTo = 1;
  DateTime _duckUntil = DateTime(0), _last = DateTime.now();
  Timer? _timer;
  SoundHandle? _sea;
  final _random = math.Random();

  double get music => _music;
  double get effects => _effects;
  set music(double v) => _music = v.clamp(0, 1);
  set effects(double v) => _effects = v.clamp(0, 1);

  /// Browser erlauben Ton erst nach einer Eingabe, deshalb beim ersten Tippen aufrufen.
  Future<bool> start() => _ready ??= () async {
    try {
      // Der Stromsparpfad von Android reicht: Auf ein paar Millisekunden kommt es hier nicht an
      await _so.init(sampleRate: _rate, bufferSize: buffer, lowLatency: false);
      _so.setMaxActiveVoiceCount(48);
      _on = true;
      unawaited(_startSea());
      _hidden ? await _so.stopAudioDevice(force: true) : _run();
    } on Object catch (e) {
      debugPrint('Ohne Ton: $e');
    }
    return _on;
  }();

  bool get _silent => !_on || _hidden;

  /// Hält die Lautstärken in Bewegung und holt nach, was inzwischen gewünscht wurde.
  void _run() {
    _last = DateTime.now();
    _timer ??= Timer.periodic(const Duration(milliseconds: 33), (_) => _tick());
    if (_wanted case final id?) {
      _wanted = null;
      unawaited(play(id, _mood));
    }
  }

  /// Merkt sich Geladenes. Was scheitert, etwa an einem Funkloch, wird beim nächsten Mal neu versucht.
  static Future<T> _keep<T>(Map<String, Future<T>> store, String key, Future<T> Function() load) {
    final job = store.remove(key) ?? load();
    store[key] = job;
    job.then((_) {}, onError: (_) {
      if (store[key] == job) store.remove(key);
    });
    return job;
  }

  Future<Uint8List> _bytes(String key) async => (await rootBundle.load(key)).buffer.asUint8List();

  /// Themen bleiben gepackt im Speicher und werden beim Spielen dekodiert. Entpackt wären es rund 90 MB je Thema.
  Future<AudioSource> _track(String name, {LoadMode mode = LoadMode.memory, double from = 0, int loop = 0}) async =>
      _so.loadMem('$name${from > 0 ? '@$from' : ''}.ogg', webmToOgg(await _bytes('packages/sindbad_music/assets/$name.webm'), from: from, loop: loop), mode: mode);

  Future<AudioSource> _clip(String name) => _keep(_clips, name, () async => name.startsWith(RegExp('sting|rise')) ? _track(name) : _so.loadMem('$name.ogg', await _bytes('assets/klaenge/$name.ogg')));

  Future<List<AudioSource>> _theme(String id, double from) {
    final job = _keep(_themes, '$id@$from', () async => [for (final s in _stems) await _track('$id.$s', mode: LoadMode.disk, from: from, loop: themeSeconds[id]!)]);
    for (final old in [..._themes.keys].take(math.max(0, _themes.length - 2))) {
      if (old == _now?.key || _ending.any((p) => p.key == old)) continue;
      unawaited(_themes.remove(old)!.then((l) => Future.wait(l.map(_so.disposeSource)), onError: (_) => <void>[]));
    }
    return job;
  }

  Future<void> play(String id, [Mood mood = Mood.normal]) async {
    _mood = mood;
    if (_wanted == id) return;
    _wanted = id;
    if (_silent) return;
    try {
      if (_now?.id == id) return;
      final left = _left[id], length = themeSeconds[id]!;
      final from = left != null && DateTime.now().difference(left.$2).inSeconds < 180 ? left.$1 : 0.0;
      final sources = await _theme(id, from);
      if (_silent || _wanted != id || _now?.id == id) return;
      final voices = [
        for (final s in sources)
          _so.play(s, volume: 0, paused: true, looping: true, loopingStartOffsetAt: (_pad * _rate).round(), loopingEndOffsetAt: ((_pad + length) * _rate).round()),
      ];
      // Erst jetzt messen: Laden dauert, und das alte Thema läuft dabei weiter. Der Vorlauf der Datei muss noch vor den Taktstrich passen
      var wait = _pad;
      if (_now case final old?) {
        wait = _bar - _position(old) % _bar;
        if (wait < _pad) wait += _bar;
      }
      final next = _Playing(id, '$id@$from', voices, [..._mood.gains], from: from, delay: wait - _pad);
      for (final v in voices) {
        _so
          ..setProtectVoice(v, true)
          ..setDelaySamples(v, (next.delay * _rate).round());
      }
      if (_now case final old?) {
        unawaited(_rise(wait));
        _left[old.id] = ((((_position(old) + wait) / _bar).round() * _bar) % themeSeconds[old.id]!, DateTime.now());
        _ending.add(old..next = next);
      }
      _now = next;
      // Als Gruppe gestartet liegen alle vier Spuren im selben Tonblock
      final group = _so.createVoiceGroup();
      _so
        ..addVoicesToGroup(group, voices)
        ..setPause(group, false)
        ..destroyVoiceGroup(group);
    } on Object catch (e) {
      debugPrint('Musik „$id“ fehlt: $e');
      if (_wanted == id) _wanted = null;
    }
  }

  /// Stelle im Thema in Sekunden, vor dem Einsatz rückwärts gezählt
  double _position(_Playing p) {
    final at = _so.getPosition(p.voices.first).inMicroseconds / 1e6;
    if (at < p.reported) p.delay = 0;
    p
      ..reported = at
      ..begun = p.begun || at >= p.delay + _pad - .06;
    return (at - p.delay - _pad + p.from) % themeSeconds[p.id]!;
  }

  set mood(Mood m) => _mood = m;

  Future<void> _rise(double wait) async {
    try {
      final watch = Stopwatch()..start(), clip = await _clip('rise.${_mood == Mood.danger ? 'danger' : 'calm'}');
      final early = wait - watch.elapsedMicroseconds / 1e6 - _bar;
      if (_silent || early <= -_bar) return;
      final h = _so.play(clip, volume: 0, paused: true);
      // Entpackt im Speicher, da kostet Springen nichts
      early < 0 ? _so.seek(h, Duration(microseconds: (-early * 1e6).round())) : _so.setDelaySamples(h, (early * _rate).round());
      _so
        ..setPause(h, false)
        ..fadeVolume(h, _music * _music * .9, const Duration(milliseconds: 80));
    } on Object catch (e) {
      debugPrint('Anlauf fehlt: $e');
    }
  }

  /// Kurzer musikalischer Einwurf
  Future<void> sting(String id) async {
    if (_silent) return;
    try {
      final clip = await _clip('sting.$id');
      if (_silent) return;
      _so.play(clip, volume: _music * _music);
      final until = DateTime.now().add(_so.getLength(clip) * .55);
      if (until.isAfter(_duckUntil)) _duckUntil = until;
    } on Object catch (e) {
      debugPrint('Einwurf „$id“ fehlt: $e');
    }
  }

  /// Geräusch aus assets/klaenge. `pan` von −1 links bis 1 rechts.
  Future<void> fx(String name, {double volume = 1, double pan = 0, double vary = .04}) async {
    if (_silent || _effects == 0) return;
    try {
      final clip = await _clip(name);
      if (!_silent) _so.play(clip, volume: volume * _effects, pan: pan.clamp(-1, 1), scale: 1 + (_random.nextDouble() * 2 - 1) * vary);
    } on Object catch (e) {
      debugPrint('Geräusch „$name“ fehlt: $e');
    }
  }

  Set<String>? _spoken;

  /// Spricht eine Aufnahme aus assets/erzaehler und drückt die Musik so lange weg. `null`, wenn es sie nicht gibt.
  Future<Duration?> narrate(String name) async {
    if (_silent || _effects == 0) return null;
    try {
      final key = 'assets/erzaehler/$name.mp3';
      _spoken ??= (await AssetManifest.loadFromAssetBundle(rootBundle)).listAssets().toSet();
      if (!_spoken!.contains(key)) return null;
      final clip = await _keep(_clips, key, () async => _so.loadMem('$name.mp3', await _bytes(key)));
      if (_silent) return null;
      final voice = _so.play(clip, volume: math.min(1, _effects * 1.25)), length = _so.getLength(clip), until = DateTime.now().add(length);
      _so.setProtectVoice(voice, true);
      if (until.isAfter(_duckUntil)) _duckUntil = until;
      return length;
    } on Object catch (e) {
      debugPrint('Erzähler „$name“ fehlt: $e');
      return null;
    }
  }

  Future<void> _startSea() async {
    final clip = await _clip('meer');
    _sea = _so.play(clip, volume: 0, looping: true);
  }

  /// 0 weit über der Karte, 1 dicht über dem Wasser
  double seaNear = 0;

  void _tick() {
    final now = DateTime.now(), dt = math.min(.2, now.difference(_last).inMicroseconds / 1e6);
    _last = now;
    double toward(double a, double b, double tau) => a + (b - a) * (1 - math.exp(-dt / tau));
    _duckTo = now.isBefore(_duckUntil) ? .45 : 1;
    _duck = toward(_duck, _duckTo, _duckTo < _duck ? .04 : .5);
    final master = _music * _music * _duck;
    for (final p in [?_now, ..._ending]) {
      _position(p);
      p.heard += dt;
      // Blendet schnell ein und langsam aus
      p.fade = p.over ? toward(p.fade, 0, .45) : p.begun ? math.min(1, p.fade + dt / .06) : 0;
      final pass = (p.heard / themeSeconds[p.id]!).floor();
      p.breath = toward(p.breath, pass % 3 == 2 ? 0 : 1, .3);
      for (var i = 0; i < 4; i++) {
        p.gains[i] = toward(p.gains[i], _mood.gains[i], _mood == Mood.danger ? .12 : i == 3 ? .7 : .4);
        _so.setVolume(p.voices[i], master * p.fade * p.gains[i] * (i == 1 ? p.breath : 1));
      }
    }
    _ending.removeWhere((p) {
      if (!p.over || p.fade > .004) return false;
      for (final v in p.voices) {
        unawaited(_so.stop(v));
      }
      return true;
    });
    if (_sea case final s?) _so.setVolume(s, _effects * (.05 + .30 * seaNear));
  }

  /// App im Hintergrund: Der Ton hält an und geht später an derselben Stelle weiter. Stumm weiterzuspielen kostete Strom.
  /// Im Browser wird er nur stumm, denn manche lassen ihn ohne neue Eingabe nicht wieder anlaufen.
  Future<void> pause(bool hidden) async {
    if (kIsWeb) {
      if (_on) _so.setGlobalVolume(hidden ? 0 : 1);
      return;
    }
    if (hidden == _hidden) return;
    _hidden = hidden;
    if (!_on) return;
    try {
      if (hidden) {
        _timer?.cancel();
        _timer = null;
        await _so.stopAudioDevice(force: true);
      } else {
        await _so.startAudioDevice();
        if (!_hidden) _run();
      }
    } on Object catch (e) {
      debugPrint('Tonausgabe: $e');
    }
  }

  void dispose() {
    _timer?.cancel();
    if (_on) _so.deinit();
  }
}
