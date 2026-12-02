# Update auf Nordpol Chaos 1.0.0-rc.5 – Bonk & Bounce

Dieses Delta baut auf rc.4 auf. Für ältere Stände das vollständige Repository-Paket verwenden.

1. ZIP entpacken und alle enthaltenen Dateien in das bestehende Repository übernehmen, auch `.github/workflows/docker.yml` und die neue Datei `public/sfx.js`.
2. Änderungen prüfen, committen (`feat: bonk and bounce chaos update`) und auf `main` pushen. Die bestehenden Tests, der neue Chaos-Lasttest, der echte Web-Audio-Test in Chromium, der Docker-Build, der Babylon-Browsertest und der Mikrofon-Test müssen vor der Veröffentlichung bestehen.
3. Laufende Partien beenden, bestehenden Unraid-Container nach erfolgreichem Build aktualisieren, Browser vollständig neu laden. Im Startmenü steht `v1.0.0-rc.5`. Gleiches Image (`ghcr.io/mchusky/nordpol-chaos:latest`), gleiche Ports, kein zusätzliches Template oder Appdata.

## Was du direkt ausprobieren kannst

- **Q:** einen Wichtel vor dir boxen (Lobby/Vorbereitung). Er fällt kurz um und steht wieder auf; keine Punkte. Rechtsklick schubst wie zuvor. Auf Bänken ist man vor Boxschlägen geschützt.
- **G / F:** Spielzeug aufnehmen / schießen. Minigun, Geschenkewerfer und Blaster haben unterschiedliche räumliche Sounds. Falls stumm, oben `Ton aktivieren` drücken. Der Sprachchat bleibt unabhängig davon.
- **E / H:** freies Geschenk aufnehmen und als Überraschung öffnen. Konfetti, Federsprung oder ein zufälliges Spielzeug.
- **J:** Partyhupe. Auch im Sitzen nutzbar, alle drei Sekunden.
- Vier farbige Sprungbretter im Dorf ausprobieren. Orange Punkte auf der Minimap.

Boxen, Geschenköffnen, Hupen und Sprungbretter sind auf freie Spielphasen begrenzt. Alle Wettbewerbe, Pausen, Spielzeiten (30/60/120/240 Minuten), zufälligen Skins, Chat, Emotes und Sprachchat bleiben erhalten. Für Mikrofonzugriff weiterhin vertrauenswürdiges HTTPS oder localhost nutzen.

## Hinweis

Die Boxanimation ist eine prozedurale Cartoon-Ganzkörperpose, keine vollständige Ragdoll-Physik. Die räumlichen Sounds werden im Browser erzeugt; kein zusätzlicher Audiostream für Spielgeräusche. Testprotokoll in `TEST_RESULTS.md`. Rollback über das zuvor erfolgreich gebaute SHA-/Versionsimage. Ein Serverneustart beendet laufende Partien.
