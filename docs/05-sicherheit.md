# Sicherheit und Datenschutz

## Wogegen wir schützen

| Bedrohung | Schutz |
|---|---|
| Schummeln über die Entwicklerwerkzeuge | Der Server würfelt, prüft jede Aktion und verschickt keine fremden Handkarten |
| Einladungscodes erraten | Großer Coderaum und begrenzte Versuche |
| Passwörter erraten | Langsame Prüfsumme und begrenzte Versuche |
| Zugriff auf fremde Partien | Prüfung des Eigentümers bei jedem Aufruf, nicht nur der Anmeldung |
| Fremde Webseiten lösen Aktionen aus | `SameSite=Strict` und Prüfung des `Origin`, auch beim WebSocket |

## Anmeldung im Backend

- Konten legt nur ein Kommando auf dem Server an. Es gibt keine offene Registrierung und kein „Passwort vergessen“, ein neues Passwort setzt dasselbe Kommando.
- Passwörter: mindestens 12 Zeichen, gespeichert mit `scrypt` aus `node:crypto` (N = 2^17, r = 8, p = 1, eigenes Salt). Nodes Speichergrenze `maxmem` muss dafür erhöht werden.
- Nach der Anmeldung entsteht ein zufälliges Token mit 256 Bit. Die Datenbank kennt nur dessen SHA-256-Wert.
- Cookie: `HttpOnly`, `Secure`, `SameSite=Strict`, Präfix `__Host-`, gültig 12 Stunden. Abmelden löscht das Token serverseitig.
- Falscher Name und falsches Passwort ergeben dieselbe Meldung und brauchen gleich lange.

## Einladungscode

- 8 Stellen aus 31 Zeichen: Großbuchstaben und Ziffern ohne `0`, `O`, `1`, `I`, `L`. Angezeigt als `K7MP-4XQT`, Kleinbuchstaben und Bindestrich werden bei der Eingabe toleriert.
- Das ergibt rund 850 Milliarden Möglichkeiten. Acht reine Ziffern hätten 100 Millionen, das ginge mit Versuchsgrenze ebenfalls, ist aber ohne Vorteil.
- Erzeugt mit `crypto.randomInt`, nie mit `Math.random`.
- Ungültige, abgelaufene und volle Partien ergeben beim Beitritt dieselbe Meldung.
- Der Code endet mit der Partie und ist jederzeit erneuerbar. Er steht im Klartext in der Datenbank, weil die Spielleitung ihn erneut ansehen können muss.
- Der Code ist **kein** Ausweis für einen bestimmten Platz. Dafür bekommt jeder Spieler ein eigenes Token als Cookie, mit denselben Eigenschaften wie oben und gültig bis zum Ende der Partie.

## Grenzen

| Stelle | Startwert |
|---|---|
| Anmeldung | 5 Fehlversuche je 15 Minuten und IP |
| Code prüfen und beitreten | 10 Fehlversuche je 15 Minuten und IP |
| WebSocket-Nachricht | höchstens 4 KB, 10 je Sekunde |
| Name und Titel | 1–20 und 1–60 Zeichen, reine Textausgabe |

Die IP stammt nur dann aus dem Proxy-Header, wenn der Proxy als vertrauenswürdig eingetragen ist. Sonst ließe sich die Grenze umgehen, oder alle Spieler teilten sich eine.

## Antworten und Inhalte

- Strikte Content-Security-Policy ohne fremde Quellen. Schriften, Bilder und Töne liegen auf dem eigenen Server.
- Unbekannte Felder und Aktionen werden abgelehnt, Fehler verraten keine internen Einzelheiten.
- `noindex` und `robots.txt` halten Suchmaschinen fern. Das ist kein Zugriffsschutz: Die Startseite kann jeder mit der Adresse öffnen.

## Datenschutz

| Daten | Zweck | Löschung |
|---|---|---|
| Frei gewählter Spielername | Anzeige in der Partie | mit der Partie |
| Name und Passwort-Prüfsumme der Spielleitung | Anmeldung | mit dem Konto |
| IP-Adresse | Versuchsgrenze, nur im Arbeitsspeicher | nach 15 Minuten |
| Spielstand und Journal | Fortsetzen, Logbuch | 30 Tage nach Ende, 90 Tage nach letzter Aktivität |

- Keine E-Mail-Adressen, kein Tracking, keine Drittanbieter, keine Weitergabe
- Die Server-Logs enthalten keine IP-Adressen. Logs des Reverse-Proxys sind gesondert einzustellen.
- Speicherort: `[[PLATZHALTER: Server und Domain für den Betrieb – Projektinhaber]]`
- Rechtsgrundlage: `[[PLATZHALTER: privat unter Freunden oder im Namen einer Organisation betrieben? – Projektinhaber]]`. Rein private Nutzung kann unter die Haushaltsausnahme der DSGVO fallen (Art. 2 Abs. 2 lit. c). Bei einer Organisation braucht es Rechtsgrundlage und Datenschutzhinweis.
