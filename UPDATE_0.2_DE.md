# Update Nordpol Chaos v0.2.0

Ziel: bestehendes GitHub-Repository `McHusky/nordpol-chaos`, bereits laufender Unraid-Container. Keine neuen Ports, Variablen oder Volumes. Babylon.js 9.38.0 ist im Docker-Build gepinnt und wird aus dem Container ausgeliefert. Kein zusätzlicher Node-Prozess auf Unraid.

## 1. GitHub aktualisieren

1. Update-ZIP entpacken. Es enthält nur neue und geänderte Dateien, mit Verzeichnispfaden relativ zur Repository-Wurzel. Den Inhalt in einen aktuellen lokalen Checkout kopieren. Versteckte Dateien `.github`, `.dockerignore`, `.gitignore` unbedingt mit übernehmen; vorhandene eigene Änderungen vorher prüfen.
2. Änderungen ansehen, committen und auf `main` pushen:

```bash
git status
git diff
git add .
git commit -m "v0.2.0 Game Engine and Movement Update"
git push origin main
```

Alternativ die Dateien mit ihren jeweiligen Pfaden im GitHub-Webeditor aktualisieren. Nicht die gesamte alte Projektstruktur löschen. Insbesondere `.github/workflows/docker.yml` ersetzen.

3. GitHub Actions öffnen: https://github.com/McHusky/nordpol-chaos/actions. Normaler Push auf `main` löst den Workflow aus; falls nicht, `Run workflow` auf `main`.
4. Auf erfolgreichen Test- und Publish-Job achten. Die Pipeline installiert Babylon.js, baut das Image, testet 100 WebSocket-Verbindungen, startet den Container neu, öffnet zwei Chromium-Browser mit Babylon.js und prüft Bewegung und Diagnostik. Erst bei Erfolg wird `:latest` aktualisiert. Der Screenshot steht als `browser-smoke`-Artifact zur Verfügung.

## 2. Unraid aktualisieren

- Bestehenden Container und Template behalten; Image bleibt `ghcr.io/mchusky/nordpol-chaos:latest`.
- Docker > Check for Updates, Update beim Container durchführen; falls nötig Advanced View > Force Update.
- Spielseite komplett neu laden. Die laufende Partie endet beim Neustart; nicht während eines Events aktualisieren.

## 3. Ingame prüfen

Oben im HUD und im Startmenü erscheinen `Babylon.js · … FPS · … ms`. Im Menü ist Ping zunächst nicht verfügbar; nach Raumbeitritt wird der WebSocket-Roundtrip gemessen. Niedrig/Mittel/Hoch verändert Renderauflösung und Schneeanzahl; Mittel ist Standard. Bei `WebGL-Kompatibilität` oder `Software` ist der neue Renderer nicht aktiv. WebGL im Browser und Hardwarebeschleunigung prüfen.

- Erst allein in der Lobby bewegen, dann mit einem zweiten Browser testen. Laufen, Springen, Schubsen, Werfen, Stationen, Hostwechsel und Grafikstufen prüfen.
- FPS ist hauptsächlich ein Client-GPU-/CPU-Thema. Ping misst Client-Server-Roundtrip, nicht die tatsächliche Latenz jeder Spielaktion.
- Die Python-Regeln, 30/60/120/240-Minuten-Modi und die Snapshot-Rate (~10 Hz) bleiben erhalten. Die horizontale lokale Bewegung wird vorausberechnet, nicht die Punktevergabe oder vollständige Physik.

## 4. Rollback

Vor dem Update die SHA des funktionierenden alten Images in GHCR notieren. Bei Bedarf im Unraid-Container unter Edit den Repository-Tag auf den tatsächlich vorhandenen `sha-...`-Tag wechseln. Bei einem fehlgeschlagenen GitHub-Test bleibt `:latest` unverändert. Kein Restore einer laufenden Partie möglich.

## Testgrenzen

Lokal bestanden: 10 Regeltests, 6 Bewegungstests, 100-WebSocket-Test und isolierter UI-Test im Software-Fallback. Babylon.js selbst, der Docker-Build und echtes Browser-zu-Server-Spiel konnten lokal nicht ausgeführt werden. Deshalb ist der echte Babylon-Browsertest in CI verpflichtend. Keine feste FPS-Zahl versprochen. Details: TEST_RESULTS.md.
