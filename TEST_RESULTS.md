# Testprotokoll – 1.0.0-rc.12 Siegerehrung & Schneemann

Lokaler Lauf am 04.12.2026 unter Windows 11 (Python 3.13, Node 24, Playwright 1.57.0 mit dem mitgelieferten Chromium, Babylon.js 9.38.0 lokal vendort). Netzwerk-, Last- und Browsertests liefen wie in der CI gegen frisch gestartete Server (`MAX_ROOMS=1`). GitHub Actions für den rc.12-Pull-Request, das Docker-Image und Unraid sind zum Zeitpunkt dieses Protokolls nicht geprüft.

## Lokale Ergebnisse

- Python: **175/175** (137 bisherige plus 38 neue in `tests/test_rc12.py`), `tests/clock_boundaries.py` bestanden (175 Tests bei 50 ungünstigen Uhrwerten). Neu geprüft:
  - Siegerehrung: Start bei Zeitablauf und bei „Beenden“, Ereignis vor der Teamansage, jeder Schritt genau einmal zu seinem Zeitpunkt (Grenze exakt), verpasste Schritte in Reihenfolge, Pokale und Fanfaren, Stufenhöhen und Blickrichtung.
  - Podest: Gleichstände mit Wettkampf-Rangfolge, höchstens zwei Wichtel pro Stufe, Offline-Gewinner nur genannt, ohne Punkte kein Podest, 100 Wichtel finden freie Plätze im Publikum (nicht blockiert, Abstand, Beste vorne), Gewinner bis zum Ende der Ehrung eingefroren.
  - Ehrungen: Bestwert (max/min), Gleichstände, Einheiten, deutsches Komma, höchstens vier Namen, Zählung der Statistiken, Pause verschiebt die Rundenzeit.
  - Bewertung: nur im Finale, nur ganze Zahlen 1–5, nur gespielte Disziplinen, Abklingzeit als Endzeitpunkt, letzte Stimme zählt, Durchschnitt.
  - Schneemann: Tiefschnee (Platz, Wege, Eis, Häuser), Wachstum genau nach Strecke, kein Wachstum auf Wegen, Höchstgröße, Tempoabzug, Fuß abstellen (Mindestgröße, Abstand, Weg, Wand, Kartenrand, Höchstzahl), Stapelregeln, Reichweite, Punkte für alle Beteiligten, Riesenschneemann mit Ansage und Schlussspurt, Deko, Snapshot, Ablegen und Rundenwechsel.
  - Gleiche Zahlen wie im Browser: Schnee-Raster (2015 von 2520 Punkten), Ablauf der Ehrung, Weltdaten.
