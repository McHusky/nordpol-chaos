# Testprotokoll – 1.0.0-rc.11 Nordwiese

Lokaler Lauf am 03.12.2026 unter Windows 11 (Python 3.13, Node 24, Playwright 1.57.0 mit dem mitgelieferten Chromium, Babylon.js 9.38.0 lokal vendort). Netzwerk-, Last- und Browsertests liefen wie in der CI gegen frisch gestartete Server (`MAX_ROOMS=1`). GitHub Actions für den rc.11-Pull-Request, das Docker-Image und Unraid sind zum Zeitpunkt dieses Protokolls nicht geprüft.

## Lokale Ergebnisse

- Python: **137/137** (115 bisherige plus 22 neue in `tests/test_rc11.py`), `tests/clock_boundaries.py` bestanden (137 Tests bei 46 ungünstigen Uhrwerten). Neu geprüft:
  - Rundenplan: beide neuen Disziplinen in der klassischen 30-Minuten-Partie, ab einer Stunde alle elf, alle vier Spieldauern.
  - Bahn: Referenzpunkte (identisch zu `nordwiese.test.js`), Hin- und Rückrechnung der Bahnkoordinaten, nichts Festes auf der Bahn, Startaufstellung, Torfenster.
  - Schlittenrennen: Aufstellung und Countdown, Pause hält den Countdown an, Tiefschnee und Turbo, Tore nur der Reihe nach, Runden, Ziel und Platzierung, doppelte Punkte im Schlussspurt über `gain()`, kein Springen und Schubsen, Zurücksetzen zur nächsten Runde.
  - Weitwurf: Aufstellung hinter der Linie, Tanne nur am Stapel und nur im Wettbewerb, Kraftkurve, Landung zählt genau einmal, Übertreten, Aus, Aufladen nur mit Tanne, Höchstzahl gleichzeitiger Würfe.
  - Weihnachtsmann: Geschenk mit Abklingzeit, Flug vor dem Geschenkeregen, geparkter Schlitten ist fest.
- JavaScript: **74/74** (66 bisherige plus 8 neue in `tests/nordwiese.test.js`): Bahnformeln wie auf dem Server, Tore nur in Reihenfolge, Rennreihenfolge, Nordwiese und neuer Nordzaun in der Welt, Teilmodelle endlich und vollständig (Sitzhöhe des Schlittens passt zur Sitzpose, ein Rudolph, sieben Rentiere bei Renn- und großem Schlitten), Flugbahn des Weihnachtsmanns, Wurfbogen der Tanne, Schlittenvorhersage wie auf dem Server, neue Sounds unter 0,5 s, alle 19 Tastenbelegungen und die Kraftanzeige im HUD.
- `nordwiese_network.py` (neu, echte WebSockets): Startaufstellung, kein Bewegen im Countdown, Torpunkte, Turbo, Tanne holen und werfen (36 m), Geschenk und Flug des Weihnachtsmanns: bestanden.
- `release_network.py`, `team_network.py`, `world_network.py`, `social_network.py`, `chaos_network.py`: bestanden.
- `chaos_load.py`: 100 Clients, 6 s, min./Median 50/50 Snapshots, Median-Intervall 114 ms, 92,17 MB, alle erwarteten Soundereignisse.
- `compression_load.py --seconds 10` (wie in der CI): 99 Gzip- und 1 Legacy-Client, min./Median 82/82 Snapshots, Median 115 ms, p95 153 ms; 167,96 MB dekodiert gegenüber 50,47 MB übertragen (70,0 % weniger).
- `voice_load.py`: 100 Spiel- und 100 Voice-Verbindungen, Audioframes min./Median 582/665, mindestens 35 Spiel-Snapshots, Median 114 ms.
- `world_load.py`: Baum min./Median 66/66 Snapshots, Median 117 ms, max. 159 ms; Fabrik 65/65, Median 117 ms, max. 159 ms.
- `load_test.py --seconds 30` gegen einen frisch gestarteten Server: bestanden; min./Median 237/241 Snapshots je Client, 408,82 MB, Host-Intervall Median 136 ms, max. 160 ms. Das ist langsamer als im rc.10-Protokoll (115 ms). Gegenprobe auf derselben Maschine direkt danach, abwechselnd rc.10 (`02873a3`) und rc.11: rc.10 135 und 133 ms, rc.11 136 und 138 ms, Datenmenge 406–408 MB gegenüber 410–411 MB. Der Unterschied zu rc.10 liegt im Rauschen; die Maschine war bei diesem Lauf insgesamt langsamer.
- `sfx_browser.py`: alle 24 Effekte bestanden (19 bisherige plus Schlittenglocken, Turbo, Wurf, Aufprall, Zielfanfare).
- `browser_smoke.py` (SwiftShader): bestanden (1 von 1), 5 FPS.
- `voice_browser.py`: bestanden (Mikrofon-Worklet, 57 weitergeleitete Frames, Stummschalten einzeln und alle).
- `python -m compileall`, `node --check` aller Client-Module einschließlich `nordwiese.js` und `santa.js`, `validate_template.py`: bestanden.

## Sichtprüfung und Leistung (neu in rc.11)

Babylon.js mit Grafikkarte im Browserfenster der Desktop-App, Grafik „Hoch“, 12 Bots über WebSockets:

