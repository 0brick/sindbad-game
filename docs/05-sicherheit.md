# Sicherheit und Datenschutz

## Wogegen wir schützen

| Bedrohung | Schutz |
|---|---|
| Schummeln über die Entwicklerwerkzeuge | Der Server würfelt, prüft jede Aktion und verschickt keine fremden Handkarten |
| Einladungscodes erraten | Großer Coderaum und begrenzte Versuche |
| Passwörter erraten | Mindestlänge und begrenzte Versuche |
| Zugriff auf fremde Partien | Der Platz folgt allein aus dem Zugangs-Token, nie aus einer anderen Angabe der App |
| Partie durch Nichtstun blockieren | Zeitlimit je Partie, Hin und Her im Hafen verlängert es nicht, höchstens drei Tauschangebote je Besuch; die Spielleitung kann Plätze freigeben und Spieler entfernen |
| Server mit Anfragen fluten | Grenzen je IP, Nachricht und Verbindung, siehe unten |
| Entfernte Spieler machen weiter | Zugang und Verbindung enden sofort |
| Fremde Webseiten lösen Aktionen aus | Dashboard: `SameSite=Strict` und Prüfung des `Origin`. Spieler: Kein Cookie, die App nennt ihr Token bei jeder Verbindung selbst, eine fremde Seite kennt es nicht |

## Anmeldung im Backend

- Es gibt genau ein Konto, Name und Passwort stehen in `backend/.env`. Die Datei ist von Git und vom Image ausgeschlossen und sollte nur für ihren Besitzer lesbar sein (`chmod 600`).
- Das Passwort hat mindestens 12 Zeichen, sonst startet der Server nicht. Es liegt dort im Klartext, eine langsame Prüfsumme brächte deshalb nichts. Gegen Raten schützt die Versuchsgrenze.
- Nach der Anmeldung entsteht ein zufälliges Token mit 256 Bit. Der Server merkt sich nur dessen SHA-256-Wert im Arbeitsspeicher. Ein Neustart, etwa nach einem Passwortwechsel, beendet alle Anmeldungen.
- Cookie: `HttpOnly`, `SameSite=Strict`, gültig 12 Stunden, bei einer `https://`-Adresse zusätzlich `Secure` und Präfix `__Host-`. Ohne HTTPS gehen Passwort und Cookies lesbar durchs Netz, das ist nur zum Testen gedacht. Abmelden löscht das Token serverseitig.
- Falscher Name und falsches Passwort ergeben dieselbe Meldung und brauchen gleich lange.

## Einladungscode

- 8 Stellen aus 31 Zeichen: Großbuchstaben und Ziffern ohne `0`, `O`, `1`, `I`, `L`. Angezeigt als `K7MP-4XQT`, Kleinbuchstaben und Bindestrich werden bei der Eingabe toleriert.
- Das ergibt rund 850 Milliarden Möglichkeiten. Acht reine Ziffern hätten 100 Millionen, das ginge mit Versuchsgrenze ebenfalls, ist aber ohne Vorteil.
- Erzeugt mit `crypto.randomInt`, nie mit `Math.random`.
- Ungültige, abgelaufene und volle Partien ergeben beim Beitritt dieselbe Meldung.
- Der Code endet mit der Partie und ist jederzeit erneuerbar. Er steht im Klartext in der Datenbank, weil die Spielleitung ihn erneut ansehen können muss.
- Mit dem Code kann man auch zuschauen, selbst wenn alle Plätze besetzt sind. Zu sehen sind Namen, Karte, Besitz und die Anzahl der Handkarten, nie die Handkarten selbst. Wer das beenden will, erneuert den Code: Alle Zuschauer fliegen sofort raus, die Spieler bleiben.
- Der Code ist **kein** Ausweis für einen bestimmten Platz. Dafür bekommt jeder Spieler ein eigenes Token mit 256 Bit, gültig bis zum Ende der Partie. Der Server speichert nur dessen SHA-256-Wert.

## Zugang der Spieler

