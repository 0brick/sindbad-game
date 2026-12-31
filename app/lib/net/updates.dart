import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

/// Eine neuere Fassung aus den Releases auf GitHub
class Update {
  const Update(this.version, this.apk, this.size);
  final String version;
  final Uri apk;
  final int size;

  static final _form = RegExp(r'^v?(\d+)\.(\d+)\.(\d+)$');
  static List<int>? _parts(String version) => switch (_form.firstMatch(version)) {
    final m? => [for (var i = 1; i <= 3; i++) int.parse(m[i]!)],
    null => null,
  };

  static bool newer(String a, String than) {
    final x = _parts(a), y = _parts(than);
    if (x == null || y == null) return false;
    for (var i = 0; i < 3; i++) {
      if (x[i] != y[i]) return x[i] > y[i];
    }
    return false;
  }

  /// `null`, wenn die Antwort kein Release mit einer APK beschreibt.
  static Update? of(Object? j) {
    if (j case {'tag_name': final String tag, 'assets': final List<Object?> assets} when _form.hasMatch(tag)) {
      for (final a in assets) {
        if (a case {'name': final String name, 'browser_download_url': final String url, 'size': final int size} when name.endsWith('-android.apk')) {
          return Update(tag.replaceFirst('v', ''), Uri.parse(url), size);
        }
      }
    }
    return null;
  }
}

enum UpdateStep { offered, loading, ready }

/// Hält die Android-App aktuell. Alle anderen Fassungen fragen nie nach.
///
/// Die Echtheit prüft Android selbst: Es installiert ein Update nur, wenn es mit demselben Schlüssel signiert ist.
class Updates extends ChangeNotifier {
  Updates(this._prefs, {http.Client? client, this._folder}) : _client = client ?? http.Client();

  static final latest = Uri.parse('https://api.github.com/repos/0brick/sindbad-game/releases/latest');
  static const channel = MethodChannel('sindbad/update');

  final SharedPreferences _prefs;
  final http.Client _client;
  final Directory? _folder;

  Update? found;
  String installed = '';
  UpdateStep step = UpdateStep.offered;

  /// 0 bis 1, solange geladen wird
  double progress = 0;
  String? failure;

  /// Sucht eine neuere Fassung. `true`, wenn sie angeboten werden soll, also nicht schon verschoben wurde.
  Future<bool> check() async {
    if (kIsWeb || defaultTargetPlatform != TargetPlatform.android) return false;
    try {
      installed = await channel.invokeMethod<String>('version') ?? '';
      final answer = await _client.get(latest, headers: const {'accept': 'application/vnd.github+json'}).timeout(const Duration(seconds: 10));
      if (answer.statusCode != 200) return false;
      final update = Update.of(jsonDecode(utf8.decode(answer.bodyBytes)));
      if (update == null || !Update.newer(update.version, installed)) return false;
      found = update;
      notifyListeners();
      return _prefs.getString('update-spaeter') != update.version;
    } on Object catch (e) {
      // Ohne Netz oder bei einer Störung von GitHub wird einfach beim nächsten Start wieder gefragt
      debugPrint('Keine Auskunft über Updates: $e');
      return false;
    }
  }

  /// Fragt für diese Fassung nicht mehr von allein, erst wieder für die nächste.
  Future<void> postpone() => _prefs.setString('update-spaeter', found!.version);

  File get _file => File('${(_folder ?? Directory.systemTemp).path}/sindbad-${found!.version}.apk');

  /// Lädt die Fassung und übergibt sie Android zum Installieren.
  Future<void> load() async {
    if (step == UpdateStep.loading) return;
    final update = found!, file = _file;
    step = UpdateStep.loading;
    progress = 0;
    failure = null;
    notifyListeners();
    try {
      // Schon beim letzten Mal vollständig geladen, aber nicht installiert
      if (!file.existsSync() || file.lengthSync() != update.size) await _fetch(update, file);
    } on Object catch (e) {
      debugPrint('Update nicht geladen: $e');
      step = UpdateStep.offered;
      failure = e is FileSystemException ? 'Das Update ließ sich nicht speichern. Prüfe, ob genug Speicher frei ist.' : 'Das Update ließ sich nicht laden. Prüfe die Verbindung und versuche es noch einmal.';
      notifyListeners();
      return;
    }
    step = UpdateStep.ready;
    notifyListeners();
    await install();
  }

  Future<void> _fetch(Update update, File file) async {
    final answer = await _client.send(http.Request('GET', update.apk)).timeout(const Duration(seconds: 20));
    if (answer.statusCode != 200) throw http.ClientException('Status ${answer.statusCode}');
    final out = await file.open(mode: FileMode.write);
    var got = 0;
    try {
      await for (final chunk in answer.stream.timeout(const Duration(seconds: 30))) {
        await out.writeFrom(chunk);
        got += chunk.length;
        final now = (got / update.size).clamp(0.0, 1.0);
        // Nur ganze Prozente melden, sonst baut sich die Tafel tausendfach neu auf
        if ((now * 100).floor() != (progress * 100).floor()) {
          progress = now;
          notifyListeners();
        }
      }
    } finally {
      await out.close();
    }
    if (got != update.size) throw http.ClientException('$got statt ${update.size} Bytes');
  }

  /// Öffnet die Nachfrage von Android. Gelingt das Update, beendet Android die App.
  Future<void> install() async {
    failure = null;
    notifyListeners();
    try {
      await channel.invokeMethod<void>('install', _file.path);
    } on PlatformException catch (e) {
      debugPrint('Update nicht installiert: ${e.code} ${e.message}');
      failure = switch (e.code) {
        'abgebrochen' => null,
        'signatur' => 'Dieses Update passt nicht zur installierten App, denn sie stammt aus einer anderen Quelle. Deinstalliere sie und installiere Sindbad neu von GitHub.',
        'speicher' => 'Für das Update ist zu wenig Speicher frei.',
        _ => 'Android hat das Update nicht angenommen. Versuche es noch einmal.',
      };
      notifyListeners();
    }
  }

  @override
  void dispose() {
    _client.close();
    super.dispose();
  }
}