- JavaScript: **83/83** (74 bisherige plus 9 neue in `tests/festive.test.js`): Schneeregeln und Zeitplan wie in `server.py`, Podest begehbar, Banner-Texte je Schritt, Kamerafahrt immer über dem Publikum, Feuerwerk deterministisch, über dem Baum und höchstens 120 Funken je Farbe (Puffer 200), jede Rakete knallt genau einmal, Schneemann-Teile je Größe und Deko, Hinweise mit derselben Reichweite wie der Server, neue Sounds unter 0,5 s, neue HUD-Elemente und weiterhin 19 Tastenbelegungen.
- `festive_network.py` (neu, echte WebSockets): Schneekugel anfangen und rollen, gemeinsame Schneemänner im Snapshot, Ablegen, Podest nach „Beenden“, Gewinner bleibt trotz Eingabe stehen, Pokal, ungültige und gültige Bewertungen, Export mit Podest, Ehrungen und Bewertungen: bestanden.
- `release_network.py`, `world_network.py`, `nordwiese_network.py`, `social_network.py`, `chaos_network.py`, `team_network.py`: bestanden.
- `chaos_load.py`: 100 Clients, 6 s, min./Median 49/49 Snapshots, Median-Intervall 134 ms, 93,86 MB, alle erwarteten Soundereignisse.
- `compression_load.py --seconds 10` (wie in der CI): 99 Gzip- und 1 Legacy-Client, min./Median 80/80 Snapshots, Median 138 ms, p95 155 ms; 164,26 MB dekodiert gegenüber 49,25 MB übertragen (70,0 % weniger).
- Gegenprobe, weil die Intervalle über dem rc.11-Protokoll lagen: abwechselnd rc.11 (`c991cfb`) und rc.12 auf derselben Maschine. `chaos_load.py`: rc.11 134 und 114 ms, rc.12 113 und 135 ms. `compression_load.py`: rc.11 112 und 137 ms, rc.12 109 und 138 ms. Beide Versionen schwanken gleich stark; rc.12 ist nicht langsamer.
- `voice_load.py`: 100 Spiel- und 100 Voice-Verbindungen, Audioframes min./Median 596/681, mindestens 34 Spiel-Snapshots, Median 117 ms.
- `world_load.py`: Baum min./Median 66/66 Snapshots, Median 111 ms, max. 157 ms; Fabrik 63/63, Median 137 ms, max. 162 ms.
- `load_test.py --seconds 30` gegen einen frisch gestarteten Server: bestanden; min./Median 234/238 Snapshots je Client, 404,24 MB, Host-Intervall Median 136 ms, max. 159 ms (rc.11: 136 ms).
- `sfx_browser.py`: alle 27 Effekte bestanden (24 bisherige plus Fanfare, Feuerwerk, Kugel aufsetzen).
- `browser_smoke.py` (Babylon): **zuerst gescheitert, nach Korrektur bestanden (1 von 1)**, 6 FPS. Der Test wartet nach „Beenden“ 20 Sekunden auf „Neue Partie vorbereiten“; das Ergebnisfenster war aber während der 26-sekündigen Siegerehrung ausgeblendet. Das war ein echter Rückschritt für den Gastgeber, kein Testfehler. Der Knopf steht jetzt während der Ehrung im Banner. Ein weiterer Lauf scheiterte nur, weil der Server nicht frisch gestartet war (`MAX_ROOMS=1`, Raum vom vorigen Lauf noch belegt).
- `voice_browser.py`: bestanden (Mikrofon-Worklet, 57 weitergeleitete Frames, Stummschalten einzeln und alle).
- `python -m compileall`, `node --check` aller Client-Module einschließlich `festive.js`, `validate_template.py`: bestanden.

## Sichtprüfung (neu in rc.12)

Babylon.js mit Grafikkarte im Browserfenster der Desktop-App (1280 × 760), Grafik „Mittel“, 6–11 Bots über WebSockets, 240 FPS (Bildratenbremse):

- **Siegerehrung:** Publikum in Reihen vor dem Podest, Banner oben, Gewinner mit Goldpokal, Weihnachtsmann jubelt daneben, Kamerafahrt zu jedem Platz, Feuerwerk über dem Baum, danach Gesamtwertung mit Ehrungen und Sternebewertung (eigene Stimme und Bot-Stimmen gezählt).
- Dabei gefunden und behoben: Die erste Kameraposition lag zu tief, das Publikum verdeckte das Podest. Namensschilder der Gewinner fehlten (die Sichtprüfung lief durch die eigene Stufe). Das Feuerwerk platzte hinter dem 11 m hohen Baum und war zu klein; jetzt höher, größer, dichter, und die Kamera schaut am Ende hinauf. Das Banner verdeckte anfangs das Podest und wanderte nach oben.
- **Schneemann:** fertige Schneemänner mit Gesicht, Knöpfen, Armen, Nase, Hut und Schal; Riesenschneemann; Bots rollen wachsende Kugeln vor sich her; Hinweise im HUD.
- **Kompatibilitätsrenderer** (Chromium ohne WebGL): Schneemänner, Podest, Pokal in der Hand und beide Banner-Knöpfe, keine Fehler in der Konsole.

## Offen und Freigabegrenzen

- **GitHub Actions, Docker-Image und Unraid für rc.12 sind noch nicht gelaufen.** Bitte vor dem Unraid-Update den Lauf auf `main` abwarten.
- **Spielgefühl des neuen Schneemanns:** Wachstum (in der Simulation etwa 7,5 s Rollen von Ø 60 auf Ø 150 cm), Tempoabzug und Punkte im Vergleich zu anderen Disziplinen sind nur mit Bots geprüft. Ob 250 Sekunden Bauen mit vielen Leuten Spaß machen, muss eine echte Runde zeigen.
- **Siegerehrung mit vielen echten Spielern:** Die Aufstellung von 100 Wichteln ist per Unit-Test geprüft, im Bild nur mit bis zu 12. Hörtest von Fanfare und Feuerwerk offen.
- Firefox und Safari nicht geprüft. 100 echte Spieler bleiben offen.
- `ui_isolated.py` wurde nicht ausgeführt (fester Linux-Pfad zu Chromium im Skript); er ist auch nicht Teil der CI.

## Frühere Freigabe: rc.11 (03.12.2026)

