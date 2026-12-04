# Testprotokoll – 1.0.0-rc.16 Quizshow & Schneeburg

Lokaler Lauf am 04.12.2026 unter Windows 11 (Python 3.13, Node 24, Playwright 1.57.0 mit dem mitgelieferten Chromium, Babylon.js 9.38.0 lokal vendort). Netzwerk-, Last- und Browsertests liefen wie in der CI gegen frisch gestartete Server. GitHub Actions für den rc.16-Pull-Request, das Docker-Image und Unraid sind noch offen.

## Lokale Ergebnisse

- **Python: 327/327.** Das sind 285 bisherige Tests und 42 neue in `tests/test_rc16.py`. In `tests/test_rc14.py` steht die Zahl der Ehrungen jetzt auf 30 statt 27, die Prüfung ist genauso streng. Die Suite läuft jetzt auch unter Windows ohne UTF-8-Modus durch (siehe „Dabei gefunden und behoben“).
- **`tests/clock_boundaries.py`:** bestanden, 327 Tests bei 64 ungünstigen Uhrwerten. Neu dabei: der Wiederaufbau eines eingestürzten Schneeblocks (15 s). Fragefächer und Tempo-Bonus rechnen in ganzen Mikrosekunden.
- **Neu in `tests/test_rc16.py`:**
  - Zahlen: kommen aus `world-layout.json`. Der Zahlenstrahl liegt frei hinter den Antwortfeldern, ohne sie zu berühren.
  - Tempo-Bonus: volle 10 Punkte zu Beginn, Stufen bis 0 genau an der Grenze, nie mehr bei nachgehender Uhr. Ohne laufende Uhr kein Bonus.
  - Schätzwerte rasten auf das Raster ein und bleiben am Rand der Skala. Punkte, Volltreffer und Verdopplung.
  - Alle 23 Schätzfragen: Text mit Fragezeichen und höchstens 110 Zeichen, Antwort innerhalb der Skala, auf dem Raster und auf dem Strahl erreichbar, höchstens 1.000 Schritte. Die Dorf-Antworten stimmen mit dem Code überein.
  - Schneeburgen: 4 × 5 Blöcke im Schneeball-Ring, frei von Gebäuden, Stationen und Zahlenstrahl. Zwischen zwei Blöcken passt kein Wichtel durch. Wer aus beiden Richtungen in 5-cm-Schritten gegen jeden Block und jede Fuge läuft, bleibt auf seiner Seite.
  - Quiz:
    - Sechs Fächer mit exakten Grenzen, die Schätzfrage hat ein volles Fach, der Endspurt fällt hinein.
    - Schnelle richtige Antwort +30, der Bonus sinkt bis 0. Falsche Antwort ohne Punkte und nur einmal.
    - Snapshot mit Alter und Fragezeit.
    - Schätzfrage: nur auf dem Strahl, einmal, die Antwortfelder sind aus. In den Ergebnissen doppelt gezählt und vor der Rundenwertung. Meldung, Glocke, Auflösung im Snapshot, nur einmal gewertet. Auch ohne Tipp, bei übersprungener Ergebnisphase und beim Beenden der Partie.
    - Keine Wiederholung, bis alle Schätzfragen dran waren. `reset()` räumt auf.
  - Schneeburgen im Spiel:
    - Tiefer Ball trifft, hoher fliegt über volle und beschädigte Blöcke. Vier Treffer bis zum Einsturz, Bälle fliegen über den Haufen. Wiederaufbau genau nach 15 s. Keine Punkte für Blocktreffer.
    - E: eingestürzt +3, beschädigt ohne Punkte, außerhalb der Reichweite nichts, immer der nächste Block.
    - Läufer werden aus dem Block geschoben, Springer kommen drüber. Mauern gibt es nur in der Schneeballschlacht.
    - Zielscheiben halten Abstand. Pause, Ergebnisse, nächste Runde, Beenden und `reset()` stellen alles wieder her.
  - Drei neue Ehrungen (jetzt 30).
