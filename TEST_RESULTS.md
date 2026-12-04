# Testprotokoll – 1.0.0-rc.14 Lichterbaum & Schneeballkönig

Lokaler Lauf am 04.12.2026 unter Windows 11 (Python 3.13, Node 24, Playwright 1.57.0 mit dem mitgelieferten Chromium, Babylon.js 9.38.0 lokal vendort). Netzwerk-, Last- und Browsertests liefen wie in der CI gegen frisch gestartete Server. GitHub Actions für den rc.14-Pull-Request, das Docker-Image und Unraid sind noch offen.

## Lokale Ergebnisse

- **Python: 242/242.** Das sind 202 bisherige Tests und 40 neue in `tests/test_rc14.py`.
- **`tests/clock_boundaries.py`:** bestanden, 242 Tests bei 58 ungünstigen Uhrwerten. Neu dabei sind die Standzeit der Zielscheiben (9 s), die Wartezeit nach einem Treffer (1,5 s) und die 0,4 s beim Wegklappen.
- **Neu in `tests/test_rc14.py`:**
  - Zahlen: kommen aus `world-layout.json`. Ringe nach Farbe aufsteigend, Stern weiter draußen als Gold, Zielscheiben-Zahlen schlüssig.
  - Kugeln: 80 Kugeln in drei Durchgängen und 60 nachgelegte Kugeln liegen jeweils hinter dem Ring ihrer Farbe und nie in Gebäuden.
  - Lichterstufen:
    - Bedarf wächst mit den Wichteln online.
    - Die Stufe kommt genau an der Grenze. Den Bonus bekommen nur Helfer, über `gain()`, im Endspurt doppelt.
    - Mehrere Stufen auf einmal möglich, nie mehr als drei. Zurücksetzen beim Start der Disziplin.
  - Spitzenstern:
    - Taucht im Ring 40–63 m auf, frei, im Freien und innerhalb der Karte (40 Zufallswerte geprüft).
    - Aufheben nur in Reichweite, genau an der Grenze geprüft, und nur einmal.
    - Er folgt dem Träger und fällt beim Ablegen oder Verlassen an dessen letzter Position zu Boden.
    - Aufsetzen nur am Baum (+50, einmal). Nicht gesetzt verschwindet er zum Rundenende, gesetzt leuchtet er in den Ergebnissen weiter.
    - Snapshot-Felder geprüft.
  - Zielscheiben:
    - Anzahl wächst mit den Wichteln (4 bis 16). Abstand zum Baum 8–26 m, untereinander mindestens 3 m, nie in Gebäuden (25 Zufallswerte).
    - Wegklappen genau zur Frist. Treffer: +15 (golden) und +5 (normal), neue Scheibe nach 1,5 s.
    - Zu hohe Bälle und noch eingeklappte Scheiben zählen nicht.
    - Snapshot nur mit stehenden Scheiben und deren Alter. Pause hält die Standzeit an, Rundenende räumt auf.
  - Schneeballkönig:
    - Krone erst ab 30 Punkten. Bei Gleichstand bleibt der König ohne erneute Meldung, mit mehr Punkten wechselt die Krone. Offline gibt die Krone ab.
    - Bonus +15 bei einem Treffer auf den König, Teammitglieder punkten weiterhin nicht.
  - Drei neue Ehrungen (jetzt 23). Neue Sounds und der Gegenstand `topstar` sind im Client bekannt.
- **JavaScript: 108/108.** Das sind 98 bisherige Tests und 10 neue in `tests/plaza.test.js`:
  - Zahlen wie in `server.py`, Punkte der Kugeln wie `ORNAMENT_VALUES`.
  - Tafel am Baum: Legende mit „Gold 35“, Stufe, fehlende Kugeln, Stern am Boden, getragen oder gesetzt.
  - „[ E ]“ für den Stern erscheint nur innerhalb der Server-Reichweite (r − 0,05), am Baum und am Stern geprüft. Mit einer Kugel in der Hand bleiben die bisherigen Hinweise.
  - Tafel und Hinweis der Schneeballschlacht. Zielscheiben altern zwischen zwei Snapshots weiter.
  - Hochklappen, Stehen, Wegklappen. Die Vorderseite zeigt zum Baum.
  - Lichterketten außerhalb des Baums, je Stufe ein Band darüber.
  - Modelle endlich, unter 3000 Ecken, und auch im vollsten Bild passt jedes Modell in seinen Batch.
  - Spitze leer nur beim Schmücken bis zum Aufsetzen. Neue Sounds unter 0,5 s.
- **`plaza_network.py`** (neu, echte WebSockets), bestanden und fünfmal wiederholt. Geprüft:
  - Gleiche Lichterstufe bei beiden, Bonus nur für den Helfer.
  - Der Stern erscheint. Der Gast nimmt ihn, trägt ihn zum Baum und setzt ihn auf (+50).
  - Zielscheiben bei beiden, Treffer auf eine goldene Scheibe (+15).
  - Krone für den Besten, Treffer auf den König (+25).
  - Pause hält die Zielscheiben an. In den Ergebnissen gibt es weder Scheiben noch Krone.
