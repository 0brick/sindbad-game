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

  test('alles andere wird abgelehnt', () {
    expect(() => webmToOgg(Uint8List.fromList(List.filled(64, 0x81))), throwsFormatException);
  });
}
