/// Adresse eines Servers, wie sie jemand eintippt: IP, Domain, mit oder ohne Port und Protokoll.
class ServerAddress {
  const ServerAddress._(this.host, this.port, this.secure, this.path);

  /// IPv6 ohne Klammern
  final String host;
  final int? port;

  /// `null`, wenn kein Protokoll dabeistand
  final bool? secure;

  /// Leer oder mit `/` am Anfang und ohne am Ende
  final String path;

  static const defaultPort = 8080;
  static final _name = RegExp(r'^(?=.{1,253}$)([a-z0-9_]([a-z0-9_-]{0,61}[a-z0-9_])?)(\.[a-z0-9_]([a-z0-9_-]{0,61}[a-z0-9_])?)*\.?$');
  static final _v4 = RegExp(r'^\d{1,3}(\.\d{1,3}){3}$');

  /// `null`, wenn daraus keine Adresse wird. Zugangsdaten, Abfragen und Anker sind nicht erlaubt.
  static ServerAddress? parse(String input) {
    var s = input.trim();
    if (s.isEmpty || s.length > 300) return null;
    bool? secure;
    final scheme = RegExp(r'^([a-z]+)://', caseSensitive: false).firstMatch(s);
    if (scheme != null) {
      secure = switch (scheme[1]!.toLowerCase()) { 'https' || 'wss' => true, 'http' || 'ws' => false, _ => null };
      if (secure == null) return null;
      s = s.substring(scheme.end);
    }
    // Eine nackte IPv6-Adresse hat mehr als einen Doppelpunkt und keine Klammern
    if (!s.startsWith('[') && ':'.allMatches(s.split('/').first).length > 1) {
      final cut = s.indexOf('/');
      s = cut < 0 ? '[$s]' : '[${s.substring(0, cut)}]${s.substring(cut)}';
    }
    final Uri uri;
    try {
      uri = Uri.parse('http://$s');
    } on FormatException {
      return null;
    }
    if (uri.userInfo.isNotEmpty || uri.hasQuery || uri.hasFragment || uri.host.isEmpty) return null;
    if (uri.hasPort && (uri.port < 1 || uri.port > 65535)) return null;
    final host = uri.host.toLowerCase();
    if (!host.contains(':')) {
      if (!_name.hasMatch(host)) return null;
      if (_v4.hasMatch(host) ? host.split('.').any((p) => int.parse(p) > 255) : RegExp(r'^[\d.]+$').hasMatch(host)) return null;
    }
    final typedPort = RegExp(r'^(\[[^\]]*\]|[^:/]*):(\d+)').hasMatch(s);
    return ServerAddress._(host, typedPort ? uri.port : null, secure, uri.path.replaceFirst(RegExp(r'/+$'), ''));
  }

  bool get _isIp => host.contains(':') || _v4.hasMatch(host);

  /// Heimnetz oder dieser Rechner. Dort gibt es kaum je ein Zertifikat.
  bool get isLocal => _isIp || !host.contains('.') || host.endsWith('.local') || host.endsWith('.lan') || host.endsWith('.home.arpa') || host.endsWith('.fritz.box');

  Uri _base(bool https, [int? otherPort]) => Uri(scheme: https ? 'https' : 'http', host: host, port: port ?? otherPort, path: path);

  /// Diese Adressen werden der Reihe nach versucht. Domains zuerst verschlüsselt.
  List<Uri> candidates() {
    if (secure case final s?) return [_base(s)];
    if (port != null) return isLocal ? [_base(false), _base(true)] : [_base(true), _base(false)];
    if (isLocal) return [_base(false, defaultPort), _base(false), _base(true)];
    return [_base(true), _base(false, defaultPort), _base(false)];
  }

  @override
  String toString() {
    final h = host.contains(':') ? '[$host]' : host;
    return '${secure == null ? '' : secure! ? 'https://' : 'http://'}$h${port == null ? '' : ':$port'}$path';
  }
}
