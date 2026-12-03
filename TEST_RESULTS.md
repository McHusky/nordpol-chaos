# Testprotokoll – 1.0.0-rc.7 Winterzauber

Die Abschnitte „Lokale Ergebnisse“ und „Echte Grafik-, Audio- und Spielprüfung“ stammen aus einem lokalen Lauf am 03.12.2026 unter Windows 11 (Python 3.13, Node 24, Playwright 1.57.0 mit dem mitgelieferten Chromium, Babylon.js 9.38.0 lokal vendort). Der GitHub-Actions-Lauf nach dem Merge mit dem fertigen Docker-Image steht im eigenen Abschnitt unten. Unraid ist ungeprüft.

## Lokale Ergebnisse

- Python: **68/68** Regel- und Regressionstests (64 vorherige plus 4 neue in `tests/test_winter.py`: Fragenpool-Form, keine Wiederholung je Partie mit Nachfüllen, Wertung bei gemischten Antworten, verdeckte Lösung und `quizReveal`). Alle bisherigen Tests unverändert, inklusive Uhr, vier Spielzeiten und simuliertem Vierstunden-Ablauf.
- JavaScript: **38/38** Tests (31 vorherige plus 7 neue in `tests/winter.test.js`: Leucht-Split ohne Dreiecksverlust, Himmels-Paletten und Licht-Budget, flache Spielfläche der Schneedecke, Fußspuren, endliche Krampus-Geometrie und -Animation, Krampus-Platzierung ohne Wanddurchquerung, Musikphasen und mitgelieferte Audiodateien).
- `release_network.py`, `world_network.py`, `social_network.py`, `chaos_network.py`: bestanden.
- `chaos_load.py`: 100 Clients, 6 s, min./Median 51/51 Snapshots, Median-Intervall 110 ms, 88,86 MB, alle erwarteten Soundereignisse.
- `compression_load.py --seconds 20`: 99 Gzip- und 1 Legacy-Client, min./Median 166/166 Snapshots, Median 111 ms, p95 154 ms; 293,51 MB dekodiert gegenüber 90,72 MB übertragen (69,1 % weniger); private Krampus-Nachricht korrekt zugestellt.
- `voice_load.py`: 100 Spiel- und 100 Voice-Verbindungen, 8 synthetische Sprecher, 4 s; Audioframes min./Median 602/688, mindestens 36 Spiel-Snapshots, Host-Intervall Median 112 ms.
- `world_load.py`: 100 Clients je 8 s; Baum min./Median 65/65 Snapshots, Median 135 ms (Wiederholung: 67/67, 110 ms); Fabrik 64/64, Median 135 ms (Wiederholung: 65/65, 113 ms).
- **Vergleich mit rc.6 auf demselben Rechner:** `world_load.py` mit dem unveränderten rc.6-Stand ergab Median 111–125 ms. Die gegenüber dem rc.6-Protokoll (100 ms, Linux) höheren Intervalle kommen also von Windows-Timern und den Testclients im selben Prozess, nicht von rc.7.
- `load_test.py --url http://127.0.0.1:8080 --seconds 30` gegen einen frisch gestarteten Server: bestanden; min./Median 239/243 Snapshots je Client, 362,31 MB, Host-Intervall Median 137 ms, max. 160 ms. Hoststeuerung, Überlaufschutz, Reconnect, Stop und Reset bestanden.
- `browser_smoke.py` (echter Babylon-Renderer, SwiftShader, zwei Browser): **6 von 7 Läufen bestanden.** Der erste Lauf nach dem Chromium-Download scheiterte an einer 20-s-Warte-Bedingung; die genaue Bedingung wurde nicht mitprotokolliert, und parallel war noch ein Vorschau-Tab mit demselben Server verbunden. Die sechs folgenden Läufe auf frischen Servern bestanden ohne Änderung am Code. Ein weiterer Lauf zählt nicht: Er lief versehentlich gegen einen Server, dessen einziger Raum (`MAX_ROOMS=1`) noch vom vorherigen Lauf belegt war. Im Software-Rendering der CI ca. 7 FPS, nicht repräsentativ.
- `voice_browser.py`: bestanden (Mikrofon-Worklet, 57 weitergeleitete Frames, Einzel- und Gesamt-Stummschaltung).
- `sfx_browser.py`: alle 16 synthetischen Effekte in Chromium berechnet, nicht still, endlich, Stereo und Headroom korrekt.
- `python -m compileall`, `node --check` aller Client-Module (jetzt inklusive `atmosphere.js`, `krampus.js`, `music.js`), `validate_template.py`: bestanden.

