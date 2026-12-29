# Sindbad

Digitale Mehrspieler-Fassung des Brettspiels *Sindbad* (E. Duchatel, J. P. Postel, J. H. Vanaise; Flying Turtle Games, 1990) für 2 bis 5 Spieler. Internes Spaßprojekt, keine Veröffentlichung.

**Stand:** Das Backend mit Regel-Engine, API und Dashboard ist fertig, siehe [backend/README.md](backend/README.md). Die Spieloberfläche fehlt noch. Konzept: [docs/README.md](docs/README.md)

```bash
cd backend
cp .env.example .env    # Passwort eintragen
docker compose up -d    # Dashboard: http://localhost:8080
```
