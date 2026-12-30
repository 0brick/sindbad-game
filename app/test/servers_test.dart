import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:sindbad/net/servers.dart';

void main() {
  final asked = <String>[];
  Future<Servers> open(Map<String, http.Response Function(http.Request)> web) async => Servers(
    await SharedPreferences.getInstance(),
    client: MockClient((r) async {
      asked.add('${r.url}');
      final answer = web['${r.url.scheme}://${r.url.authority}'];
      if (answer == null) throw http.ClientException('zu');
      return answer(r);
    }),
  );
  http.Response server(http.Request _) => http.Response('{"game":"sindbad","protocol":1}', 200);

  setUp(() {
    asked.clear();
    SharedPreferences.setMockInitialValues({});
  });

  test('gemerkte Server überstehen einen Neustart', () async {
    final a = await open({'http://10.0.0.2:8080': server});
    await a.ping(await a.add('Zuhause', '10.0.0.2'));
    await a.keep(SavedSeat(base: Uri.parse('http://10.0.0.2:8080'), token: 't', title: 'Runde', name: 'Mara', color: 'rot'));
    final b = await open({});
    expect(b.entries.single.name, 'Zuhause');
    expect('${b.entries.single.resolved}', 'http://10.0.0.2:8080');
    expect(b.seats.single.token, 't');
  });

  test('eine beschädigte Liste verhindert den Start nicht', () async {
    SharedPreferences.setMockInitialValues({'servers': '[{"name":3},{"name":"x","address":"ftp://x"},', 'seats': 'nein'});
    final s = await open({});
    expect(s.entries, isEmpty);
    expect(s.seats, isEmpty);
  });

  test('wer verschlüsselt bekannt ist, wird nie unverschlüsselt angesprochen', () async {
    final s = await open({'https://example.org': server});
    final e = await s.add('', 'example.org');
    expect((await s.ping(e)).encrypted, isTrue);
    asked.clear();
    final later = await open({'http://example.org': server, 'http://example.org:8080': server});
    expect((await later.ping(later.entries.single)).reach, Reach.offline);
    expect(asked, everyElement(startsWith('https://')));
  });

  test('fremde und veraltete Server werden erkannt', () async {
    final s = await open({'http://10.0.0.3:1': (_) => http.Response('<html>', 200), 'http://10.0.0.4:1': (_) => http.Response('{"game":"sindbad","protocol":2}', 200), 'http://10.0.0.5:1': (_) => http.Response('x' * 70000, 200)});
    expect((await s.probe(Uri.parse('http://10.0.0.3:1'))).reach, Reach.foreign);
    expect((await s.probe(Uri.parse('http://10.0.0.4:1'))).reach, Reach.outdated);
    expect((await s.probe(Uri.parse('http://10.0.0.5:1'))).reach, Reach.foreign);
  });

  test('Beitreten merkt sich den Platz und meldet Fehler verständlich', () async {
    var full = false;
    final s = await open({'http://10.0.0.2:8080': (r) {
      if (full) return http.Response('{"error":"name_taken"}', 409);
      expect(jsonDecode(r.body), {'code': 'ABCD1234', 'name': 'Mara', 'color': 'blau'});
      return http.Response('{"token":"geheim","seat":1}', 201);
    }});
    final base = Uri.parse('http://10.0.0.2:8080');
    expect((await s.join(base, 'ABCD1234', title: 'Runde', name: 'Mara', color: 'blau')).token, 'geheim');
    expect(s.seats, hasLength(1));
    full = true;
    await expectLater(s.join(base, 'ABCD1234', title: 'Runde', name: 'Mara', color: 'blau'), throwsA(isA<ApiFailure>().having((e) => failureText(e.code), 'Text', contains('anderen Namen'))));
  });
}
