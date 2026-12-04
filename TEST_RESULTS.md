# Testprotokoll – 1.0.0-rc.13 Backstube & Werkstatt

Lokaler Lauf am 04.12.2026 unter Windows 11 (Python 3.13, Node 24, Playwright 1.57.0 mit dem mitgelieferten Chromium, Babylon.js 9.38.0 lokal vendort). Netzwerk-, Last- und Browsertests liefen wie in der CI gegen frisch gestartete Server. GitHub Actions für den rc.13-Pull-Request, das Docker-Image und Unraid sind zum Zeitpunkt dieses Protokolls nicht geprüft.

## Lokale Ergebnisse

- **Python: 202/202.** Das sind 175 bisherige Tests und 27 neue in `tests/test_rc13.py`.
- **`tests/clock_boundaries.py`:** bestanden, 202 Tests bei 56 ungünstigen Uhrwerten. Neu dabei sind die Backzeiten und die Arbeitszeiten an Ausstecher, Verziertisch, Werkbank und Packtisch.
- **Neu in `tests/test_rc13.py`:**
  - Stationen: alle im richtigen Gebäude, keine zwei mit gemeinsamer Reichweite. Die Zahlen kommen aus `world-layout.json`, die Namen sind deutsch.
  - Backstube, Ablauf: zwei Teige, Ausstechen als Arbeit mit Zeit (Abbruch beim Weggehen), nur ausgestochener Teig in den Ofen, höchstens zwei Bleche je Bäcker.
  - Backstube, Ofen: Backzeiten exakt an der Grenze, das älteste eigene Blech zuerst, fremde Bleche bleiben drin, eine Pause friert die Öfen ein.
  - Backstube, Punkte: Verzierung nur einmal und nie auf verbrannten Plätzchen, Punkte für alle Fälle (bis 40), Schlussspurt verdoppelt.
  - Bestellungen: die älteste passende zählt zuerst, Ersatz ohne Doppelte, Anzahl wächst mit der Spielerzahl, Nachfüllen für Nachzügler, Leeren beim Rundenwechsel, eigene Bleche im Snapshot.
  - Werkstatt: Spielzeugarten und etwa 15 % kaputt (1000 Ziehungen), der Kaputt-Merker bleibt beim Aufheben erhalten, Reparatur vor dem Verpacken an beiden Werkbänken, Papierfarbe vom Tisch, Lieferung nur in der Papierfarbe, Wunschbonus, nur in der Fabrik.
  - Wunschzettel und Snapshot: Wunschzettel wächst mit der Spielerzahl, Fließband-Zeilen mit Art und Kaputt-Merker.
  - Drei neue Ehrungen. Dieselben Stationen im Client.
- **JavaScript: 98/98.** Das sind 83 bisherige Tests und 15 neue in `tests/workshop.test.js`:
  - Stationen und Zahlen wie in `server.py`.
  - Jeder Gegenstand, den der Server ausgibt (70 Varianten), wird gelesen, zurückgeschrieben und hat ein Modell.
  - Backzeiten an der Grenze, Ofenauslastung, Punkte wie auf dem Server (40, 18 und 3).
  - Nächste Station passend zur Bestellung. „[ E ]“ erscheint nur innerhalb der Server-Reichweite (r − 0,05), an acht Stationen geprüft.
  - Hinweise und HUD-Zeilen.
  - Modelle endlich und unter 2000 Ecken je Gegenstand.
  - Fabrikwichtel legen auf und fangen ab, ohne im Weg zu stehen.
  - Neue Sounds unter 0,5 s. Versionsangaben in `VERSION`, `package.json` und `index.html` stimmen überein.
- **`workshop_network.py`** (neu, echte WebSockets), bestanden. Geprüft:
  - Gleiche Bestellungen bei Gastgeber und Gast.
  - Ausstechen mit Arbeitszeit, zwei Bäcker an einem Ofen.
  - Pause hält das Blech an, ein rohes Blech bleibt drin, goldbraunes Blech herausnehmen.
  - Verzieren, Bestellung mit 40 Punkten, Ereignis und Glocke.
  - Kaputtes Spielzeug vom Band, kein Verpacken ohne Reparatur, Werkbank +5.
  - Blaues Papier, falsche Zone abgelehnt, Wunsch erfüllt (+15).
