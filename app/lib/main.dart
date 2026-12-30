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
  runApp(SindbadApp(await AppState.open()));
}
