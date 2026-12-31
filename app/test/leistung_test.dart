import 'dart:convert';
import 'dart:io';
import 'dart:ui' show Offset, Size;

import 'package:flutter_scene/scene.dart' show Mesh, Node;
import 'package:flutter_test/flutter_test.dart';
import 'package:sindbad/world/models.dart';
import 'package:sindbad/world/rig.dart';
import 'package:sindbad/world/stage.dart';

void main() {
  test('dichte Bildschirme zeichnen die Welt mit weniger Bildpunkten, einfache in voller Auflösung', () {
    const phone = Size(412, 850), small = Size(1280, 720);
    final d = Stage.density(Quality.medium, phone, 2.6);
    expect(d, lessThan(2.6));
    expect(phone.width * phone.height * d * d, closeTo(1.6e6, 1));
    expect(Stage.density(Quality.medium, small, 1), 1);
    expect(Stage.density(Quality.low, phone, 2.6), lessThan(d));
    expect(Stage.density(Quality.high, phone, 2.6), 2.6);
  });

  test('das Netz ist nie gröber als nötig und springt an der Grenze nicht', () {
    const steps = [12000, 2400, 500];
    expect(Detail.pick(steps, 9000, 0), 0);
    expect(Detail.pick(steps, 1000, 0), 1);
    expect(Detail.pick(steps, 100, 0), 2);
    // Knapp an der Grenze bleibt es bei dem, was gerade zu sehen ist
    expect(Detail.pick(steps, 2400, 0), 0);
    expect(Detail.pick(steps, 2400, 1), 1);
    expect(Detail.pick(steps, 3000, 1), 0);
  });

  test('ein Netz gehört zu dem Modell, unter dem es hängt', () {
    final body = Node(), truhe = Node()..add(Node()..add(body)), taube = Node();
    final detail = Detail(body, const <Mesh>[], const [], 1);
    expect((detail.under(truhe), detail.under(body), detail.under(taube)), (true, true, false));
  });

  test('die Kamera meldet Bewegung, bis sie sichtbar steht', () {
    final rig = Rig()..flyTo(const Offset(5, 3), distance: 20, seconds: 1);
    expect(rig.moving, isTrue);
    void run(double seconds) {
      for (var t = 0.0; t < seconds; t += 1 / 60) {
        rig.update(1 / 60);
      }
    }

    run(.5);
    expect(rig.moving, isTrue);
    run(1);
    expect(rig.moving, isFalse);
    rig.pan(const Offset(2, 0));
    expect(rig.moving, isTrue);
    run(1);
    expect(rig.moving, isFalse);
    rig.shake = 1;
    expect(rig.moving, isTrue);
    run(1);
    expect(rig.moving, isFalse);
  });

  test('zu jeder gröberen Fassung gibt es die Datei', () {
    final steps = jsonDecode(File('assets/modelle/stufen.json').readAsStringSync()) as Map<String, dynamic>;
    expect(steps, isNotEmpty);
    for (final MapEntry(:key, :value) in steps.entries) {
      final n = (value as List).skip(1).cast<int>().toList();
      expect(n, hasLength(greaterThan(1)), reason: key);
      for (var i = 1; i < n.length; i++) {
        expect(n[i], lessThan(n[i - 1]), reason: key);
      }
      for (final file in [key, '$key-fern', if (n.length > 2) '$key-mittel']) {
        expect(File('assets/modelle/$file.glb').existsSync(), isTrue, reason: file);
      }
    }
  });
}
