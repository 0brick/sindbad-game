import 'dart:io';
import 'dart:typed_data';

import 'package:flutter_test/flutter_test.dart';
import 'package:sindbad/audio/webm.dart';

void main() {
  final folder = Directory('../packages/music/assets');

  test('jede Musikdatei wird zu gültigem Ogg mit derselben Länge', () {
    final files = folder.listSync().whereType<File>().where((f) => f.path.endsWith('.webm')).toList();
    expect(files, hasLength(86));
    for (final f in files) {
      final ogg = webmToOgg(f.readAsBytesSync());
      expect(String.fromCharCodes(ogg.sublist(0, 4)), 'OggS', reason: f.path);
      // Die Nutzdaten bleiben, nur der Rahmen ändert sich
      expect((ogg.length - f.lengthSync()).abs(), lessThan(f.lengthSync() * .03), reason: f.path);
    }
  });

  test('eine Schleife beginnt an jedem Takt, ohne ein Paket zu verlieren', () {
    final webm = File('${folder.path}/basra.base.webm').readAsBytesSync(), whole = webmToOgg(webm);
    for (final from in [2.5, 30.0, 57.5]) {
      final ogg = webmToOgg(webm, from: from, loop: 60);
      expect(_length(ogg), _length(whole), reason: '$from');
      // 0,25 s Vorlauf, dann dieselben Pakete wie in der ganzen Datei ab dieser Stelle
      expect(_packets(ogg).sublist(0, 100), _packets(whole).sublist((from * 50).round()).take(100), reason: '$from');
      expect(_packets(ogg)[3000 - (from * 50).round() + 20], _packets(whole)[20], reason: 'am Ende geht es vorn weiter');
    }
  });

  test('alles andere wird abgelehnt', () {
    expect(() => webmToOgg(Uint8List.fromList(List.filled(64, 0x81))), throwsFormatException);
  });
}

/// Zeitstempel der letzten Seite
int _length(Uint8List ogg) {
  var last = 0;
  for (var p = 0; p < ogg.length; p += _size(ogg, p)) {
    last = ByteData.sublistView(ogg).getUint32(p + 6, Endian.little);
  }
  return last;
}

int _size(Uint8List ogg, int p) => 27 + ogg[p + 26] + ogg.sublist(p + 27, p + 27 + ogg[p + 26]).fold(0, (a, b) => a + b);

/// Alle Tonpakete, ohne die beiden Kopfpakete
List<List<int>> _packets(Uint8List ogg) {
  final out = <List<int>>[];
  for (var p = 0; p < ogg.length; p += _size(ogg, p)) {
    var at = p + 27 + ogg[p + 26], from = at;
    for (final lace in ogg.sublist(p + 27, at)) {
      at += lace;
      if (lace < 255) {
        out.add(ogg.sublist(from, at));
        from = at;
      }
    }
  }
  return out.sublist(2);
}
