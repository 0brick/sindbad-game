import 'package:flutter_test/flutter_test.dart';
import 'package:sindbad/world/dice_physics.dart';
import 'package:vector_math/vector_math.dart' as vm;

void main() {
  const radius = 3.0;

  test('jeder Wurf bleibt in der Schale und kommt flach zur Ruhe', () {
    final seen = <int, int>{};
    for (var seed = 0; seed < 300; seed++) {
      final t = DiceThrow.random(seed, radius);
      for (final pose in t.poses) {
        expect(pose.at.y, greaterThan(.35), reason: 'Wurf $seed fällt durch den Boden');
        expect(vm.Vector2(pose.at.x, pose.at.z).length, lessThan(radius + .3), reason: 'Wurf $seed verlässt die Schale');
      }
      expect(faces.values.any((f) => turned(t.poses.last.turn, f).y > .999), isTrue, reason: 'Wurf $seed liegt nicht flach');
      expect(t.seconds, inInclusiveRange(.6, 5.5), reason: 'Wurf $seed');
      expect(t.hits, isNotEmpty);
      seen[t.up] = (seen[t.up] ?? 0) + 1;
    }
    expect(seen.keys, hasLength(6));
  });

  test('die Zahl des Servers liegt oben, egal wie der Würfel fällt', () {
    for (var seed = 0; seed < 40; seed++) {
      final t = DiceThrow.random(seed, radius);
      for (var wanted = 1; wanted <= 6; wanted++) {
        expect(faceUp(t.poses.last.turn * swapFaces(t.up, wanted)), wanted);
      }
    }
  });

  test('auch ein harter Wurf mit der Hand bleibt in der Schale', () {
    for (final speed in [2.0, 14.0, 26.0]) {
      final t = DiceThrow.run(from: vm.Vector3(1, 3, 2), velocity: vm.Vector3(speed * .4, -2, -speed), turn: vm.Quaternion.identity(), spin: vm.Vector3(-speed, 3, speed * .5), radius: radius);
      expect(t.poses.every((p) => vm.Vector2(p.at.x, p.at.z).length < radius + .45 && p.at.y > .3), isTrue, reason: 'Tempo $speed');
    }
  });
}
