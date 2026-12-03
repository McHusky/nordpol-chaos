# Testprotokoll – 1.0.0-rc.9 Teamgeist

Die Abschnitte „Lokale Ergebnisse“ und „Live-Spielprüfung“ stammen aus einem lokalen Lauf am 03.12.2026 unter Windows 11 (Python 3.13, Node 24, Playwright 1.57.0 mit dem mitgelieferten Chromium, Babylon.js 9.38.0 lokal vendort). Die Netzwerk-, Last- und Browsertests liefen wie in der CI jeweils gegen frisch gestartete Server (`MAX_ROOMS=1`). GitHub Actions für den rc.9-Pull-Request, das Docker-Image und Unraid sind zum Zeitpunkt dieses Protokolls nicht geprüft.

## Nachtrag: Fehlschlag auf `main` nach dem Merge

- Der erste Actions-Lauf nach dem Merge von Pull Request #4 ([47080871811](https://github.com/McHusky/nordpol-chaos/actions/runs/47080871811)) ist nach 15 s in den Unit-Tests gescheitert. Betroffen war `test_cosmetics.test_emotes_are_bounded_and_rate_limited`: Das Emote war bei genau 3 s noch aktiv.
- Die Ursache ist ein Gleitkommafehler, der seit v1.0 im Code steckte. Der Server prüfte `t - emote_at < 3.0`, und `(t+3)-t` ergibt für manche Werte der Systemuhr knapp weniger als 3. Lokal nachgestellt: Bei 7 von 100.000 Uhrwerten, zum Beispiel 62,427 s, lief das Emote weiter. Im Pull-Request-Lauf und lokal hatte die Uhr zufällig einen unproblematischen Wert.
- Die erste Korrektur (nur Emotes, Pull Request #5) scheiterte im Pull-Request-Lauf an derselben Fehlerart bei der Partyhupe (`test_chaos`, 3 s Abklingzeit, genau bei `t+3` geprüft). Die erste Suche nach weiteren Stellen war zu eng.
- Deshalb jetzt systematisch:
  - `tests/clock_boundaries.py` führt alle Unit-Tests mit festgehaltener Serveruhr bei Werten aus, an denen `(T+d)-T` für eine der verwendeten Dauern nicht genau `d` ergibt.
  - Mit dem alten Code fand der Lauf genau den Hupen-Test, also den CI-Fehler.
  - Danach wurden alle 30 Zeitvergleiche im Server auf Endzeitpunkte umgestellt.
  - Ergebnis: bei 46 Uhrwerten (CI-Einstellung) und testweise 128 Uhrwerten kein einziger Fehlschlag.
  - Die neuen Tests `EmoteClockBoundaries` (3) und `CooldownDeadlines` (2) scheitern mit dem alten Code und bestehen mit dem neuen.
- Das Image wurde wegen des Fehlschlags nicht veröffentlicht; `latest` ist noch rc.8.
- Lokale Testbatterie nach der Korrektur (Windows 11, frische Server):
  - Python **115/115**, `clock_boundaries.py` bestanden (115 Tests bei 46 Uhrwerten), `npm test` 59/59.
  - Alle `*_network.py` bestanden.
  - Lasttests: `chaos_load` Median 108 ms, `voice_load` 109 ms, `world_load` Baum 139 ms und Fabrik 113 ms, `compression_load` 115 ms, `load_test` 115 ms (max. 165 ms).
  - `browser_smoke.py`, `voice_browser.py` und `sfx_browser.py` (19 Effekte) bestanden, ebenso die Syntax- und Template-Prüfungen.

## Lokale Ergebnisse

- Python: **110/110** Regel- und Regressionstests (92 vorherige plus 18 neue in `tests/test_rc9.py`).
  - Teams (7): Teamanzahl, ausgeglichene Verteilung, wenige Spieler, Durchschnittswertung, Nachzügler, kein Punkt für Treffer im eigenen Team, Finalwertung.
  - Streunender Krampus (8): Wege von allen Verstecken, Phasen, Gehen gegen Sprinten, Fang, sichere Orte, Vertreiben per Schneeball, Trefferzahl nach Spielerzahl, niemand zu jagen.
  - Schlussspurt und Skalierung (3), inklusive der Prüfung, dass keine Punktequelle mehr direkt auf `raw` addiert.
  - Alle bisherigen Tests unverändert, inklusive Uhr, vier Spielzeiten und simuliertem Vierstunden-Ablauf.
- JavaScript: **59/59** Tests (54 vorherige plus 5 neue in `tests/teams.test.js`: Teamdaten in Server, Client und HTML gleich; Rangfolge mit Gleichstand; Ringgeometrie; endliche Krampus-Laufposen; Verdrahtung in Renderer und Spiel).
- `tests/team_network.py` (neu, echte WebSockets): Teammodus nur durch den Host und nur in der Lobby, ausgeglichene Teams, Nachzügler im kleineren Team mit Ankündigung, Reconnect behält das Team, Krampus-Abschaltung kommt am Server an, Finale und Export mit Teams. Bestanden.
- `release_network.py`, `world_network.py`, `social_network.py`, `chaos_network.py`: bestanden.
- `chaos_load.py`: 100 Clients, 6 s, min./Median 49/49 Snapshots, Median-Intervall 117 ms, 91,22 MB, alle erwarteten Soundereignisse.
- `compression_load.py --seconds 20`: 99 Gzip- und 1 Legacy-Client, min./Median 161/161 Snapshots, Median 124 ms, p95 155 ms; 312,80 MB dekodiert gegenüber 94,37 MB übertragen (69,8 % weniger); private Krampus-Nachricht korrekt zugestellt.
- `voice_load.py`: 100 Spiel- und 100 Voice-Verbindungen, 8 synthetische Sprecher, 4 s; Audioframes min./Median 596/681, mindestens 37 Spiel-Snapshots, Host-Intervall Median 108 ms.
- `world_load.py`: 100 Clients je 8 s; Baum min./Median 65/65 Snapshots, Median 139 ms, max. 156 ms; Fabrik 65/65, Median 115 ms, max. 161 ms.
- **Vergleich mit rc.8:** Weil `chaos_load` und der Baum etwas langsamer aussahen als im rc.8-Protokoll, liefen beide Tests abwechselnd je zweimal gegen rc.8 (`main`) und rc.9 auf demselben Rechner.
  - `chaos_load` Median: rc.8 112/114 ms, rc.9 109/112 ms.
  - Baum: rc.8 115/138 ms, rc.9 115/113 ms. Fabrik: rc.8 113/113 ms, rc.9 124/132 ms.
  - Die Werte schwanken auf Windows in beiden Versionen gleich stark; eine Verlangsamung durch rc.9 ist nicht erkennbar. Die Fabrik lag bei rc.9 zweimal etwas höher. Das bleibt in der Linux-CI zu beobachten.
  - Messbar ist nur die Datenmenge: Durch das Teamfeld je Spieler und die neuen Raumfelder sind die unkomprimierten Snapshots etwa 5–7 % größer.
- `load_test.py --seconds 30` gegen einen frisch gestarteten Server: bestanden; min./Median 236/240 Snapshots je Client, 404,48 MB, Host-Intervall Median 137 ms, max. 163 ms (rc.8: 137/162 ms). Hoststeuerung, Überlaufschutz, Reconnect, Stop und Reset bestanden.
- `browser_smoke.py` (echter Babylon-Renderer, SwiftShader, zwei Browser): Der Test stellt jetzt vor dem Start „2 Teams“ ein. Er prüft Teamleiste, eigenes Team beim Gast, mindestens zwei Teamringe in der Szene und dass die Teamleiste auch mit „48.000“ Punkten nicht überläuft. **4 von 4 Läufen bestanden** (einer in der Testbatterie, drei Wiederholungen auf jeweils frischem Server), jeweils inklusive Mausprüfung, 7–9 FPS im Software-Rendering.
- `voice_browser.py`: bestanden (Mikrofon-Worklet, 57 weitergeleitete Frames, Einzel- und Gesamt-Stummschaltung).
- `sfx_browser.py`: alle **19** synthetischen Effekte (18 bisherige plus `krampusCatch`) in Chromium berechnet, nicht still, endlich, Stereo und Headroom korrekt.
- `python -m compileall`, `node --check` aller Client-Module (jetzt inklusive `teams.js`), `validate_template.py`: bestanden.

## Live-Spielprüfung (neu in rc.9)

Lokaler Server, Browser-Bereich der Desktop-App mit echtem Babylon-Renderer und GPU, dazu WebSocket-Bots. Für die Rundenabläufe lief der Server mit verkürzten 60-s-Runden (`ROUND_SECONDS=60`, nur für den Test).

- **Krampus:** erscheint in der Lobby, wird als 3D-Modell mit Laufanimation gezeichnet, jagt und erwischt Wichtel. Drei Jäger-Bots haben ihn live per Schneeball vertrieben, die Ankündigung kam an. Dass er dabei fünf Geschenke fallen lässt, sichern die Unit-Tests.
- **Teams mit 26 Wichteln:** vier Teams, Teamleiste, Abzeichen, Beitrittsmeldung mit Team und farbige Ringe sichtbar. Die Ringe wurden danach heller und größer gemacht, die Teamleiste kompakter, weil sie die Minimap überdeckte.
- **Partie mit 16 Wichteln (15 Schneeball-Bots in vier Teams):**
  - Das Schlussspurt-Banner erscheint in den letzten 30 s.
  - Das Rundenergebnis zeigt die Teamzeilen (zum Beispiel „🔵 Blaue Eiszapfen +720 · 4 Wichtel“), und die Teamleiste zählt mit.
  - Nach dem vorzeitigen Ende zeigt das Finale „🏆 Teamsieg: Rote Zipfel!“ mit allen vier Teams.
- **Fehler live gefunden und behoben:** Mit vierstelligen Teampunkten lief die 2×2-Teamleiste aus der 180 px breiten Wertungsspalte (Inhalt 204 px). Jetzt sind die Spalten auf die verfügbare Breite begrenzt, die Schrift kompakter und der Name wird notfalls gekürzt; das eigene Team ist farbig umrandet statt mit „·du“ beschriftet. Nachgemessen ohne Überlauf, auch mit „48.000“. Der Browser-Rauchtest prüft das jetzt.

## Offen und Freigabegrenzen

- **GitHub Actions, Docker-Image und Unraid für rc.9 sind noch nicht gelaufen.** Bitte vor dem Unraid-Update den Lauf auf `main` abwarten.
- **Spielgefühl nicht mit Menschen geprüft.** Krampus-Häufigkeit, Tempo, nötige Treffer und die Teamgrößen beruhen auf Simulationen und Bot-Läufen. Ob es 100 Menschen Spaß macht, zeigt erst ein echter Test.
- **Kein menschlicher Hörtest** des Fang-Sounds und des Schlussspurt-Tons.
- Keine Messung auf schwachen Laptops oder integrierter Grafik. Die Teamringe kosten je Team ein instanziertes Mesh.
- 100 echte Spieler, 100 echte 3D-Browser, Internet-Latenz und eine vierstündige Echtzeitpartie bleiben ungeprüft. Empfohlene Reihenfolge wie bisher: 8–12 reale Spieler in 30 Minuten, dann 24–50, dann 100.
- `ui_isolated.py` wurde nicht ausgeführt (fester Linux-Pfad zu Chromium im Skript); er ist auch nicht Teil der CI.

## Frühere Freigabe: rc.8 (03.12.2026)

Lokal unter Windows 11: Python 92/92, JavaScript 54/54, alle Netzwerk-, Last- und Browsertests bestanden (`browser_smoke.py` nach der Korrektur der Mützenprüfung 6 von 6). GitHub Actions nach dem Merge von Pull Request #3 (Merge-Commit `1da10e0`, Lauf [47064377113](https://github.com/McHusky/nordpol-chaos/actions/runs/47064377113)): grün, `latest` veröffentlicht. Rollback-Ziel für rc.9: `ghcr.io/mchusky/nordpol-chaos:sha-1da10e017ce845e0dc7d1fb84d825dd20ced4d93`.

## Frühere Freigabe: rc.7 (03.12.2026)

Lokal unter Windows 11: Python 68/68, JavaScript 38/38, alle Netzwerk-, Last- und Browsertests bestanden (`browser_smoke.py` 6 von 7 Läufen, siehe rc.7-Handover). Echte Babylon-Darstellung mit GPU sichtgeprüft, 80 Wichtel bei 240 FPS auf einem starken Desktop.

GitHub Actions nach dem Merge von Pull Request #1 (Merge-Commit `c3c195a`, Lauf [46997167154](https://github.com/McHusky/nordpol-chaos/actions/runs/46997167154), Ubuntu 24.04): komplett grün. `load_test.py` gegen den Container: Host-Intervall Median 100 ms, max. 106 ms. Veröffentlicht als `ghcr.io/mchusky/nordpol-chaos:latest` und `:sha-c3c195aef91419fe06dc7ba13af482ca51b3fda6`, Digest `sha256:8f68789b55bacb146c29c2646076f840f71e8ae31ab95f74b4066caa7bfa8ad6`. Das ist das Rollback-Ziel für rc.8.
