import 'dart:async';
import 'dart:math' as math;

import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:flutter_soloud/flutter_soloud.dart';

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
  _Playing(this.id, this.voices, this.gains);
  final String id;
  final List<SoundHandle> voices;
  final List<double> gains;
  double fade = 0, fadeTo = 1, breath = 1;

  /// Durchlauf des Themas; nach zweien pausiert die Melodie einen lang
  double heard = 0;
}

/// Musik und Geräusche. Die Musik folgt dem Referenz-Player in packages/music/src/player.ts:
/// vier Spuren je Thema, Wechsel auf den Taktstrich, Stimmungen sofort, Einwürfe drücken die Musik kurz weg.
///
/// Kein Aufruf wirft. Ohne Tonausgabe bleibt das Spiel still.
class Sound {
  static const _rate = 48000, _bar = 2.5, _pad = .25;

  final _so = SoLoud.instance;
  Future<bool>? _ready;
  bool _on = false;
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
      await _so.init(sampleRate: _rate, bufferSize: 1024);
      _so.setMaxActiveVoiceCount(48);
      _on = true;
      _timer = Timer.periodic(const Duration(milliseconds: 33), (_) => _tick());
      unawaited(_startSea());
      if (_wanted case final id?) {
        _wanted = null;
        unawaited(play(id, _mood));
      }
    } on Object catch (e) {
      debugPrint('Ohne Ton: $e');
    }
    return _on;
  }();

  Future<Uint8List> _bytes(String key) async => (await rootBundle.load(key)).buffer.asUint8List();

  /// Themen bleiben gepackt im Speicher und werden beim Spielen dekodiert. Entpackt wären es rund 90 MB je Thema.
  Future<AudioSource> _track(String name, {LoadMode mode = LoadMode.memory}) async => _so.loadMem('$name.ogg', webmToOgg(await _bytes('packages/sindbad_music/assets/$name.webm')), mode: mode);

  Future<AudioSource> _clip(String name) => _clips[name] ??= name.startsWith(RegExp('sting|rise')) ? _track(name) : () async {
    return _so.loadMem('$name.ogg', await _bytes('assets/klaenge/$name.ogg'));
  }();

  Future<List<AudioSource>> _theme(String id) {
    final job = _themes.remove(id) ?? () async {
      return [for (final s in _stems) await _track('$id.$s', mode: LoadMode.disk)];
    }();
    _themes[id] = job;
    for (final old in [..._themes.keys].take(math.max(0, _themes.length - 2))) {
      if (old == _now?.id || _ending.any((p) => p.id == old)) continue;
      unawaited(_themes.remove(old)!.then((l) => Future.wait(l.map(_so.disposeSource)), onError: (_) => <void>[]));
    }
    return job;
  }

  Future<void> play(String id, [Mood mood = Mood.normal]) async {
    _mood = mood;
    if (_wanted == id) return;
    _wanted = id;
    if (!_on) return;
    try {
      final sources = await _theme(id);
      if (_wanted != id || _now?.id == id) return;
      final wait = _toNextBar(), left = _left[id], length = themeSeconds[id]!;
      final from = left != null && DateTime.now().difference(left.$2).inSeconds < 180 ? left.$1 : 0.0;
      if (_now case final old?) {
        unawaited(_rise(wait));
        _left[old.id] = ((((_position(old) + wait) / _bar).round() * _bar) % themeSeconds[old.id]!, DateTime.now());
        _ending.add(old..fadeTo = 0);
      }
      final voices = [
        for (final s in sources)
          _so.play(s, volume: 0, paused: true, looping: true, loopingStartOffsetAt: (_pad * _rate).round(), loopingEndOffsetAt: ((_pad + length) * _rate).round()),
      ];
      for (final v in voices) {
        _so
          ..setProtectVoice(v, true)
          ..seek(v, Duration(microseconds: ((_pad + from) * 1e6).round()))
          ..setDelaySamples(v, (wait * _rate).round());
      }
      _now = _Playing(id, voices, [..._mood.gains])..heard = from;
      // Als Gruppe gestartet liegen alle vier Spuren im selben Tonblock
      final group = _so.createVoiceGroup();
      _so
        ..addVoicesToGroup(group, voices)
        ..setPause(group, false)
        ..destroyVoiceGroup(group);
    } on Object catch (e) {
      debugPrint('Musik „$id“ fehlt: $e');
    }
  }

  double _position(_Playing p) => (_so.getPosition(p.voices.first).inMicroseconds / 1e6 - _pad) % themeSeconds[p.id]!;
  double _toNextBar() => _now == null ? .03 : _bar - _position(_now!) % _bar;

  set mood(Mood m) => _mood = m;

  Future<void> _rise(double wait) async {
    final clip = await _clip('rise.${_mood == Mood.danger ? 'danger' : 'calm'}');
    final h = _so.play(clip, volume: 0, paused: true);
    _so
      ..seek(h, Duration(microseconds: (math.max(0, _bar - wait) * 1e6).round()))
      ..setPause(h, false)
      ..fadeVolume(h, _music * _music * .9, const Duration(milliseconds: 80));
  }

  /// Kurzer musikalischer Einwurf
  Future<void> sting(String id) async {
    if (!_on) return;
    try {
      final clip = await _clip('sting.$id');
      _so.play(clip, volume: _music * _music);
      final until = DateTime.now().add(_so.getLength(clip) * .55);
      if (until.isAfter(_duckUntil)) _duckUntil = until;
    } on Object catch (e) {
      debugPrint('Einwurf „$id“ fehlt: $e');
    }
  }

  /// Geräusch aus assets/klaenge. `pan` von −1 links bis 1 rechts.
  Future<void> fx(String name, {double volume = 1, double pan = 0, double vary = .04}) async {
    if (!_on || _effects == 0) return;
    try {
      _so.play(await _clip(name), volume: volume * _effects, pan: pan.clamp(-1, 1), scale: 1 + (_random.nextDouble() * 2 - 1) * vary);
    } on Object catch (e) {
      debugPrint('Geräusch „$name“ fehlt: $e');
    }
  }

  Set<String>? _spoken;

  /// Spricht eine Aufnahme aus assets/erzaehler und drückt die Musik so lange weg. `null`, wenn es sie nicht gibt.
  Future<Duration?> narrate(String name) async {
    if (!_on || _effects == 0) return null;
    try {
      final key = 'assets/erzaehler/$name.mp3';
      _spoken ??= (await AssetManifest.loadFromAssetBundle(rootBundle)).listAssets().toSet();
      if (!_spoken!.contains(key)) return null;
      final clip = await (_clips[key] ??= () async {
        return _so.loadMem('$name.mp3', await _bytes(key));
      }());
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
      p.heard += dt;
      // Blendet schnell ein und langsam aus
      p.fade = p.fadeTo > p.fade ? math.min(p.fadeTo, p.fade + dt / .06) : toward(p.fade, p.fadeTo, .45);
      final pass = (p.heard / themeSeconds[p.id]!).floor();
      p.breath = toward(p.breath, pass % 3 == 2 ? 0 : 1, .3);
      for (var i = 0; i < 4; i++) {
        p.gains[i] = toward(p.gains[i], _mood.gains[i], _mood == Mood.danger ? .12 : i == 3 ? .7 : .4);
        _so.setVolume(p.voices[i], master * p.fade * p.gains[i] * (i == 1 ? p.breath : 1));
      }
    }
    _ending.removeWhere((p) {
      if (p.fade > .004) return false;
      for (final v in p.voices) {
        unawaited(_so.stop(v));
      }
      return true;
    });
    if (_sea case final s?) _so.setVolume(s, _effects * (.05 + .30 * seaNear));
  }

  /// App im Hintergrund: Ton anhalten
  void pause(bool hidden) {
    if (!_on) return;
    _so.setGlobalVolume(hidden ? 0 : 1);
  }

  void dispose() {
    _timer?.cancel();
    if (_on) _so.deinit();
  }
}
