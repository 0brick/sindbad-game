# Backend

Regel-Engine, API und Dashboard von Sindbad. Der Server würfelt, prüft jede Aktion und speichert jeden Schritt; ein Browser kann nur Wünsche schicken.

## Starten

```bash
cp .env.example .env     # ADMIN_PASSWORD eintragen, mindestens 12 Zeichen
chmod 600 .env
docker compose up -d
```

Dashboard: `http://localhost:8080`. Partie erstellen, Code weitergeben, ab zwei Spielern starten. Gespielt wird unter `http://localhost:8080` oder mit der installierten [App](../docs/10-app.md). Für einen Fernseher im Raum zeigt `http://localhost:8080/viewgame` mit demselben Code Karte und alle Spieler. Die Webfassung muss vor dem Bauen des Images in `app/build/web` liegen, sonst liefert der Server nur das Dashboard aus.

| Betrieb | `COMPOSE_PROFILES` | `PUBLIC_URL` | `BIND_ADDRESS` |
|---|---|---|---|
| Lokal testen | leer | `http://localhost:8080` | `127.0.0.1` |
| Eigener Reverse-Proxy auf demselben Rechner | leer | `https://<Domain>` | `127.0.0.1` |
| Eingebauter Proxy, Zertifikat automatisch | `proxy` | `https://<Domain>` | `127.0.0.1` |
| Heimnetz ohne Verschlüsselung | leer | `http://<IP des Rechners>:8080` | `0.0.0.0` |

- `PUBLIC_URL` muss genau die Adresse sein, die im Browser steht. Andere Herkünfte lehnt der Server mit `origin` ab.
- Ein eigener Proxy muss WebSockets durchleiten und `X-Forwarded-For` setzen.
- Beim Wechsel zurück zu „ohne Proxy“ den alten Container entfernen: `docker compose --profile proxy down`, dann `docker compose up -d`.

## Verwalten

```bash
docker compose logs -f backend          # Logs, ohne IP-Adressen und Inhalte
docker compose up -d --build            # nach Änderungen am Code
docker compose down                     # stoppen, die Datenbank bleibt erhalten
```

**Sichern** im laufenden Betrieb, danach liegt `sicherung.sqlite` im aktuellen Ordner:

```bash
docker compose exec backend node -e "require('fs').rmSync('/data/sicherung.sqlite',{force:true});new (require('node:sqlite').DatabaseSync)('/data/sindbad.sqlite').exec(\"VACUUM INTO '/data/sicherung.sqlite'\")"
docker compose cp backend:/data/sicherung.sqlite .
```

**Zurückspielen:**

```bash
docker compose stop backend
docker compose run --rm --no-deps -v ./sicherung.sqlite:/sicherung.sqlite:ro backend sh -c "rm -f /data/sindbad.sqlite-wal /data/sindbad.sqlite-shm && cp /sicherung.sqlite /data/sindbad.sqlite"
docker compose start backend
```

## Entwickeln

Node ab 24, TypeScript läuft ohne Build.

```bash
npm ci
npm run build        # Dashboard bauen
npm start            # Server mit den Werten aus .env, Datenbank in data/
npm run dev          # Dashboard mit Live-Reload auf http://localhost:5173/admin/, dafür PUBLIC_URL=http://localhost:5173
npm test             # Regeln, 1000 simulierte Partien, API, WebSocket
npm run typecheck
npm run test:civic   # Barrierefreiheit und Sicherheit des Dashboards
```

| Ordner | Inhalt |
|---|---|
| `src/rules/` | Reine Spiellogik. `board.ts` und `cards.ts` enthalten die Ersatzdaten, die Fotos vom Original später ersetzen |
| `src/server/` | HTTP, WebSocket, Datenbank, Zeitlimit |
| `admin/` | Dashboard mit Vue und civic-ui |
