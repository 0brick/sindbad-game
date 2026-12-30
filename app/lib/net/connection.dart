import 'dart:async';
import 'dart:convert';
import 'dart:math' as math;

import 'package:flutter/foundation.dart';
import 'package:web_socket_channel/web_socket_channel.dart';

import '../model.dart';
import 'servers.dart';

enum Link { connecting, open, lost, ended }

/// Verbindung zu einem Platz. Verbindet sich nach einem Abbruch von selbst neu.
class Connection extends ChangeNotifier {
  Connection(this.seat, {WebSocketChannel Function(Uri, List<String>)? connect}) : _connect = connect ?? ((uri, p) => WebSocketChannel.connect(uri, protocols: p)) {
    _open();
  }

  final SavedSeat seat;
  final WebSocketChannel Function(Uri, List<String>) _connect;
  WebSocketChannel? _channel;
  Timer? _retry;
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
    final base = Servers.endpoint(seat.base, '/api/play/ws');
    final uri = base.replace(scheme: base.scheme == 'https' ? 'wss' : 'ws');
    WebSocketChannel? mine;
    try {
      mine = _channel = _connect(uri, ['sindbad', seat.token]);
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
        if (_disposed) return;
        if (data is String) _receive(data);
      }
    } on Object catch (e) {
      debugPrint('Verbindung unterbrochen: ${e.runtimeType}');
    }
    if (_disposed || _channel != mine || link == Link.ended) return;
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

  void _receive(String data) {
    final Json m;
    try {
      m = jsonDecode(data) as Json;
      switch (m['type']) {
        case 'view':
          final next = Snapshot(m);
          snapshot = next;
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
    notifyListeners();
    return true;
  }

  void setReady(bool ready) => _send({'action': {'type': 'setReady', 'ready': ready}});
  void leaveLobby() => _send({'action': {'type': 'leaveLobby'}});

  @override
  void dispose() {
    _disposed = true;
    _retry?.cancel();
    _channel?.sink.close();
    super.dispose();
  }
}