- **JavaScript: 126/126.** Das sind 117 bisherige Tests und 9 neue in `tests/arena.test.js`:
  - Zahlen wie in `server.py`. Gespiegelte Regeln (Tempo-Bonus, Schätzwert, Schätzpunkte, Blockhöhe, Mauer-Schub mit Fugen) liefern exakt dieselben Werte wie Python. Auch die Client-Vorhersage lässt niemanden durch eine Mauer.
  - Tafeln: Frage n/6, Tempo-Bonus mit Alter zwischen Snapshots, Schätzfrage mit Skala und Einheit.
  - „[ E ]“ für den Tipp erscheint nur 0,05 innerhalb des Strahls, für den Schneeblock nur innerhalb der Reichweite − 0,05.
  - Auflösung mit eigenem Tipp (doppelt), Volltreffer, zu weit weg oder dem nächsten Tipp. Beschriftung der Skala. Zählung eingestürzter Blöcke in Einzahl und Mehrzahl.
  - Modelle endlich, klein und passen in ihre Batches. Die Blöcke sind so hoch wie die Kollisionshöhe des Servers. Neue Sounds kurz, leise und vom Server verwendet.
- **`arena_network.py`** (neu, echte WebSockets): bestanden und fünfmal wiederholt. Geprüft:
  - Beide sehen Frage 1 von 6 mit Alter. Der Host antwortet schnell richtig und bekommt den Tempo-Bonus.
  - Schätzfrage: Beide sehen dieselbe Frage und Skala. Der Gast rastet seinen Tipp auf dem Strahl ein (Sound), der Host steht auf einem Antwortfeld und nichts passiert, dann tippt auch er.
  - Ergebnisse: Der Gast bekommt doppelte Punkte für den Volltreffer, beide sehen Lösung und nächste Tipps, die Meldung und die Glocke.
  - Schneeballschlacht: frische Burgen. Ein geworfener Schneeball trifft einen Block (keine Punkte), ein tiefer bringt den beschädigten Block zum Einsturz. Der Gast läuft gegen eine Mauer und bleibt davor. Er baut den Haufen mit E wieder auf (+3). Eine Pause hält die Wiederaufbauzeit an. In den Ergebnissen stehen alle Burgen wieder.
- `release_network.py`, `world_network.py`, `nordwiese_network.py`, `festive_network.py`, `workshop_network.py`, `plaza_network.py`, `parcours_network.py`, `social_network.py`, `chaos_network.py`, `team_network.py`: bestanden.
- `chaos_load.py`: 100 Clients, 6 s, min./Median 49/49 Snapshots, Median-Intervall 121 ms, 92,27 MB, alle erwarteten Soundereignisse.
- `compression_load.py --seconds 10` (wie in der CI): 99 Gzip- und 1 Legacy-Client, min./Median 83/84 Snapshots, Median 111 ms, p95 151 ms. 167,11 MB dekodiert, 50,63 MB übertragen (69,7 % weniger).
- `voice_load.py`: 100 Spiel- und 100 Voice-Verbindungen, Audioframes min./Median 609/696, mindestens 35 Spiel-Snapshots, Median 112 ms.
- `world_load.py` (jetzt mit Schneeburgen und Schätzfrage), je 100 Bots über 8 s:

  | Disziplin | Snapshots min./Median | Intervall Median | Intervall max. |
  |---|---|---|---|
  | Baum mit allen Lichterstufen und dem Stern auf dem Feld | 66/66 | 111 ms | 159 ms |
  | Fabrik | 66/66 | 109 ms | 161 ms |
  | Bäckerei | 68/68 | 107 ms | 156 ms |
  | Schneeballschlacht mit 16 Zielscheiben, halb zerstörten Burgen, alle werfen und laufen gegen die Mauern | 65/66 | 110 ms | 160 ms |
  | Eisbahn mit 4 Kometen, alle auf dem Eis | 68/68 | 109 ms | 163 ms |
  | Schatzsuche mit 5 Truhen, alle in den Suchkreisen | 65/65 | 111 ms | 160 ms |
  | Hürdenlauf, alle laufen ohne Sprung gegen die Hürden | 66/66 | 109 ms | 162 ms |
  | Schätzfrage, alle 100 dicht auf dem Zahlenstrahl, alle tippen | 64/64 | 136 ms | 165 ms |

  Die Schätzfrage liegt mit 136 ms so hoch wie in rc.15 die dichte Menge auf dem Eis (136 ms). Alle 100 Bots stehen dort auf 24 × 2,4 m.