Lokal unter Windows 11: Python 137/137, JavaScript 74/74, alle Netzwerk-, Last- und Browsertests bestanden (`browser_smoke.py` 1 von 1). Sichtprüfung mit Grafikkarte: Nordwiese, Weihnachtsmann, Rennen mit 13 Schlitten bei 240 FPS, Weitwurf. GitHub Actions nach dem Merge von Pull Request #7 (Merge-Commit `c991cfb`, Lauf [47162877458](https://github.com/McHusky/nordpol-chaos/actions/runs/47162877458)): grün, `latest` veröffentlicht. Rollback-Ziel für rc.12: `ghcr.io/mchusky/nordpol-chaos:sha-c991cfb17a45eaa92eca37f3a4c2d395612cc2e1`.

## Frühere Freigabe: rc.10 (03.12.2026)

Lokal unter Windows 11: Python 115/115, JavaScript 66/66, alle Netzwerk-, Last- und Browsertests bestanden (`browser_smoke.py` 4 von 4). Sichtprüfung mit Grafikkarte in allen drei Tageszeiten, Menüszene 3–6 % weniger FPS als rc.9 bei über 2.500 FPS. GitHub Actions nach dem Merge von Pull Request #6 (Merge-Commit `02873a3`, Lauf [47100617833](https://github.com/McHusky/nordpol-chaos/actions/runs/47100617833)): grün, `latest` veröffentlicht. Rollback-Ziel für rc.11: `ghcr.io/mchusky/nordpol-chaos:sha-02873a33b530804a848fc7384b36053582eef0c9`.

## Frühere Freigabe: rc.9 (03.12.2026)

Lokal unter Windows 11: Python 110/110 (nach der Zeitgrenzen-Korrektur 115/115), JavaScript 59/59, alle Netzwerk-, Last- und Browsertests bestanden (`browser_smoke.py` 4 von 4). Der erste Lauf auf `main` nach Pull Request #4 scheiterte an einem alten Gleitkommafehler bei Zeitgrenzen (Lauf [47080871811](https://github.com/McHusky/nordpol-chaos/actions/runs/47080871811)); behoben mit Pull Request #5, seitdem prüft `tests/clock_boundaries.py` das in der CI. GitHub Actions nach dem Merge von Pull Request #5 (Merge-Commit `eb24f34`, Lauf [47087940440](https://github.com/McHusky/nordpol-chaos/actions/runs/47087940440)): grün, `latest` veröffentlicht. Rollback-Ziel für rc.10: `ghcr.io/mchusky/nordpol-chaos:sha-eb24f3419ac2958b35bd7751ca3f132bd181fa18`.

## Frühere Freigabe: rc.8 (03.12.2026)

Lokal unter Windows 11: Python 92/92, JavaScript 54/54, alle Netzwerk-, Last- und Browsertests bestanden (`browser_smoke.py` nach der Korrektur der Mützenprüfung 6 von 6). GitHub Actions nach dem Merge von Pull Request #3 (Merge-Commit `1da10e0`, Lauf [47064377113](https://github.com/McHusky/nordpol-chaos/actions/runs/47064377113)): grün, `latest` veröffentlicht. Rollback-Ziel für rc.9: `ghcr.io/mchusky/nordpol-chaos:sha-1da10e017ce845e0dc7d1fb84d825dd20ced4d93`.

## Frühere Freigabe: rc.7 (03.12.2026)

Lokal unter Windows 11: Python 68/68, JavaScript 38/38, alle Netzwerk-, Last- und Browsertests bestanden (`browser_smoke.py` 6 von 7 Läufen, siehe rc.7-Handover). Echte Babylon-Darstellung mit GPU sichtgeprüft, 80 Wichtel bei 240 FPS auf einem starken Desktop.

GitHub Actions nach dem Merge von Pull Request #1 (Merge-Commit `c3c195a`, Lauf [46997167154](https://github.com/McHusky/nordpol-chaos/actions/runs/46997167154), Ubuntu 24.04): komplett grün. `load_test.py` gegen den Container: Host-Intervall Median 100 ms, max. 106 ms. Veröffentlicht als `ghcr.io/mchusky/nordpol-chaos:latest` und `:sha-c3c195aef91419fe06dc7ba13af482ca51b3fda6`, Digest `sha256:8f68789b55bacb146c29c2646076f840f71e8ae31ab95f74b4066caa7bfa8ad6`. Das ist das Rollback-Ziel für rc.8.
