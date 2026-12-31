import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:sindbad/app.dart';
import 'package:sindbad/net/servers.dart';
import 'package:sindbad/net/updates.dart';
import 'package:sindbad/settings.dart';
import 'package:sindbad/ui/dialogs.dart';

void main() {
  final binding = TestWidgetsFlutterBinding.ensureInitialized();
  final apk = List.generate(5000, (i) => i % 251);
  late Directory folder;
  final installs = <String>[], asked = <Uri>[];
  String? refusal;

  String release(String tag, {int? size, String file = 'sindbad-android.apk'}) => jsonEncode({
    'tag_name': tag,
    'assets': [
      {'name': 'sindbad-linux-x64.tar.gz', 'browser_download_url': 'https://github.com/x.tar.gz', 'size': 1},
      {'name': file, 'browser_download_url': 'https://github.com/x.apk', 'size': size ?? apk.length},
    ],
  });

  Future<Updates> open(String answer, {int status = 200, FutureOr<http.StreamedResponse> Function()? download}) async => Updates(
    await SharedPreferences.getInstance(),
    folder: folder,
    client: MockClient.streaming((r, _) async {
      asked.add(r.url);
      if (r.url == Updates.latest) return http.StreamedResponse(Stream.value(utf8.encode(answer)), status);
      return download == null ? http.StreamedResponse(Stream.fromIterable([apk.sublist(0, 2000), apk.sublist(2000)]), 200) : await download();
    }),
  );

  setUp(() {
    SharedPreferences.setMockInitialValues({});
    folder = Directory.systemTemp.createTempSync('sindbad-update');
    installs.clear();
    asked.clear();
    refusal = null;
    binding.defaultBinaryMessenger.setMockMethodCallHandler(Updates.channel, (call) async {
      if (call.method == 'version') return '1.2.0';
      installs.add(call.arguments as String);
      if (refusal case final code?) throw PlatformException(code: code);
      return null;
    });
  });
  tearDown(() => folder.deleteSync(recursive: true));

  test('nur höhere Versionen gelten als neu', () {
    for (final (a, b, yes) in const [('v1.2.1', '1.2.0', true), ('1.10.0', '1.9.9', true), ('2.0.0', '1.9.9', true), ('v1.2.0', '1.2.0', false), ('1.1.9', '1.2.0', false), ('1.3', '1.2.0', false), ('1.3.0', '', false), ('1.3.0-beta', '1.2.0', false)]) {
      expect(Update.newer(a, b), yes, reason: '$a nach $b');
    }
  });

  test('ein verschobenes Update meldet sich erst mit der nächsten Fassung wieder', () async {
    final u = await open(release('v1.3.0'));
    expect(await u.check(), isTrue);
    await u.postpone();
    final again = await open(release('v1.3.0'));
    expect(await again.check(), isFalse);
    expect(again.found!.version, '1.3.0', reason: 'in den Einstellungen bleibt es erreichbar');
    expect(await (await open(release('v1.3.1'))).check(), isTrue);
  });

  test('ohne passendes Release gibt es kein Angebot und keinen Absturz', () async {
    for (final (answer, status) in [(release('v1.2.0'), 200), (release('v1.1.0'), 200), (release('v1.3.0', file: 'sindbad.zip'), 200), ('{"message":"Not Found"}', 404), ('<html>', 200), ('[]', 200)]) {
      final u = await open(answer, status: status);
      expect((await u.check(), u.found), (false, null), reason: answer);
    }
  });

  test('lädt die APK, übergibt sie Android und lädt sie nicht zweimal', () async {
    final u = await open(release('v1.3.0')), seen = <double>[];
    u.addListener(() => seen.add(u.progress));
    await u.check();
    await u.load();
    expect((u.step, u.failure), (UpdateStep.ready, null));
    expect(File(installs.single).readAsBytesSync(), apk);
    expect(seen, contains(.4));
    asked.clear();
    final later = await open(release('v1.3.0'));
    await later.check();
    await later.load();
    expect(asked, [Updates.latest]);
    expect(installs, hasLength(2));
  });

  test('ein abgebrochener Download wird nie installiert und lässt sich wiederholen', () async {
    var broken = true;
    final u = await open(release('v1.3.0'), download: () => http.StreamedResponse(Stream.value(broken ? apk.sublist(0, 100) : apk), 200));
    await u.check();
    await u.load();
    expect(u.step, UpdateStep.offered);
    expect(installs, isEmpty);
    expect(u.failure, contains('nicht laden'));
    broken = false;
    await u.load();
    expect((u.step, u.failure, installs.length), (UpdateStep.ready, null, 1));
  });

  test('lehnt Android ab, steht der Grund da; wer selbst abbricht, sieht keinen Fehler', () async {
    final u = await open(release('v1.3.0'));
    await u.check();
    refusal = 'signatur';
    await u.load();
    expect(u.step, UpdateStep.ready);
    expect(u.failure, contains('Deinstalliere'));
    refusal = 'abgebrochen';
    await u.install();
    expect(u.failure, isNull);
  });

  Future<AppState> start(WidgetTester tester, Updates updates, {Size size = const Size(740, 360), double text = 1}) async {
    tester.view
      ..physicalSize = size
      ..devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    final prefs = await SharedPreferences.getInstance(), app = AppState(Settings(prefs), Servers(prefs), updates);
    await tester.pumpWidget(App(state: app, child: MaterialApp(builder: (_, child) => MediaQuery(data: MediaQueryData(size: size, textScaler: TextScaler.linear(text)), child: child!), home: const Scaffold())));
    return app;
  }

  testWidgets('Tafel: „Später“ und Schließen verschieben, die Einstellungen bieten das Update weiter an', (tester) async {
    final u = (await tester.runAsync(() => open(release('v1.3.0'))))!;
    await tester.runAsync(u.check);
    // Kleines Handy mit großer Schrift
    await start(tester, u, size: const Size(568, 320), text: 1.4);
    unawaited(showUpdate(tester.element(find.byType(Scaffold).first)));
    await tester.pumpAndSettle();
    expect(find.textContaining('Sindbad 1.3.0 ist da, du spielst mit 1.2.0'), findsOneWidget);
    await tester.ensureVisible(find.text('Später'));
    await tester.tap(find.text('Später'));
    await tester.pumpAndSettle();
    expect(await tester.runAsync(u.check), isFalse);

    showSettings(tester.element(find.byType(Scaffold).first));
    await tester.pumpAndSettle();
    await tester.ensureVisible(find.text('Update auf 1.3.0'));
    await tester.tap(find.text('Update auf 1.3.0'));
    await tester.pumpAndSettle();
    expect(find.text('Herunterladen'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('Tafel: zeigt den Fortschritt und danach „Installieren“', (tester) async {
    final u = (await tester.runAsync(() => open(release('v1.3.0'))))!;
    await tester.runAsync(u.check);
    await start(tester, u);
    unawaited(showUpdate(tester.element(find.byType(Scaffold).first)));
    await tester.pumpAndSettle();
    u
      ..step = UpdateStep.loading
      ..progress = .42;
    // ignore: invalid_use_of_protected_member, invalid_use_of_visible_for_testing_member
    u.notifyListeners();
    await tester.pump();
    expect(find.text('42 %'), findsOneWidget);
    expect(find.text('Herunterladen'), findsNothing);
    u.step = UpdateStep.offered;
    refusal = 'signatur';
    await tester.runAsync(u.load);
    await tester.pump();
    expect(find.text('Installieren'), findsOneWidget);
    expect(find.textContaining('Deinstalliere'), findsOneWidget);
  });
}