- `load_test.py --seconds 30` gegen einen frisch gestarteten Server: bestanden. Min./Median 233/237 Snapshots je Client, 407,65 MB, Host-Intervall Median 136 ms, max. 163 ms (rc.15: 136 ms).
- `sfx_browser.py`: alle 40 Effekte bestanden (38 bisherige plus einstürzender Block und eingerasteter Tipp).
- `browser_smoke.py` (Babylon): bestanden (1 von 1).
- `voice_browser.py`: bestanden (Mikrofon-Worklet, 57 weitergeleitete Frames, Stummschalten einzeln und alle).
- `python -m compileall`, `node --check` aller Client-Module einschließlich `arena.js`, `validate_template.py`: bestanden.

## Sichtprüfung (neu in rc.16)

Babylon.js mit Grafikkarte im Browserfenster der Desktop-App, Testraum über einen lokalen Hilfsserver mit Bots:

- **Tempo-Bonus:** Die Tafel zeigte nach 7,8 s „+8“. Eine richtige Antwort nach rund 14 s ergab 26 Punkte, wie auf dem Server.
- **Schätzfrage:** Zahlenstrahl mit Skala und Beschriftung, Bots auf dem Strahl, eingerasteter Tipp mit Fähnchen. Auflösung mit Pfahl, Stern und Schild „Lösung“. Tipp 16 bei Lösung 15 (Skala 0–40) ergab auf Server und Client 23 × 2 = 46.
- **Schneeburgen:** alle vier Burgen, beschädigte Blöcke niedriger mit Brocken, eingestürzte als Haufen, Tafel und Hinweis.
- **Dabei gefunden und behoben:**
  - Der Lösungsstern verschwand in der Menge auf dem Strahl. Pfahl und Stern stehen jetzt höher (3,2 bzw. 3,45 m).
  - „1 Blöcke eingestürzt“ heißt jetzt „1 Block eingestürzt“.
- **Kompatibilitätsrenderer** (Chromium ohne WebGL): Schätzfrage, Auflösung und Schneeburgen mit Modellen, Tafeln und Hinweisen, keine Fehler in der Konsole.

## Durch die neuen Tests gefunden und behoben

- **Glocke nach der Schätzfrage:** Die Auflösung lief beim Wechsel in die Ergebnisse vor `clear_chaos()`, das alle Sounds löscht. Die Glocke wäre nie zu hören gewesen. Die Auflösung läuft jetzt danach und weiter vor der Rundenwertung. `arena_network.py` prüft, dass die Glocke bei den Spielern ankommt.
- **Schätzfrage zu den Wichtel-Kombinationen:** 4.608 lag nicht auf dem Raster der Skala (Schritt 10), ein Volltreffer auf den genauen Wert war unmöglich. Die Skala geht jetzt bis 8.000 in Schritten von 8. `test_rc16.py` prüft das für alle Fragen.
- **Fugen in den Mauern:** In der Fuge zwischen zwei Blöcken schob der erste Ansatz einen Wichtel von einem Block in den nächsten und wieder zurück. Am Ende steckte er im Block, mit kleinen Schritten wäre man durchgekommen. Jetzt geht es entlang der Wand hinaus, auf Server und Client gleich.
- **Dateikodierung in drei Tests:** `test_world_expansion.py`, `sfx_browser.py` und `ui_isolated.py` lasen Dateien mit der Systemkodierung. Unter Windows ohne UTF-8-Modus scheiterte deshalb `test_world_expansion.py` an „Grünes Papier“. Sie lesen jetzt UTF-8, die Prüfungen sind unverändert. Unter Linux und in der CI fiel das nicht auf.

## Offen und Freigabegrenzen