Früher lag der Zugang in einem `HttpOnly`-Cookie. Das geht nicht mehr, seit die App sich aus einer Serverliste mit beliebigen Servern verbindet und auch als Programm ohne Browser läuft.

- Die App speichert den Zugang auf dem Gerät. In der Webfassung liegt er im `localStorage`: Schadcode auf derselben Seite könnte ihn lesen. Dagegen hilft die Content-Security-Policy, die nur eigene Skripte zulässt. Der mögliche Schaden bleibt auf einen Platz in einer Partie begrenzt.
- Ohne `https://` gehen Zugang und Spielzüge lesbar durchs Netz. Die App kennzeichnet solche Server als unverschlüsselt. Fürs Heimnetz ist das vertretbar, fürs Internet nicht.
- Eine über `https://` geladene Webfassung darf keine unverschlüsselten Server ansprechen, das verbietet der Browser. Dafür braucht es die installierte App oder einen Server mit Zertifikat.

## Grenzen

| Stelle | Startwert |
|---|---|
| Anmeldung | 5 Fehlversuche je 15 Minuten und IP |
| Code prüfen, beitreten und zuschauen | 10 Fehlversuche je 15 Minuten und IP |
| Anfragen unter `/api/` | 300 je Minute und IP |
| WebSocket-Nachricht | höchstens 4 KB, 10 je Sekunde, sonst wird getrennt |
| Verbindungen | 3 je Platz, die älteste weicht; 10 Zuschauer je Partie, weitere werden abgewiesen |
| Name und Titel | 1–20 und 1–60 Zeichen, reine Textausgabe |

Die IP stammt nur dann aus dem Proxy-Header, wenn `PUBLIC_URL` mit `https://` beginnt und der direkte Absender aus einem privaten Netz kommt. Es zählt nur der letzte Eintrag. Der eigene Proxy muss `X-Forwarded-For` deshalb setzen, sonst teilen sich alle Spieler eine Grenze.

## Antworten und Inhalte

- Strikte Content-Security-Policy ohne fremde Quellen. Schriften, Bilder und Töne liegen auf dem eigenen Server. Die Seiten des Spiels dürfen zusätzlich WebAssembly ausführen, das braucht Flutter, und Verbindungen zu fremden Servern öffnen, das braucht die Serverliste.
- Unbekannte Felder und Aktionen werden abgelehnt, Fehler verraten keine internen Einzelheiten.
- `noindex` und `robots.txt` halten Suchmaschinen fern. Das ist kein Zugriffsschutz: Die Startseite kann jeder mit der Adresse öffnen.

## Datenschutz

| Daten | Zweck | Löschung |
|---|---|---|
| Frei gewählter Spielername | Anzeige in der Partie | mit der Partie |
| Name und Passwort der Spielleitung | Anmeldung | mit der `.env` |
| IP-Adresse | Versuchsgrenze, nur im Arbeitsspeicher | nach 15 Minuten |
| Spielstand und Journal | Fortsetzen, Logbuch | 30 Tage nach Ende, 90 Tage nach letzter Aktivität |

- Keine E-Mail-Adressen, kein Tracking, keine Weitergabe
- Einziger Drittanbieter im Spiel: Die Android-App fragt beim Start GitHub nach Updates, GitHub sieht dabei die IP-Adresse. Die Webfassung liegt ebenfalls bei GitHub (Pages).
- Die Server-Logs enthalten keine IP-Adressen. Logs des Reverse-Proxys sind gesondert einzustellen.
- Speicherort: `[[PLATZHALTER: Server und Domain für den Betrieb – Projektinhaber]]`
- Rechtsgrundlage: `[[PLATZHALTER: privat unter Freunden oder im Namen einer Organisation betrieben? – Projektinhaber]]`. Rein private Nutzung kann unter die Haushaltsausnahme der DSGVO fallen (Art. 2 Abs. 2 lit. c). Bei einer Organisation braucht es Rechtsgrundlage und Datenschutzhinweis.
