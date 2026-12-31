import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:material_ui/material_ui.dart';

import 'app.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  LicenseRegistry.addLicense(() async* {
    for (final (name, file) in const [('Alegreya Sans', 'AlegreyaSans'), ('Aref Ruqaa', 'ArefRuqaa')]) {
      yield LicenseEntryWithLineBreaks([name], await rootBundle.loadString('assets/schriften/$file-OFL.txt'));
    }
  });
  // Quer ist die Höhe knapp, da stören Uhrzeit und Navigationsleiste
  if (!kIsWeb && const [TargetPlatform.android, TargetPlatform.iOS].contains(defaultTargetPlatform)) await SystemChrome.setEnabledSystemUIMode(SystemUiMode.immersiveSticky);
  runApp(SindbadApp(await AppState.open()));
}