- **GitHub Actions, Docker-Image und Unraid für rc.16 sind noch nicht gelaufen.** Bitte vor dem Unraid-Update den Lauf auf `main` abwarten.
- **Spielgefühl:** Höhe und Tempo des Tempo-Bonus, Punkte und Toleranz der Schätzfrage, vier Treffer je Block und 15 s bis zum Wiederaufbau sind nur mit Bots und Tests geprüft. Die Zahlen stehen an einer Stelle (`scripts/make_world.py`), die Schätzfragen in `server.py`.
- **Viele echte Spieler:** 100 Wichtel auf dem Zahlenstrahl und um die Burgen sind im Lasttest geprüft, im Bild nur mit wenigen. Ob 24 m Strahl für 100 Menschen reichen, muss eine echte Runde zeigen.
- Hörtest der neuen Sounds offen. Firefox und Safari nicht geprüft. 100 echte Spieler bleiben offen.
- `ui_isolated.py` ist nicht Teil der CI und bricht seit rc.8 beim Laden ab (siehe rc.13). Unverändert, nur die Dateikodierung ist korrigiert.

## Frühere Freigabe: rc.15 (04.12.2026)

- Lokal unter Windows 11: Python 285/285, JavaScript 117/117, alle Netzwerk-, Last- und Browsertests bestanden.
- Sichtprüfung mit Grafikkarte: Schneepoller und Kometen auf dem Eis, Truhen mit Lichtstrahl, Hürden stehend und umgekippt.
- GitHub Actions nach dem Merge von Pull Request #11 (Merge-Commit `7134247`, Lauf [47426804747](https://github.com/McHusky/nordpol-chaos/actions/runs/47426804747)): grün, `latest` veröffentlicht. Laut Rückmeldung auf dem Unraid-Server aktualisiert: „Läuft super.“
- Rollback-Ziel für rc.16: `ghcr.io/mchusky/nordpol-chaos:sha-7134247ac1fdee331240fc075b4d35f0465686ff`.

## Frühere Freigabe: rc.14 (04.12.2026)

- Lokal unter Windows 11: Python 242/242, JavaScript 108/108, alle Netzwerk-, Last- und Browsertests bestanden.
- Sichtprüfung mit Grafikkarte: Lichterstufen, Spitzenstern, Holzwichtel-Zielscheiben und Krone des Schneeballkönigs.
- GitHub Actions nach dem Merge von Pull Request #10 (Merge-Commit `8e1fbc7`, Lauf [47403362288](https://github.com/McHusky/nordpol-chaos/actions/runs/47403362288)): grün, `latest` veröffentlicht. Laut Rückmeldung auf dem Unraid-Server aktualisiert: „Läuft super.“
- Rollback-Ziel für rc.15: `ghcr.io/mchusky/nordpol-chaos:sha-8e1fbc70d62901024bfad5ecb0f92e313462f939`.

## Frühere Freigabe: rc.13 (04.12.2026)

- Lokal unter Windows 11: Python 202/202, JavaScript 98/98, alle Netzwerk-, Last- und Browsertests bestanden (`browser_smoke.py` nach Korrektur 1 von 1).
- Sichtprüfung mit Grafikkarte: Backstube mit Öfen, Feuerschein und Rauch, Werkstatt mit Werkbänken und Fabrikwichteln.
- GitHub Actions nach dem Merge von Pull Request #9 (Merge-Commit `880ebeb`, Lauf [47392271987](https://github.com/McHusky/nordpol-chaos/actions/runs/47392271987)): grün, `latest` veröffentlicht. Laut Rückmeldung auf dem Unraid-Server aktualisiert und läuft.
- Rollback-Ziel für rc.14: `ghcr.io/mchusky/nordpol-chaos:sha-880ebebefa05605c4a4e3a49e318ac3bd18485d9`.

## Frühere Freigabe: rc.12 (04.12.2026)

- Lokal unter Windows 11: Python 175/175, JavaScript 83/83, alle Netzwerk-, Last- und Browsertests bestanden (`browser_smoke.py` nach Korrektur 1 von 1).
- Sichtprüfung mit Grafikkarte: Siegerehrung mit Podest, Kamerafahrt und Feuerwerk, Schneemänner.
- GitHub Actions nach dem Merge von Pull Request #8 (Merge-Commit `de05320`, Lauf [47378181719](https://github.com/McHusky/nordpol-chaos/actions/runs/47378181719)): grün, `latest` veröffentlicht. Laut Rückmeldung auf dem Unraid-Server aktualisiert und läuft.
- Rollback-Ziel für rc.13: `ghcr.io/mchusky/nordpol-chaos:sha-de0532018a7f86ba785207ce822f8eeeeacdbb22`.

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
