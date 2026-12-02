# 1.0.0-rc.6 - Quality & Feel

- Pointer Lock, einstellbare Maussteuerung, Zoom, Kamera-Kollision und Fokus-/Menübereinigung der Eingaben.
- Weichere Wichtelgeometrie, Lauf-/Sprint-/Trefferbewegungen und Waffenrückstoß, neue Schnee- und Trefferpartikel, Kontaktschatten, zusätzliche Fassaden- und Himmelsdetails, optionales Glow.
- Eigener Krampus-Sound mit Knurren und Rasseln; Schreck-Animation, Tonpräferenz und Opt-out respektiert.
- Punktefeedback, Rundenbanner, automatisch registrierte Lauf-Checkpoints und träge Eissteuerung.
- Einmal je Raum komprimierte Gzip-Snapshots mit Legacy-Fallback; erweiterte Kamera-, Mechanik-, Kompressions- und Voice-Tests. Bestehende GitHub-/Unraid-Konfiguration kompatibel.

# 1.0.0-rc.5 - Bonk & Bounce

- 15 selbst erzeugte, räumlich lokalisierte Web-Audio-Effekte; unterscheidbare Waffensounds, Treffer und Konfetti.
- Q: Boxen mit serverseitiger Reichweite, Blickrichtung, Sichtlinie, Treffer-Cooldown, kurzzeitiger Knockdown-Animation und Wiederaufstehen; Rechtsklick schubst weiterhin.
- H: Überraschungsgeschenke mit drei zufälligen Ergebnissen, J: Partyhupe, vier erreichbare Sprungbretter.
- Stummschaltbare Spielsounds getrennt vom Voice-Chat. Standardaktivierung bei Benutzerinteraktion und gespeicherte Präferenz.
- Neue Unit-, Netzwerk-, Last- und Chromium-Web-Audio-Tests; GitHub-Pipeline um diese Prüfungen erweitert. Kein neues Unraid-Template nötig.

# 1.0.0-rc.4 - Social & Chaos

- Separater selbst gehosteter Voice-Relay mit Push-to-talk, Mikrofon-Freigabe, individueller und globaler Stummschaltung, Sprechindikatoren und bounded buffering.
- Globaler Raumchat mit Rate-Limit, begrenztem Verlauf und Reconnect.
- 4.608 serverseitig zufällig zugewiesene Outfit-Kombinationen, 12 Emotes.
- 12 reservierbare Sitzplätze, drei verteilte Spielzeuge, Munition, Konfetti-Effekte und private Krampus-Überraschung mit Opt-out.
- Neuer optionaler `VOICE_MAX_TALKERS`, gleicher Docker-Port und Image-Name.
- Netzwerk-/Voice-Lasttests und verpflichtender Browser-Mikrofontest in CI.

## v1.0.0-rc.3 – Winter Village & Workshop

- 136 × 106 Welt, neue Wege, Marktstände, Wald, acht Gebäude, zwei betretbare Innenräume, gemeinsame Layoutdaten.
- Durchgehende Wand-/Möbelkollision und segmentbasierte Bewegungsprüfung; keine Punkte oder Treffer durch Wände.
- 40–120 verteilte Weihnachtskugeln (10/20/35 Punkte), geteilte Pickups, zufälliges Wiedererscheinen, tatsächliche Farben am Baum.
- Zwei serverseitig bewegte Fließbänder, drei unterschiedliche Spielzeugmodelle, zeitgesteuertes Verpacken und farblich passende Abgabe.
- Innenraum-Bäckerei mit zweisekündigem Backvorgang, acht Checkpoints, größere Minimap und Zielhinweise.
- Neue Dächer, Innenbeleuchtung, Holzverkleidungen, Lichterketten, NPC-Wichtel. Die Dächer blenden im Babylon-Renderer aus, sobald man das Gebäude betritt.
- Neue Wegfindungs-, Kollisions-, Spielregel-, WebSocket- und CI-Browserregressionstests. rc.2-Uhrfix und alle vier Spielzeiten bleiben erhalten.

# Changelog

## 1.0.0-rc.2 – Clock hotfix

- Partie-, Phasen- und Quizzeit intern in ganzzahligen Mikrosekunden; keine Rundungssekunde mehr durch Pause/Fortsetzen.
- Fünf neue deterministische Regressionstests, inklusive 200 wiederholter Pausen, exakter Übergänge und aller vier Spieldauern.
- Keine Änderung am GitHub-Workflow, Unraid-Template, Image-Namen oder Netzwerkprotokoll.

## 1.0.0-rc.1 – Winter Wonderland / Chaos / Olympics / Party / Scaling / Polish

- Neun Disziplinen: Rundlauf, Schatzsuche, Weihnachtsquiz zusätzlich zu den bisherigen sechs.
- Gastgeber: klassische, zufällige oder eigene Disziplinfolge, Pause/Fortsetzen, Raumsperre, Spieler entfernen und JSON-Ergebnisexport.
- Längere Partien mit wechselnden Rundenplänen, Turbo und Mondschwerkraft.
- Gemeinsame Geschenkobjekte, Aufheben/Ablegen/Werfen; sichtbarer Fortschritt beim Schmücken.
- Gebäudedetails, Girlanden, Quizfelder, Tag/Dämmerung/Nacht, Nordlicht, optionale prozedurale Spielsignale und Wind.
- Spatial Hash für Projektil-Kollisionen, Begrenzung von Impulsen und Objekten, Origin-Check, Handshake-Timeout, leere Räume freigeben.
- CI: Ubuntu 24.04 bleibt; Protokolltest, 30 Sekunden/100 WebSockets, erweiterter Babylon-Browsertest als Pflicht vor Veröffentlichung.
- RC statt final, da echte Browser-, Internet- und Langzeittests noch fehlen.

## 0.3.0 – Character Update (Test-Build)

- Modulares Low-Poly-Modell mit 26 GPU-batchfähigen Teilen und 128 Aussehen-Kombinationen.
- Charakterauswahl mit echter geometrischer Vorschau im Startmenü; lokale Speicherung und Reconnect-Unterstützung.
- Kontinuierliche Idle-, Lauf-, Sprint- und Sprungposen statt fünf diskreter Laufbilder.
- Vier serverseitig validierte, synchronisierte Emotes, ohne Einfluss auf Spielpunkte.
- 14 Python- und 12 JavaScript-Tests, erweiterter 100-Client- und Chromium-Smoke-Test.
- Beide GitHub-Jobs dauerhaft auf Ubuntu 24.04 gepinnt, um den bisherigen Playwright-Fehler zu vermeiden.
- Keine Änderung am Unraid-Template, Image-Namen oder den vier Partiedauern.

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
