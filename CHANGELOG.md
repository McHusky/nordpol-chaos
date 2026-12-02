# Changelog

## 0.2.0 – Game Engine & Movement (Test-Build)

- Babylon.js 9.38.0 wird im Docker-Build installiert und lokal ausgeliefert; kein CDN beim Spielen.
- Statische Welt und farbige Wichtel-Posen werden als persistente GPU-Geometrie erstellt. Thin Instances bündeln Charaktere, Projektile, Items und Schnee.
- Drei Grafikstufen, Anzeige von Renderer/FPS/Ping, reduzierte DOM-Aktualisierungen.
- Lokale horizontale Vorhersage mit serverseitiger Korrektur; 125 ms Snapshot-Puffer für andere Spieler und Projektile. Keine Änderung der autoritativen Serverregeln.
- GitHub Actions auf Node 24 umgestellt; sechs JS-Bewegungstests und zwei-Browser-Smoke-Test vor Publish hinzugefügt.
- Unraid-Template und Image-Name unverändert; alle vier Spieldauern und sechs Disziplinen erhalten.
- Babylon-/Docker-End-to-End-Test lokal nicht möglich; die CI-Publish-Schranke ist deshalb ausdrücklich beibehalten.

## 0.1.1 – GitHub / Unraid packaging

- GitHub Actions: tests, Docker build for Linux/amd64, HTTP and 100-client WebSocket smoke/load test before publication to GHCR.
- `latest`, commit SHA and version tags; optional prebuilt-image Compose file.
- Unraid v2 XML template with WebUI, bridge networking, host port, room limit, icon and preview.
- Non-root Docker runtime, HTTP healthcheck, minimal build context.
- German install/update/rollback guide; `.gitignore` and version file.
- No gameplay changes from v0.1. All four durations and six disciplines retained.

## 0.1.0 – Initial prototype

- Shared 3D Christmas village, six minigames, room codes, reconnect, host controls and scoring.
- 30/60/120/240-minute games, up to 100 player slots per room.
