import 'package:flutter_test/flutter_test.dart';
import 'package:sindbad/net/address.dart';

List<String> tries(String s) => [for (final u in ServerAddress.parse(s)!.candidates()) '$u'];

void main() {
  test('IP und Heimnetz: erst der übliche Port ohne Verschlüsselung', () {
    expect(tries('192.168.1.5'), ['http://192.168.1.5:8080', 'http://192.168.1.5', 'https://192.168.1.5']);
    expect(tries('spielkiste').first, 'http://spielkiste:8080');
    expect(tries('192.168.1.5:9000'), ['http://192.168.1.5:9000', 'https://192.168.1.5:9000']);
    expect(tries('::1').first, 'http://[::1]:8080');
    expect(tries('[fd00::2]:81').first, 'http://[fd00::2]:81');
  });

  test('Domain: erst verschlüsselt', () {
    expect(tries('Sindbad.Example.org').first, 'https://sindbad.example.org');
    expect(tries('example.org:444').first, 'https://example.org:444');
    expect(tries('example.org/spiele/').first, 'https://example.org/spiele');
  });

  test('ein genanntes Protokoll gilt', () {
    expect(tries('https://example.org'), ['https://example.org']);
    expect(tries('http://10.0.0.2:8080'), ['http://10.0.0.2:8080']);
    expect(tries('http://example.org:80'), ['http://example.org']);
  });

  test('Unsinn wird abgelehnt', () {
    for (final bad in ['', '  ', 'ftp://example.org', 'javascript:alert(1)', 'user:pass@example.org', 'exa mple.org', '256.1.1.1', '1.2.3', 'example.org?x=1', 'example.org#x', 'example.org:99999', 'example.org:0', '-a.org', 'a..b', 'http://', '${'a' * 260}.org']) {
      expect(ServerAddress.parse(bad), isNull, reason: bad);
    }
  });

  test('die Schreibweise bleibt erhalten', () {
    for (final s in ['192.168.1.5:9000', 'https://example.org', 'example.org/a', '[::1]:81']) {
      expect('${ServerAddress.parse(s)}', s);
    }
  });
}
