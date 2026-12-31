import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'world/stage.dart' show Quality;

/// Einstellungen dieses Geräts
class Settings extends ChangeNotifier {
  Settings(this._prefs);
  final SharedPreferences _prefs;

  double get music => _prefs.getDouble('musik') ?? .7;
  double get effects => _prefs.getDouble('geraeusche') ?? .8;
  Quality get quality => Quality.values.where((q) => q.name == _prefs.getString('guete')).firstOrNull ?? Quality.medium;

  /// Sätze des Erzählers als Untertitel und, wo es eine Aufnahme gibt, gesprochen
  bool get narrator => _prefs.getBool('erzaehler') ?? true;

  /// Weniger Bewegung: keine Kameraflüge, kein Ruckeln, keine Blitze. Ohne eigene Wahl gilt die des Systems.
  bool? get calm => _prefs.getBool('ruhig');

  /// Zuletzt unter /viewgame eingegebener Code. Nach dem Neuladen muss ihn niemand noch einmal mit der Fernbedienung tippen.
  String get watchCode => _prefs.getString('zuschauercode') ?? '';
  String get name => _prefs.getString('name') ?? '';

  Future<void> _set(Future<bool> write) async {
    notifyListeners();
    await write;
    notifyListeners();
  }

  set music(double v) => _set(_prefs.setDouble('musik', v));
  set effects(double v) => _set(_prefs.setDouble('geraeusche', v));
  set quality(Quality v) => _set(_prefs.setString('guete', v.name));
  set calm(bool? v) => _set(_prefs.setBool('ruhig', v ?? false));
  set narrator(bool v) => _set(_prefs.setBool('erzaehler', v));
  set watchCode(String v) => _set(_prefs.setString('zuschauercode', v));
  set name(String v) => _set(_prefs.setString('name', v));
}