## GitHub Actions nach dem Merge (03.12.2026)

Pull Request #1 (`rc7-claude` → `main`), Merge-Commit `c3c195a`, Lauf [46997167154](https://github.com/McHusky/nordpol-chaos/actions/runs/46997167154) auf Ubuntu 24.04: **komplett grün.**

- Job `test`: Unit-, Netzwerk- und Lasttests sowie Syntax- und Template-Prüfung bestanden. Auf dem PR lief derselbe Job vorher ebenfalls grün.
- Job `publish`: Linux-amd64-Image gebaut; `sfx_browser.py` bestanden (16 Effekte).
- `load_test.py` gegen den Container, 30 s: min./Median 300/304 Snapshots je Client, 452,62 MB, Host-Intervall Median **100 ms**, max. 106 ms. Bestätigt, dass die lokal höheren Windows-Werte von der Plattform kommen.
- `browser_smoke.py` mit echtem Babylon gegen das Image: im ersten Anlauf bestanden.
- `voice_browser.py`: bestanden (56 weitergeleitete Frames, Stummschaltungen).
- Veröffentlicht: `ghcr.io/mchusky/nordpol-chaos:latest` und `:sha-c3c195aef91419fe06dc7ba13af482ca51b3fda6`, Digest `sha256:8f68789b55bacb146c29c2646076f840f71e8ae31ab95f74b4066caa7bfa8ad6`. Rollback auf rc.6 über das Tag `sha-1104438…` des vorherigen Laufs.

## Echte Grafik-, Audio- und Spielprüfung (neu in rc.7)

Erstmals lief der echte Babylon-Renderer mit WebGL2 auf der Grafikkarte in einem Browser auf dem Entwicklungsrechner:

- Tag, Dämmerung und Nacht sichtgeprüft: Schatten von Häusern, Baum und Wichteln sichtbar, rosa Abendhimmel, leuchtende Fenster und Lichterketten, Nordlicht, Fußspuren im Schnee. Keine Fehler in der Browser-Konsole.
- 3D-Krampus ausgelöst und sichtgeprüft (Hörner, glühende Augen, Rute, Kette, Glocken, Schneewolke, Weglaufen).
- **80 Wichtel gleichzeitig** (79 Bot-Verbindungen plus Host) im Dorf: Mittel 240 FPS, Hoch mit 2048er-Schatten 239–240 FPS bei ca. 1 ms Bildzeit. Das ist ein starker Desktop-Rechner mit Bildraten-Obergrenze, keine Aussage über Laptops oder schwache Grafikchips.
- Quizrunde mit „Eigene Auswahl: nur Quiz“: Fragen erscheinen mit gemischter Antwortreihenfolge, nach Frage 1 kam die Einblendung „Lösung 1: C · Österreich“. Wettkampfmusik wurde gestreamt (HTTP 206), das Krampus-Gebrüll geladen. Gefunden und behoben: Das Gebrüll wurde bei jedem Einschalten des Tons erneut heruntergeladen.

## Offen und Freigabegrenzen

- **Kein menschlicher Hörtest.** Musik und Gebrüll wurden geladen und abgespielt, aber niemand hat die Mischung angehört. Lautstärkeverhältnis von Musik, Effekten und Voice bitte auf dem Zielgerät beurteilen.
- Kein Unraid-Test von rc.7. Docker-Build und GitHub Actions sind grün (siehe oben).
- Keine Messung auf schwachen Laptops oder integrierter Grafik. Schatten kosten GPU-Zeit; bei Ruckeln Mittel oder Niedrig wählen.
- Für Lobby/Dorf gibt es noch keine Musik, nur die Winter-Ambience.
- 100 echte Spieler, 100 echte 3D-Browser, Internet-Latenz und eine vierstündige Echtzeitpartie bleiben ungeprüft. Empfohlene Reihenfolge wie bisher: 8–12 reale Spieler in 30 Minuten, dann 24–50, dann 100.
- `ui_isolated.py` wurde nicht ausgeführt (fester Linux-Pfad zu Chromium im Skript); er ist auch nicht Teil der CI.
