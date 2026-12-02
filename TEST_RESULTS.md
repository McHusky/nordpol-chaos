# Testprotokoll – Version 0.1

## Automatisierte Regeln (Python 3.13 / aiohttp 3.13.3)

10 Tests bestanden: 30/60/120/240-Minuten-Modi, Übergänge, Baum, Bäckerei, Geschenke, Schneemann, Eis-Sterne, Schneeballtreffer, Rangpunkte, Gleichstand, kein doppeltes Auszahlen und keine Remote-Punkte. Die Zeitübergänge wurden mit simulierter Serverzeit geprüft (kein vierstündiger Echtzeitlauf).

## HTTP und WebSocket auf lokalem Server

- `/health`: HTTP 200.
- `/assets/game.js`: HTTP 200, Content-Type text/javascript.
- 100 parallele Clients in einem Raum, 101. Client korrekt abgelehnt.
- Gastgeberrechte geprüft (Gast kann Dauer nicht ändern und Spiel nicht starten).
- Aktiver Test über 10 Sekunden: Positionsupdates, Würfe, Sprünge.
- 100 minimale / 104 mediane empfangene Snapshots pro Client (inkl. Puffer am Anfang).
- Medianer Abstand der Host-Snapshots: 100 ms; Maximum: 131 ms.
- 75,15 MB insgesamt empfangene JSON-Nutzdaten während des Testfensters. Ungefähr 60 Mbit/s im Mittel, zuzüglich Netzwerk-Overhead.
- Wiederverbindung mit demselben Spieler-ID/Token, Stop und Reset erfolgreich.

## Browserdarstellung

`node --check` für beide JS-Module bestanden. Chromium-UI-Test mit lokal injiziertem Quellcode, simulierten WebSocket-Nachrichten und 3D-Canvas-Kompatibilitätsrenderer: 8 Farbauswahlen sichtbar, 240-Minuten-Raum erstellt, Dauer auf 30 Minuten geändert, Runde 1/6 angezeigt, Rangliste und 3D-Szene sichtbar. Keine JavaScript-Laufzeitfehler im isolierten Test. Die Preview-Bilder sind echte Renderings aus diesem Test, aber keine Aufnahme eines öffentlichen Online-Matches. WebGL und echte Browsernavigation zum lokalen Server waren in der Umgebung nicht verfügbar. Docker und Caddy konnten nicht ausgeführt werden. Kein Langzeit-, realer 100-Browser- oder öffentlicher Internetlasttest.

## Paketprüfung – Version 0.1.1 (GitHub / Unraid)

- Alle 10 Regeltests erneut bestanden (Python 3.13.5, aiohttp 3.13.3).
- Syntaxprüfung beider JavaScript-Module, XML-Parser und lokale Prüfung der Template-Pfade/Port-Konfiguration, YAML-Parsing beider Compose-Dateien und des GitHub-Workflows bestanden.
- HTTP `/health`, `/` und `/assets/game.js` auf dem lokal gestarteten Python-Server erreichbar.
- Erneuter WebSocket-Test aus dem neuen Paket mit `MAX_ROOMS=1`: 100 Clients, 10 Sekunden aktive Last, 100/104 minimale/mediane Snapshots, 76,72 MB empfangene JSON-Daten, Median 100 ms / Maximum 106 ms Snapshot-Intervall. Ablehnung des 101. Clients, Host-Rechte, Bewegung, Reconnect, Stop und Reset bestanden.
- Die Spieldateien `server.py` und `public/` sind unverändert gegenüber v0.1. Das Update betrifft die Verpackung.
- **Nicht ausgeführt:** Docker-Engine, tatsächliches Unraid-UI, GitHub Actions/GHCR-Publish sowie WebGL-/Internet-/Vierstunden-Echtzeittest. Der Workflow ist konfiguriert, das echte Image nach dem Upload auf GitHub zu bauen, zu testen und zu veröffentlichen. Die URLs setzen das noch anzulegende Repository `McHusky/nordpol-chaos` voraus.
