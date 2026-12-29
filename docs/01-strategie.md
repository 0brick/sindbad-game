# Strategie

## Ziel

Eine Gruppe spielt eine komplette Partie Sindbad über das Internet, ohne Brett, ohne Regelheft und ohne dass jemand Karten oder Geld verwaltet.

**Version 1 ist fertig, wenn** fünf Personen auf fünf Geräten eine Partie bis zum Sieg spielen, dabei mindestens eine Verbindung abbricht und wiederkehrt, und kein Regelstreit offenbleibt, den die Anwendung nicht selbst entscheidet.

## Was das Original ausmacht

| Kern | Bedeutung für die digitale Fassung |
|---|---|
| Rundreise Basra → unerforschte Welt → bekannte Welt → Basra | Bleibt unverändert. |
| Grüne Karten sind zugleich Bewegung, Waffe und Erzählung für kostenlose Waren | Das ist die eigentliche Entscheidungstiefe. Die Oberfläche muss vor dem Ausspielen zeigen, wofür eine Karte sonst taugt. |
| Risiko: früh wagen, später absichern | Chancen eines Wurfs offen anzeigen, zum Beispiel „1: Tod, 4–6: 12 Elfenbein“. |
| Raub zwischen Spielern kurz vor dem Ziel | Der Zweikampf braucht eine eigene, spannende Ansicht. |

## Was wir gegenüber dem Original verbessern

Die Rezensionen nennen dieselben Schwächen. Sie lassen sich digital lösen, ohne Regeln zu ändern:

| Schwäche | Lösung |
|---|---|
| Kartensymbole sind schwer zu entziffern | Klartext neben den Symbolen, mit den konkreten Folgen |
| Anleitung unübersichtlich | Es werden nur erlaubte Aktionen angeboten |
| Viel Kleinkram bei Waren und Geld | Der Server rechnet und verbucht |
| Langsamer Start, Wartezeit bei fünf Spielern | Animationen überspringbar, Zwangsschritte laufen ohne Klick |

**Was wir nicht lösen:** Sindbad bleibt ein glückslastiges Familienspiel mit Würfelbewegung. Wer das ändern will, baut ein anderes Spiel. Ob der langsame Start stört, entscheiden Probepartien und nicht dieses Konzept.

## Umfang

**Version 1**

- Backend mit Anmeldung: Partien erstellen, Code anzeigen, Partie beobachten und beenden
- Beitritt per Code, Wartebereich, vollständige Partie nach Originalregeln
- Beide Varianten der Anleitung (S. 16), je Partie einschaltbar
- Wiedereinstieg nach Verbindungsabbruch oder Serverneustart

**Nicht in Version 1**

| Weggelassen | Grund |
|---|---|
| Computergegner | Großer Aufwand, für eine feste Runde nicht nötig |
| Spielerkonten, Ranglisten, Statistik | Der Einladungscode reicht |
| Chat, Sprache | Die Gruppe hat dafür bereits Werkzeuge |
| Zugzeitlimit | Unter Bekannten unnötig, die Spielleitung kann eingreifen |
| Zuschauer | Niemand hat danach gefragt |
| App-Store-Fassung, Offline-Modus | Der Browser reicht |

## Leitlinien

1. **Originalregel vor eigener Idee.** Abweichungen stehen mit Begründung in [02-spielregeln.md](02-spielregeln.md).
2. **Der Server entscheidet.** Der Browser zeigt an und schickt Wünsche.
3. **Ein Dienst, eine Datenbankdatei.** Für wenige gleichzeitige Partien wären Microservices, Redis oder Kubernetes reiner Mehraufwand.
4. **Erst Regeln, dann Optik.** Die Regel-Engine wird vollständig getestet, bevor Grafik entsteht.

## Risiken

| Risiko | Folge | Gegenmaßnahme |
|---|---|---|
| Spielplan und Kartenverteilung fehlen | Spielbalance weicht vom Original ab | Als Datendateien ablegen, Ersatzdaten nutzen, später austauschen |
| Grafik wird unterschätzt: 90 Karten, Karte, vier Ungeheuer | Das Spiel funktioniert, sieht aber unfertig aus | Eigenes Grafikkonzept, Motive je Kartentyp statt je Karte |
| Jemand verlässt die laufende Partie | Alle warten | Spielleitung kann den Platz freigeben oder die Person entfernen |
| Regellücken fallen erst am Tisch auf | Streit, Umbau | Auslegungen sind vorab entschieden und getestet |
| Wort „nicht veröffentlicht“ und Server im Internet | Originalmaterial wäre abrufbar | `docs/original/` kommt nie in das Server-Image, Suchmaschinen werden ausgeschlossen |