- `release_network.py`, `world_network.py`, `nordwiese_network.py`, `festive_network.py`, `workshop_network.py`, `social_network.py`, `chaos_network.py`, `team_network.py`: bestanden.
- `chaos_load.py`: 100 Clients, 6 s, min./Median 50/50 Snapshots, Median-Intervall 115 ms, 92,45 MB, alle erwarteten Soundereignisse.
- `compression_load.py --seconds 10` (wie in der CI): 99 Gzip- und 1 Legacy-Client, min./Median 84/84 Snapshots, Median 109 ms, p95 152 ms. 165,68 MB dekodiert, 50,23 MB übertragen (69,7 % weniger).
- `voice_load.py`: 100 Spiel- und 100 Voice-Verbindungen, Audioframes min./Median 589/673, mindestens 35 Spiel-Snapshots, Median 111 ms.
- `world_load.py` (jetzt mit Schneeballschlacht), je 100 Bots über 8 s:

  | Disziplin | Snapshots min./Median | Intervall Median | Intervall max. |
  |---|---|---|---|
  | Baum mit allen Lichterstufen und dem Stern auf dem Feld | 66/66 | 110 ms | 158 ms |
  | Fabrik | 66/66 | 110 ms | 153 ms |
  | Bäckerei | 67/68 | 108 ms | 161 ms |
  | Schneeballschlacht mit 16 Zielscheiben, alle werfen | 65/65 | 115 ms | 161 ms |
- `load_test.py --seconds 30` gegen einen frisch gestarteten Server: bestanden. Min./Median 236/240 Snapshots je Client, 409,07 MB, Host-Intervall Median 135 ms, max. 159 ms (rc.13: 137 ms).
- `sfx_browser.py`: alle 33 Effekte bestanden (30 bisherige plus Holz-Treffer, Lichterstufe, Krone).
- `browser_smoke.py` (Babylon): bestanden (1 von 1).
- `voice_browser.py`: bestanden (Mikrofon-Worklet, 57 weitergeleitete Frames, Stummschalten einzeln und alle).
- `python -m compileall`, `node --check` aller Client-Module einschließlich `plaza.js`, `validate_template.py`: bestanden.

## Sichtprüfung (neu in rc.14)

Babylon.js mit Grafikkarte im Browserfenster der Desktop-App, 8 Bots über WebSockets:

- **Baum:**
  - Lichterstufen 0 bis 3 nacheinander. Die Spitze bleibt beim Schmücken leer.
  - Spitzenstern am Boden mit Funken. Gesetzter Stern mit goldenem Lichterkranz.
  - Tafel mit Stufe und Stern-Zeile, Hinweis „Spitzenstern holen · +50“.
- **Schneeballschlacht:**
  - Holzwichtel-Zielscheiben (grün und golden) von vorn.
  - Goldene Krone auf dem König.
  - Tafel mit Zielscheiben und König, Hinweis zur nächsten Scheibe.
- **Dabei gefunden und behoben:**
  - Die ersten Lichterketten gingen zwischen den vorhandenen Baumlichtern unter. Jetzt sind die Birnen größer und hängen an einer goldenen Perlenschnur.
  - Oben auf dem Baum stand von Anfang an ein Stern, „Spitzenstern aufsetzen“ ergab so keinen Sinn. Der Stern ist jetzt nicht mehr Teil des Dorfmodells. Beim Schmücken bleibt die Spitze leer, in allen anderen Phasen steht er wie bisher.
  - In der Schneeballschlacht war die Aufgabentafel ausgeblendet. Jetzt zeigt sie Zielscheiben und König.
- **Kompatibilitätsrenderer** (Chromium ohne WebGL): Baum mit Stufen und Stern, Krone auf dem König, Tafeln und Hinweise, keine Fehler in der Konsole.

## Offen und Freigabegrenzen

- **GitHub Actions, Docker-Image und Unraid für rc.14 sind noch nicht gelaufen.** Bitte vor dem Unraid-Update den Lauf auf `main` abwarten.
- **Spielgefühl:** Bedarf je Lichterstufe (6 + 2 je Wichtel), Stufenbonus, Sternpunkte, Zielscheibenpunkte und Königsbonus sind nur mit Bots und Tests geprüft. Ob die dritte Stufe in einer Runde von gut 4 Minuten erreichbar ist, muss eine echte Runde zeigen. Die Zahlen stehen an einer Stelle (`scripts/make_world.py`).
- **Viele echte Spieler:** 100 Wichtel in der Schneeballschlacht sind im Lasttest geprüft, im Bild nur mit bis zu 9.
- Hörtest der neuen Sounds offen. Firefox und Safari nicht geprüft. 100 echte Spieler bleiben offen.
- `ui_isolated.py` ist nicht Teil der CI und bricht seit rc.8 beim Laden ab (siehe rc.13). Unverändert.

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
