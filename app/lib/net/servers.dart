import 'dart:async';
import 'dart:convert';

import 'package:flutter/foundation.dart';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

import '../model.dart';
import 'address.dart';

const protocol = 2;

class ServerEntry {
  ServerEntry({required this.name, required this.address, this.resolved});
  String name;
  final String address;

  /// Unter dieser Adresse hat der Server zuletzt geantwortet.
  Uri? resolved;

  Json toJson() => {'name': name, 'address': address, if (resolved != null) 'resolved': '$resolved'};
  static ServerEntry? of(Object? j) => switch (j) {
    {'name': final String name, 'address': final String address} when ServerAddress.parse(address) != null => ServerEntry(name: name, address: address, resolved: Uri.tryParse((j as Map)['resolved'] as String? ?? '')?.nullIfEmpty),
    _ => null,
  };
}

extension on Uri {
  Uri? get nullIfEmpty => host.isEmpty ? null : this;
}

/// Ein Platz in einer Partie. Das Token ist der Zugang und steht nur auf diesem Gerät.
class SavedSeat {
  SavedSeat({required this.base, required this.token, required this.title, required this.name, required this.color});
  final Uri base;
  final String token, title, name, color;

  Json toJson() => {'base': '$base', 'token': token, 'title': title, 'name': name, 'color': color};
  static SavedSeat? of(Object? j) => switch (j) {
    {'base': final String base, 'token': final String token, 'title': final String title, 'name': final String name, 'color': final String color} => SavedSeat(base: Uri.parse(base), token: token, title: title, name: name, color: color),
    _ => null,
  };
}

enum Reach { asking, online, offline, foreign, outdated, blocked }

class ServerStatus {
  const ServerStatus(this.reach, {this.base, this.millis});
  final Reach reach;
  final Uri? base;
  final int? millis;
  bool get online => reach == Reach.online;
  bool get encrypted => base?.scheme == 'https';
}

/// Fehler mit einem Kürzel des Servers, z. B. `code_invalid`
class ApiFailure implements Exception {
  const ApiFailure(this.code);
  final String code;
}

/// Gemerkte Server und Plätze sowie die Anfragen vor dem Spielbeginn.
class Servers extends ChangeNotifier {
  Servers(this._prefs, {http.Client? client}) : _client = client ?? http.Client() {
    entries.addAll(_read('servers', ServerEntry.of));
    seats.addAll(_read('seats', SavedSeat.of));
  }

  static Future<Servers> open() async => Servers(await SharedPreferences.getInstance());

  final SharedPreferences _prefs;
  final http.Client _client;
  final entries = <ServerEntry>[];
  final seats = <SavedSeat>[];
  final status = <ServerEntry, ServerStatus>{};

  List<T> _read<T>(String key, T? Function(Object?) parse) {
    try {
      return [for (final j in jsonDecode(_prefs.getString(key) ?? '[]') as List) ?parse(j)];
    } on Object {
      return []; // Beschädigte Liste: lieber leer starten als gar nicht
    }
  }

  Future<void> _save() async {
    notifyListeners();
    await _prefs.setString('servers', jsonEncode(entries));
    await _prefs.setString('seats', jsonEncode(seats));
  }

  Future<ServerEntry> add(String name, String address, {bool first = false}) async {
    final known = entries.where((e) => e.address == address).firstOrNull;
    if (known != null) return known;
    final entry = ServerEntry(name: name.trim().isEmpty ? address : name.trim(), address: address);
    entries.insert(first ? 0 : entries.length, entry);
    await _save();
    unawaited(ping(entry));
    return entry;
  }

  /// Im Browser: Von hier kommt diese Seite.
  static Uri get origin => Uri(scheme: Uri.base.scheme, host: Uri.base.host, port: Uri.base.hasPort ? Uri.base.port : null);

  /// Im Browser: Der Server, von dem diese Seite kommt, steht von selbst in der Liste.
  Future<void> addOrigin() async {
    if (!kIsWeb) return;
    final here = origin;
    if (entries.any((e) => e.address == '$here' || e.resolved == here)) return;
    if ((await probe(here)).online) await add('Dieser Server', '$here', first: true);
  }

  Future<void> edit(ServerEntry old, String name, String address) async {
    final next = ServerEntry(name: name.trim().isEmpty ? address : name.trim(), address: address, resolved: old.address == address ? old.resolved : null);
    entries[entries.indexOf(old)] = next;
    status.remove(old);
    await _save();
    unawaited(ping(next));
  }

  Future<void> remove(ServerEntry entry) {
    entries.remove(entry);
    status.remove(entry);
    return _save();
  }

  Future<void> move(int from, int to) {
    entries.insert(to, entries.removeAt(from));
    return _save();
  }

  Future<void> keep(SavedSeat seat) {
    seats
      ..removeWhere((s) => s.token == seat.token)
      ..insert(0, seat);
    return _save();
  }

  Future<void> forget(String token) {
    seats.removeWhere((s) => s.token == token);
    return _save();
  }

  void pingAll() => entries.forEach(ping);

