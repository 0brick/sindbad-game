import 'dart:async';
import 'dart:convert';
import 'dart:math' as math;

import 'package:flutter/foundation.dart';
import 'package:web_socket_channel/io.dart';
import 'package:web_socket_channel/web_socket_channel.dart';

import '../model.dart';
import 'servers.dart';

typedef Connect = WebSocketChannel Function(Uri uri, List<String> protocols);

enum Link { connecting, open, lost, ended }

/// Verbindung zu einem Platz oder, mit dem Einladungscode, zum Zuschauen. Verbindet sich nach einem Abbruch von selbst neu.
class Connection extends ChangeNotifier {
  Connection(SavedSeat this.seat, {this._connect = _dial}) : base = seat.base, pass = seat.token {
    _open();
  }
  Connection.watch(this.base, String code, {this._connect = _dial}) : seat = null, pass = code {
    _open();
  }

  // Wechselt ein Handy vom WLAN ins Mobilnetz, schließt niemand die alte Leitung. Nur ein ausbleibendes Echo verrät das.
  // Browser senden selbst keins, dort hilft [_patience].
  static WebSocketChannel _dial(Uri uri, List<String> protocols) =>
      kIsWeb ? WebSocketChannel.connect(uri, protocols: protocols) : IOWebSocketChannel.connect(uri, protocols: protocols, pingInterval: const Duration(seconds: 15));

  /// So lange darf der Server für die Antwort auf eine Aktion brauchen, dann gilt die Leitung als tot.
  static const _patience = Duration(seconds: 8);

  /// `null` beim Zuschauen
  final SavedSeat? seat;
  final Uri base;

  /// Zugang zum Platz oder Einladungscode
  final String pass;
  final Connect _connect;
  WebSocketChannel? _channel;
  Timer? _retry, _answer;
  int _fails = 0, _nextId = 0;
  bool _disposed = false;

  Link link = Link.connecting;

  /// Der Zugang wurde nie angenommen: Der Server lehnt schon die Verbindung ab.
  bool get neverOpened => !_everOpen && _fails >= 3;
  bool _everOpen = false;

  /// Grund des Servers, wenn der Platz oder die Partie weg ist
  String? endedBecause;
  Snapshot? snapshot;
  Set<int> connected = {};
  Json? board;

  /// Wartet auf die Antwort zu einer Aktion. Verhindert doppelte Klicks.
  bool waiting = false;

  /// Jede neue Ansicht in ihrer Reihenfolge, für den Ablauf der Animationen
  void Function(Snapshot)? onSnapshot;
  void Function(Json plan)? onBoard;
  void Function(String reason)? onRejected;

  Future<void> _open() async {
    final uri = Servers.endpoint(base, seat == null ? '/api/watch/ws' : '/api/play/ws').replace(scheme: base.scheme == 'https' ? 'wss' : 'ws');
    WebSocketChannel? mine;
    try {
      mine = _channel = _connect(uri, ['sindbad', pass]);
      await mine.ready.timeout(const Duration(seconds: 10));
      if (_disposed || _channel != mine) {
        await mine.sink.close();
        return;
      }
      link = Link.open;
      _fails = 0;
      _everOpen = true;
      waiting = false;
      notifyListeners();
      await for (final data in mine.stream) {
        if (_disposed || _channel != mine) return;
        if (data is String) _receive(data);
      }
    } on Object catch (e) {
      debugPrint('Verbindung unterbrochen: ${e.runtimeType}');
    }
    if (_disposed || _channel != mine || link == Link.ended) return;
    // Der Code gilt nur bis zum Ende der Partie. Der Endstand bleibt stehen, statt an einem neuen Versuch zu scheitern
    if (seat == null && snapshot?.status == 'finished') return;
    link = Link.lost;
    waiting = false;
    _retry = Timer(Duration(milliseconds: math.min(15000, 800 * (1 << math.min(_fails, 5)))), _open);
    _fails++;
    notifyListeners();
  }

  void retryNow() {
    if (link != Link.lost) return;
    _retry?.cancel();
    _open();
  }

  /// Verbindet neu, ohne auf das Ende der alten Leitung zu warten.
  void _hang() {
    if (_disposed || !waiting || link != Link.open) return;
    unawaited(_channel?.sink.close());
    waiting = false;
    link = Link.lost;
    notifyListeners();
    _open();
  }

  void _receive(String data) {
    final Json m;
    try {
      m = jsonDecode(data) as Json;
      switch (m['type']) {
        case 'view':
          final next = Snapshot(m);
          snapshot = next;
          _answer?.cancel();
          connected = {for (final s in next.seats) if (s.connected) s.seat};
          waiting = false;
          onSnapshot?.call(next);
        case 'board':
          board = m['plan'] as Json;
          onBoard?.call(board!);
        case 'presence':
          connected = {...ints(m['connected'])};
        case 'rejected':
          waiting = false;
          _answer?.cancel();
          onRejected?.call(m['reason'] as String);
        case 'closed':
          link = Link.ended;
          endedBecause = m['reason'] as String;
      }
    } on Object catch (e) {
      // Eine unlesbare Nachricht darf die Partie nicht beenden
      debugPrint('Nachricht nicht verstanden: $e');
      return;
    }
    notifyListeners();
  }

  void _send(Json message) => _channel?.sink.add(jsonEncode(message));

  /// Schickt eine Entscheidung zum gezeigten Stand. Hat sich inzwischen etwas geändert, lehnt der Server sie ab.
  bool act(Json action) {
    if (link != Link.open || waiting || snapshot == null) return false;
    waiting = true;
    _send({'id': '${++_nextId}', 'version': snapshot!.version, 'action': action});
    _answer?.cancel();
    _answer = Timer(_patience, _hang);
    notifyListeners();
    return true;
  }

  void setReady(bool ready) => _send({'action': {'type': 'setReady', 'ready': ready}});
  void leaveLobby() => _send({'action': {'type': 'leaveLobby'}});

  @override
  void dispose() {
    _disposed = true;
    _retry?.cancel();
    _answer?.cancel();
    _channel?.sink.close();
    super.dispose();
  }
}
