# Update auf Nordpol Chaos 1.0.0-rc.6 – Quality & Feel

Das Delta baut auf rc.5 auf. Bei einem älteren Stand das vollständige Repository-Paket verwenden.

1. ZIP entpacken und alle enthaltenen Dateien in das bestehende Repository übernehmen, auch `.github/workflows/docker.yml` und die neuen Module `camera.js`, `visuals.js`, `wire.js`.
2. Änderungen prüfen, committen (`feat: polish camera, visuals, audio and network performance`) und auf `main` pushen. Die bestehenden und erweiterten Tests müssen erfolgreich sein, bevor das Docker-Image veröffentlicht wird.
3. Laufende Partien beenden, den bestehenden Unraid-Container nach erfolgreichem Build aktualisieren, Browser vollständig neu laden. Im Startmenü steht `v1.0.0-rc.6`. Gleiches Image (`ghcr.io/mchusky/nordpol-chaos:latest`), gleiche Ports und Template. Ein Neustart beendet laufende Partien.

## Was du direkt ausprobieren kannst

- Erster Linksklick auf die Spielwelt oder V erfasst die Maus. Maus bewegt die Kamera direkt; WASD folgt der Blickrichtung. Weitere Linksklicks werfen/schießen, Rechtsklick schubst. Esc oder V gibt die Maus frei. Mittlere Taste halten und ziehen als Alternative. Mausrad zoomt. Sensitivität und invertierte Y-Achse im HUD einstellbar. In Gebäuden zieht sich die Kamera vor Wänden automatisch heran.
- Grafikqualität Hoch ausprobieren: mehr Schnee- und Trefferpartikel, Festbeleuchtung mit optionalem Glow. Mittel/Niedrig für schwache Endgeräte; entfernte Spieler werden vereinfacht dargestellt.
- Q boxt; Treffer, Rückstoß, Waffenschüsse und Laufen geben deutlicheres visuelles Feedback. In den Wettbewerben erscheinen Rundenbanner und beim Punktgewinn ein kurzer Punktehinweis.
- Krampus: Spielton aktivieren und persönliche Krampus-Abschaltung im Spielermenü kontrollieren. Die zufällige private Einblendung hat jetzt einen eigenen Knurr-/Rassel-Sound. Er ist nicht in ausgeblendeten Tabs aktiv.
- Im Rundlauf den nächsten Checkpoint durchlaufen (E weiterhin möglich). In der Eis-Arena beschleunigen und bremsen Wichtel mit Trägheit, außerhalb der Eisfläche gilt normale Bewegung.

## Betrieb und Tests

Komprimierte Spiel-Snapshots werden automatisch ausgehandelt, bei älteren Browsern bleibt JSON möglich. Kein zusätzliches Setup. Voice benötigt wie bisher vertrauenswürdiges HTTPS oder localhost für Mikrofonzugriff; der kombinierte Lasttest prüft Spiel- und Voice-Relay gemeinsam. Keine Änderungen an den vier Partiedauern oder den neun Wettbewerben.

`TEST_RESULTS.md` unterscheidet lokal nachgewiesene Ergebnisse und offene Prüfungen. Die echte Babylon-Darstellung, Docker und Mikrofon zwischen zwei echten Browsern werden in GitHub Actions vor Veröffentlichung geprüft. Die Grafik bleibt prozedural; kein 100-Menschen- oder Vierstunden-Echtzeittest. Rollback über das zuvor erfolgreich gebaute SHA-/Versionsimage. Bei Rendering-Problemen zunächst Mittel/Niedrig versuchen.
