# Sindbad

Digitale Mehrspieler-Fassung des Brettspiels *Sindbad* (E. Duchatel, J. P. Postel, J. H. Vanaise; Flying Turtle Games, 1990) für 2 bis 5 Spieler. Spaßprojekt. Die Webfassung steht unter [sindbad.servergedoens.de](https://sindbad.servergedoens.de), die Fassungen für Windows, Linux und Android hängen an den Releases.

**Stand:** Das Backend mit Regel-Engine, API und Dashboard ist fertig, siehe [backend/README.md](backend/README.md). Die Spieloberfläche ist eine Flutter-App für Web, Linux, Windows, Android und iOS, siehe [docs/10-app.md](docs/10-app.md). Konzept: [docs/README.md](docs/README.md)

```bash
cd app && fvm flutter build web --release --wasm --no-web-resources-cdn && cd ..
cd backend
cp .env.example .env          # Passwort eintragen
docker compose up -d --build  # Spiel: http://localhost:8080, Dashboard: http://localhost:8080/admin
```

Ohne den ersten Schritt läuft der Server auch, dann aber nur mit Dashboard. Die installierte App verbindet sich mit jedem erreichbaren Server über dessen Adresse.