- **`world_network.py`:** auf die neuen Fließband-Zeilen und Packtische umgestellt, mit derselben Abdeckung (Aufnehmen vom laufenden Band, Verpacken mit Zeit, richtige Zone). Bestanden.
- `release_network.py`, `nordwiese_network.py`, `festive_network.py`, `social_network.py`, `chaos_network.py`, `team_network.py`: bestanden.
- `chaos_load.py`: 100 Clients, 6 s, min./Median 50/50 Snapshots, Median-Intervall 112 ms, 93,53 MB, alle erwarteten Soundereignisse.
- `compression_load.py --seconds 10` (wie in der CI): 99 Gzip- und 1 Legacy-Client, min./Median 81/82 Snapshots, Median 116 ms, p95 155 ms; 161,76 MB dekodiert gegenüber 48,68 MB übertragen (69,9 % weniger).
- `voice_load.py`: 100 Spiel- und 100 Voice-Verbindungen, Audioframes min./Median 596/681, mindestens 36 Spiel-Snapshots, Median 107 ms.
- `world_load.py` (jetzt mit Bäckerei):
  - Baum: min./Median 66/66 Snapshots, Median 112 ms, max. 154 ms.
  - Fabrik: 64/64, Median 136 ms, max. 158 ms.
  - Bäckerei mit 100 Bots, 200 Blechen und 8 Bestellungen: 64/64, Median 136 ms, max. 159 ms.
- `load_test.py --seconds 30` gegen einen frisch gestarteten Server: bestanden. Min./Median 233/237 Snapshots je Client, 402,94 MB, Host-Intervall Median 137 ms, max. 162 ms (rc.12: 136 ms).
- `sfx_browser.py`: alle 30 Effekte bestanden (27 bisherige plus Blech, Bestellglocke, Reparatur).
- **`browser_smoke.py` (Babylon): zuerst gescheitert, nach Korrektur bestanden (1 von 1).**
  - Ursache: Der Test sucht im Aufgabenfeld der Geschenkefabrik das Wort „Fließband“. Im neuen Panel stand nur „Band“.
  - Korrektur: Das Panel sagt jetzt wieder „Fließband“. `workshop.test.js` hält das fest. Der Smoke-Test wurde nicht geändert.
- `voice_browser.py`: bestanden (Mikrofon-Worklet, 57 weitergeleitete Frames, Stummschalten einzeln und alle).
- `python -m compileall`, `node --check` aller Client-Module einschließlich `workshop.js`, `validate_template.py`: bestanden.

## Sichtprüfung (neu in rc.13)

Babylon.js mit Grafikkarte im Browserfenster der Desktop-App, 12 Bots über WebSockets, an die Stationen gestellt:

- **Backstube:**
  - Drei Öfen mit Feuerschein, Rauch über verbrannten Blechen.
  - Ausstechtisch mit Formen, Teigschüsseln, Verziertisch.
  - Wichtel mit Teigkugel oder Blech in der Hand.
  - HUD mit Bestellungen und Schritt-Hinweis.
- **Werkstatt:** Bänder mit allen vier Spielzeugarten, kaputtes Spielzeug raucht, NPC-Wichtel legen auf, Werkbank zwischen den Bändern, Geschenke in drei Papierfarben, Wunschzettel im HUD.
- **Dabei gefunden und behoben:**
  - Die Nudelhölzer standen senkrecht und liegen jetzt flach.
  - Der Feuerschein war zu hell und zu gelb; jetzt ist er kleiner und orange.
  - Der Rauch war zu dunkel und kaum zu sehen; jetzt ist er heller, größer und hat zwei Wolken.
  - Die Werkbank stand zuerst an der Ostwand und blockierte dort die Kameraprüfung aus `quality.test.js`. Sie steht jetzt zwischen den Bändern, der Test ist unverändert.
- **Kompatibilitätsrenderer** (Chromium ohne WebGL): Backstube und Werkstatt mit Stationsschildern, Spielzeug auf dem Band, „Roboter · kaputt“ als Ziel, Bestellungen und Wunschzettel im HUD, keine Fehler in der Konsole.

## Offen und Freigabegrenzen

- **GitHub Actions, Docker-Image und Unraid für rc.13 sind noch nicht gelaufen.** Bitte vor dem Unraid-Update den Lauf auf `main` abwarten.
- **Spielgefühl:** Backzeiten (4 / 6,5 / 11 s), Bestellbonus, Anteil kaputter Spielzeuge und Wunschbonus sind nur mit Bots und Tests geprüft. Ob Backstube und Werkstatt gegenüber den anderen Disziplinen fair punkten, muss eine echte Runde zeigen.
- **Viele echte Spieler:** 100 Wichtel in der Bäckerei sind im Lasttest geprüft, im Bild nur mit bis zu 12.
- Hörtest der neuen Sounds offen. Firefox und Safari nicht geprüft. 100 echte Spieler bleiben offen.
- `ui_isolated.py` ist nicht Teil der CI. Mit dem mitgelieferten Chromium bricht es schon beim Laden ab („Failed to resolve module specifier ./input.js“). Das Skript ist seit rc.8 veraltet; `input.js` kam mit Commit `17337d4`. Das Spielzeugformat darin ist trotzdem aktualisiert.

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