- **Nordwiese:** Torbogen, Bahn mit Randsteinen, Spurrillen und Schneewall, 16 Lichtertore, Turbo-Felder, Wurfplatz mit Weitenmarken und Tannenstapeln, umgeschaltete Minimap.
- **Weihnachtsmann:** winkend am Eingang mit großem Schlitten, fünf Rentieren und leuchtender Rudolph-Nase; Flug über den Dorfplatz mit Sternenspur; Zielflagge im Countdown; Schiedsrichter an der Wurflinie mit Blick zu den Werfern.
- **Rennen:** Startaufstellung mit 13 Schlitten, Countdown, sitzende Wichtel, Torhinweis, Platzierung im HUD. **240 FPS** (Bildratenbremse) während des Rennens.
- **Weitwurf:** Kraftanzeige, Tannen im Flug und liegend, Weitenschilder, eigene Weite (36 m).
- **Kompatibilitätsrenderer** (Chromium ohne WebGL, Raum auf der Nordwiese): startet als Software-Renderer, keine Fehler in der Konsole.

## Offen und Freigabegrenzen

- **GitHub Actions, Docker-Image und Unraid für rc.11 sind noch nicht gelaufen.** Bitte vor dem Unraid-Update den Lauf auf `main` abwarten.
- **Spielgefühl der neuen Disziplinen:** Lenkung, Tempo, Kraftkurve und Punkte sind nur mit Bots und kurzen eigenen Runden geprüft. Ob das Rennen über 8 Runden und der Weitwurf über 250 Sekunden Spaß machen, muss eine echte Runde zeigen.
- **Nur auf einem starken Desktop angesehen.** Wie 100 Schlitten auf schwächeren Rechnern laufen, ist offen (weit entfernte Schlitten werden bereits vereinfacht gezeichnet).
- Firefox und Safari nicht geprüft. Hörtest und 100 echte Spieler bleiben wie bei rc.10 offen.
- `ui_isolated.py` wurde nicht ausgeführt (fester Linux-Pfad zu Chromium im Skript); er ist auch nicht Teil der CI.

## Frühere Freigabe: rc.10 (03.12.2026)

Lokal unter Windows 11: Python 115/115, JavaScript 66/66, alle Netzwerk-, Last- und Browsertests bestanden (`browser_smoke.py` 4 von 4). Sichtprüfung mit Grafikkarte in allen drei Tageszeiten, Menüszene 3–6 % weniger FPS als rc.9 bei über 2.500 FPS. GitHub Actions nach dem Merge von Pull Request #6 (Merge-Commit `02873a3`, Lauf [47100617833](https://github.com/McHusky/nordpol-chaos/actions/runs/47100617833)): grün, `latest` veröffentlicht. Rollback-Ziel für rc.11: `ghcr.io/mchusky/nordpol-chaos:sha-02873a33b530804a848fc7384b36053582eef0c9`.

## Frühere Freigabe: rc.9 (03.12.2026)

Lokal unter Windows 11: Python 110/110 (nach der Zeitgrenzen-Korrektur 115/115), JavaScript 59/59, alle Netzwerk-, Last- und Browsertests bestanden (`browser_smoke.py` 4 von 4). Der erste Lauf auf `main` nach Pull Request #4 scheiterte an einem alten Gleitkommafehler bei Zeitgrenzen (Lauf [47080871811](https://github.com/McHusky/nordpol-chaos/actions/runs/47080871811)); behoben mit Pull Request #5, seitdem prüft `tests/clock_boundaries.py` das in der CI. GitHub Actions nach dem Merge von Pull Request #5 (Merge-Commit `eb24f34`, Lauf [47087940440](https://github.com/McHusky/nordpol-chaos/actions/runs/47087940440)): grün, `latest` veröffentlicht. Rollback-Ziel für rc.10: `ghcr.io/mchusky/nordpol-chaos:sha-eb24f3419ac2958b35bd7751ca3f132bd181fa18`.

## Frühere Freigabe: rc.8 (03.12.2026)

Lokal unter Windows 11: Python 92/92, JavaScript 54/54, alle Netzwerk-, Last- und Browsertests bestanden (`browser_smoke.py` nach der Korrektur der Mützenprüfung 6 von 6). GitHub Actions nach dem Merge von Pull Request #3 (Merge-Commit `1da10e0`, Lauf [47064377113](https://github.com/McHusky/nordpol-chaos/actions/runs/47064377113)): grün, `latest` veröffentlicht. Rollback-Ziel für rc.9: `ghcr.io/mchusky/nordpol-chaos:sha-1da10e017ce845e0dc7d1fb84d825dd20ced4d93`.

## Frühere Freigabe: rc.7 (03.12.2026)

Lokal unter Windows 11: Python 68/68, JavaScript 38/38, alle Netzwerk-, Last- und Browsertests bestanden (`browser_smoke.py` 6 von 7 Läufen, siehe rc.7-Handover). Echte Babylon-Darstellung mit GPU sichtgeprüft, 80 Wichtel bei 240 FPS auf einem starken Desktop.

GitHub Actions nach dem Merge von Pull Request #1 (Merge-Commit `c3c195a`, Lauf [46997167154](https://github.com/McHusky/nordpol-chaos/actions/runs/46997167154), Ubuntu 24.04): komplett grün. `load_test.py` gegen den Container: Host-Intervall Median 100 ms, max. 106 ms. Veröffentlicht als `ghcr.io/mchusky/nordpol-chaos:latest` und `:sha-c3c195aef91419fe06dc7ba13af482ca51b3fda6`, Digest `sha256:8f68789b55bacb146c29c2646076f840f71e8ae31ab95f74b4066caa7bfa8ad6`. Das ist das Rollback-Ziel für rc.8.
