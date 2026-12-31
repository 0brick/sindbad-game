import 'dart:typed_data';

/// Packt Opus-Ton aus WebM in Ogg um, ohne ihn neu zu kodieren.
///
/// Die Musik liegt als WebM in packages/music, denn so spielt sie jeder Browser. SoLoud liest nur Ogg.
/// Umpacken beim Laden kostet Millisekunden und erspart 50 MB doppelter Dateien.
///
/// Mit `loop` und `from`, beide in Sekunden, beginnt eine Schleife dieser Länge erst bei `from` und läuft am Ende vorn weiter.
/// Springen könnte SoLoud auch selbst, dekodiert dafür aber alles davor und hält so lange den Ton an.
Uint8List webmToOgg(Uint8List webm, {double from = 0, int loop = 0}) {
  final packets = <Uint8List>[];
  Uint8List? head;
  var discard = 0;

  void walk(int from, int to) {
    var p = from;
    while (p < to) {
      var length = 1;
      while (length < 5 && webm[p] & (0x80 >> (length - 1)) == 0) {
        length++;
      }
      var id = 0;
      for (var i = 0; i < length; i++) {
        id = id * 256 + webm[p + i];
      }
      p += length;
      length = 1;
      while (length < 9 && webm[p] & (0x80 >> (length - 1)) == 0) {
        length++;
      }
      var size = webm[p] & (0xff >> length), unknown = size == 0xff >> length;
      for (var i = 1; i < length; i++) {
        size = size * 256 + webm[p + i];
        unknown = unknown && webm[p + i] == 0xff;
      }
      p += length;
      final end = unknown || p + size > to ? to : p + size;
      switch (id) {
        case 0x18538067 || 0x1F43B675 || 0xA0 || 0x1654AE6B || 0xAE: // Segment, Cluster, BlockGroup, Tracks, TrackEntry
          walk(p, end);
        case 0x63A2: // CodecPrivate: der fertige OpusHead
          head = Uint8List.sublistView(webm, p, end);
        case 0xA3 || 0xA1: // SimpleBlock, Block: Spurnummer (1), Zeit (2), Schalter (1), dann das Paket
          packets.add(Uint8List.sublistView(webm, p + 4, end));
        case 0x75A2: // DiscardPadding am letzten Paket, in Nanosekunden
          for (var i = p; i < end; i++) {
            discard = discard * 256 + webm[i];
          }
      }
      p = end;
    }
  }

  try {
    walk(0, webm.length);
  } on RangeError {
    throw const FormatException('beschädigte WebM-Datei');
  }
  final opusHead = head;
  if (opusHead == null || packets.isEmpty) throw const FormatException('kein Opus in WebM');
  if (from > 0) {
    final step = _samples(packets.first), skip = (from * 48000 / step).round(), turn = loop * 48000 ~/ step, all = [...packets];
    // Hinter dem Schleifenende liegt derselbe Klang wie vorn. Die Naht liegt mitten darin, damit der Decoder eingeschwungen ist
    final seam = turn + (all.length - turn) ~/ 2;
    for (var i = 0; i < all.length - 1; i++) {
      packets[i] = all[i + skip < seam ? i + skip : i + skip - turn];
    }
  }

  final out = BytesBuilder(copy: false);
  var sequence = 0;
  void page(List<Uint8List> content, int granule, int flags) {
    final lacing = [
      for (final c in content) ...[for (var n = c.length; n >= 255; n -= 255) 255, c.length % 255],
    ];
    final b = Uint8List(27 + lacing.length + content.fold(0, (n, c) => n + c.length)), d = ByteData.sublistView(b);
    b.setAll(0, [0x4f, 0x67, 0x67, 0x53, 0, flags]);
    d
      ..setUint32(6, granule % 0x100000000, Endian.little)
      ..setUint32(10, granule ~/ 0x100000000, Endian.little)
      ..setUint32(14, 0x53494e44, Endian.little)
      ..setUint32(18, sequence++, Endian.little);
    b[26] = lacing.length;
    b.setAll(27, lacing);
    var at = 27 + lacing.length;
    for (final c in content) {
      b.setAll(at, c);
      at += c.length;
    }
    var crc = 0;
    for (final x in b) {
      crc = ((crc << 8) ^ _table[((crc >> 24) & 0xff) ^ x]) & 0xffffffff;
    }
    d.setUint32(22, crc, Endian.little);
    out.add(b);
  }

  page([opusHead], 0, 2);
  page([Uint8List.fromList([...'OpusTags'.codeUnits, 0, 0, 0, 0, 0, 0, 0, 0])], 0, 0);
  var granule = 0, lacing = 0;
  var open = <Uint8List>[];
  for (final (i, packet) in packets.indexed) {
    final need = packet.length ~/ 255 + 1;
    if (lacing + need > 255) {
      page(open, granule, 0);
      open = [];
      lacing = 0;
    }
    open.add(packet);
    lacing += need;
    granule += _samples(packet);
    if (i == packets.length - 1) page(open, granule - discard * 48 ~/ 1000000, 4);
  }
  return out.takeBytes();
}

/// Länge eines Opus-Pakets in Abtastwerten bei 48 kHz, nach RFC 6716 Abschnitt 3.1
int _samples(Uint8List packet) {
  final toc = packet[0], config = toc >> 3;
  final frame = config < 12 ? const [480, 960, 1920, 2880][config & 3] : config < 16 ? const [480, 960][config & 1] : 120 << (config & 3);
  return frame * switch (toc & 3) { 0 => 1, 3 => packet[1] & 0x3f, _ => 2 };
}

final _table = () {
  final t = Uint32List(256);
  for (var i = 0; i < 256; i++) {
    var r = i << 24;
    for (var k = 0; k < 8; k++) {
      r = (r & 0x80000000 != 0 ? (r << 1) ^ 0x04c11db7 : r << 1) & 0xffffffff;
    }
    t[i] = r;
  }
  return t;
}();