  /// Fragt den Server, ob er da ist und die App versteht.
  Future<ServerStatus> ping(ServerEntry entry) async {
    status[entry] = const ServerStatus(Reach.asking);
    notifyListeners();
    final known = entry.resolved;
    var candidates = ServerAddress.parse(entry.address)!.candidates();
    // Wer einmal verschlüsselt erreichbar war, wird nie stillschweigend unverschlüsselt angesprochen
    if (known?.scheme == 'https') candidates = candidates.where((u) => u.scheme == 'https').toList();
    if (known != null && candidates.remove(known)) candidates.insert(0, known);
    var worst = const ServerStatus(Reach.offline);
    for (final base in candidates) {
      final found = await probe(base);
      if (found.online) {
        entry.resolved = base;
        status[entry] = found;
        await _save();
        return found;
      }
      if (worst.reach == Reach.offline) worst = found;
    }
    status[entry] = worst;
    notifyListeners();
    return worst;
  }

  /// Browser verbieten einer verschlüsselten Seite unverschlüsselte Ziele, außer auf dem eigenen Rechner.
  static bool blockedByBrowser(Uri base) => kIsWeb && Uri.base.scheme == 'https' && base.scheme == 'http' && base.host != 'localhost' && base.host != '127.0.0.1';

  Future<ServerStatus> probe(Uri base) async {
    if (blockedByBrowser(base)) return const ServerStatus(Reach.blocked);
    final clock = Stopwatch()..start();
    try {
      final body = await _send(http.Request('GET', endpoint(base, '/api/server')), const Duration(seconds: 4));
      if (body['game'] != 'sindbad') return const ServerStatus(Reach.foreign);
      if (body['protocol'] != protocol) return ServerStatus(Reach.outdated, base: base);
      return ServerStatus(Reach.online, base: base, millis: clock.elapsedMilliseconds);
    } on ApiFailure catch (e) {
      return ServerStatus(e.code == 'unreachable' ? Reach.offline : Reach.foreign);
    }
  }

  static Uri endpoint(Uri base, String path) => base.replace(path: '${base.path}$path');

  Future<Json> _send(http.Request request, Duration limit) async {
    try {
      request.followRedirects = false;
      final answer = await _client.send(request).timeout(limit), bytes = <int>[];
      await for (final chunk in answer.stream.timeout(limit)) {
        bytes.addAll(chunk);
        if (bytes.length > 64 * 1024) throw const ApiFailure('foreign');
      }
      final body = jsonDecode(utf8.decode(bytes));
      if (body is! Json) throw const ApiFailure('foreign');
      if (answer.statusCode >= 400) throw ApiFailure(body['error'] as String? ?? 'internal');
      return body;
    } on FormatException {
      throw const ApiFailure('foreign');
    } on TimeoutException {
      throw const ApiFailure('unreachable');
    } on http.ClientException {
      throw const ApiFailure('unreachable');
    }
  }

  Future<Json> _post(Uri base, String path, Json body, [String? token]) => _send(
    http.Request('POST', endpoint(base, path))
      ..headers['content-type'] = 'application/json'
      ..headers.addAll({if (token != null) 'authorization': 'Bearer $token'})
      ..body = jsonEncode(body),
    const Duration(seconds: 10),
  );

  /// Was hinter einem Einladungscode steckt: `{title, status, colors}` oder `{title, status, seats}`
  Future<Json> check(Uri base, String code) => _post(base, '/api/join/check', {'code': code});

  Future<SavedSeat> join(Uri base, String code, {required String title, required String name, required String color, int? seat}) async {
    final answer = await _post(base, '/api/join', seat == null ? {'code': code, 'name': name, 'color': color} : {'code': code, 'seat': seat}, seats.where((s) => s.base == base).firstOrNull?.token);
    final saved = SavedSeat(base: base, token: answer['token'] as String, title: title, name: name, color: color);
    await keep(saved);
    return saved;
  }

  @override
  void dispose() {
    _client.close();
    super.dispose();
  }
}

String failureText(String code) => switch (code) {
  'code_invalid' => 'Dieser Code passt zu keinem freien Platz. Prüfe ihn, oder frage nach einem neuen.',
  'game_over' => 'Diese Partie ist schon vorbei.',
  'seat_taken' => 'Dieser Platz ist nicht mehr frei. Lass den Code noch einmal prüfen.',
  'name_taken' => 'So heißt an diesem Tisch schon jemand. Nimm einen anderen Namen.',
  'color_taken' => 'Diese Farbe wurde gerade vergeben. Wähle eine andere.',
  'already_joined' => 'Du sitzt schon an diesem Tisch. Öffne die Partie unter „Deine Plätze“.',
  'rate_limited' => 'Zu viele Versuche. Warte eine Minute.',
  'unreachable' => 'Der Server antwortet nicht. Prüfe Adresse und Verbindung.',
  'invalid' => 'Der Server nimmt diese Eingabe nicht an. Prüfe Code und Namen.',
  'foreign' => 'Unter dieser Adresse läuft kein Sindbad-Server.',
  _ => 'Der Server meldet einen Fehler. Versuche es gleich noch einmal.',
};
