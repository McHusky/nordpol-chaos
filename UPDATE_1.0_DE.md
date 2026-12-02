# Update auf Nordpol Chaos 1.0.0-rc.4 – Social & Chaos

Dieses Update baut auf rc.3 auf. Für ältere Stände das vollständige Repository-Paket verwenden, nicht nur den Delta-ZIP.

1. Update-ZIP entpacken und alle enthaltenen Dateien in das bestehende GitHub-Repository übernehmen, **einschließlich `.dockerignore` und `.github/workflows/docker.yml`**. Das neue `voice.py` muss in den Docker-Build aufgenommen werden.
2. Änderungen prüfen, committen (`feat: social and chaos update`) und auf `main` pushen. Die Pipeline testet auf Ubuntu 24.04 Regeln, Netzwerk, Audio-Relay, Docker, Babylon.js und Browser-Mikrofon mit synthetischem Audio. Nur bei Erfolg wird `latest` veröffentlicht.
3. Laufende Partien beenden, bestehenden Unraid-Container aktualisieren, Browser vollständig neu laden. Im Startmenü steht `v1.0.0-rc.4`.
4. Kein neuer Container und kein zweiter Port. Das geänderte Unraid-Template enthält lediglich die optionale Variable `VOICE_MAX_TALKERS` (Standard 8, 1–16). Du kannst diese beim bestehenden Container bei Bedarf manuell ergänzen.
5. Sprache testen: **Spieler (P) → Sprachchat beitreten → Mikrofon freigeben → T halten**. Die Website muss dazu über vertrauenswürdiges HTTPS geöffnet werden. Über eine gewöhnliche LAN-IP mit HTTP lässt der Browser den Mikrofonzugriff nicht zu. Informationen zum Reverse Proxy und zur Bandbreite stehen in `UNRAID_SETUP_DE.md` und der README.

## Neue Steuerung

- P: Spieler und Stimme, individuell oder alle stumm; Enter: globaler Raumchat; B: alle 12 Emotes; 1–9: Schnellwahl.
- G: Spielzeug aufsammeln; F halten: Schneeball-Minigun (48 Schuss); Geschenkewerfer (6 Geschenke) und Dreifach-Blaster (18 Salven); X: Spielzeug verwerfen.
- C: auf eine Bank setzen / aufstehen; Bewegung und Sprung stehen ebenfalls auf.
- Krampus erscheint zufällig bei einzelnen Spielern; über die Spielerliste deaktivierbar. Der Schreck ist ein persönliches Overlay, kein KI-Gegner.
- Skins werden serverseitig zufällig vergeben und bei Reconnect beibehalten.

Alle vier Spielzeiten, neun Wettbewerbe, Raumcodes, Host-Rechte und das bisherige Image `ghcr.io/mchusky/nordpol-chaos:latest` bleiben erhalten. Keine Persistenz laufender Partien. Rollback auf ein zuvor erfolgreich gebautes SHA- oder Versionstag möglich.
