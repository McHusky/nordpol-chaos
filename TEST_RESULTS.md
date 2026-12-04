# Testprotokoll – 1.0.0-rc.15 Eisbahn, Schatzkarte & Hürdenlauf

Lokaler Lauf am 04.12.2026 unter Windows 11 (Python 3.13, Node 24, Playwright 1.57.0 mit dem mitgelieferten Chromium, Babylon.js 9.38.0 lokal vendort). Netzwerk-, Last- und Browsertests liefen wie in der CI gegen frisch gestartete Server. GitHub Actions für den rc.15-Pull-Request, das Docker-Image und Unraid sind noch offen.

## Lokale Ergebnisse

- **Python: 285/285.** Das sind 242 bisherige Tests und 43 neue in `tests/test_rc15.py`. In `tests/test_rc14.py` steht die Zahl der Ehrungen jetzt auf 27 statt 23, die Prüfung ist genauso streng.
- **`tests/clock_boundaries.py`:** bestanden, 285 Tests bei 64 ungünstigen Uhrwerten. Neu dabei: Kettenfenster (4 s), Kometen-Pause (3 s), Lichtstrahl (45 s), neue Truhe (2 s), Stolpern (0,6 s), liegende Hürde (2,5 s) und die Sperre für den Poller-Sound (0,25 s).
- **Neu in `tests/test_rc15.py`:**
  - Zahlen: kommen aus `world-layout.json`, die Eisbahn liegt genau auf der alten Eis-Station. Zwischen den Pollern bleiben Gassen frei. Jeder der 15 Schatzorte hat Platz für eine Truhe. Der Suchkreis schrumpft bis zum Lichtstrahl. Jede Teilstrecke hat genau eine freie Hürde mit Platz zum Springen, ein Sprung über die Leertaste ist hoch genug.
  - Eisbahn:
    - Sterne liegen auf dem Eis und nicht an den Pollern.
    - Kometen: Anzahl wächst mit den Wichteln, sie gleiten mit fester Geschwindigkeit im Rund und prallen am Rand ab.
    - Fangen: +20, der Komet kommt nach 3 s wieder. Knapp außer Reichweite bleibt er liegen.
    - Kette: Frist genau an der Grenze, höchstens fünf Glieder, Sterne verlängern sie über E (5 + 7 + 9). Im Endspurt doppelt.
    - Abprallen an einem Poller beim Rutschen, Sound höchstens alle 0,25 s. Poller wirken nur in der Eis-Disziplin.
    - Snapshot, Aufräumen und Pause (versteckte Kometen und laufende Ketten verschieben sich mit).
  - Schatzsuche:
    - Truhen liegen bei ihrem Ort und immer im kleinsten Kreis, nie zwei am selben Ort. Anzahl wächst mit den Wichteln.
    - Öffnen: +40, Meldung mit dem Hinweis, die neue Truhe ist 2 s versteckt und an einem anderen Ort. Außer Reichweite greift E weiter nach Sternen.
    - Snapshot mit Alter, Pause hält die Suchzeit an, die Ergebnisse räumen auf.
  - Hürden:
    - Überqueren nur in Laufrichtung und innerhalb der Breite. Daneben ist frei.
    - Sauberer Sprung +3, einmal je Runde, im Endspurt doppelt. Zu tief: Stolpern, die Hürde liegt und steht nach 2,5 s wieder.
    - Nur die Hürde der aktuellen Teilstrecke zählt, die erste Runde beginnt auf Teilstrecke 7.
    - Rundenzeiten und Raumrekord, eine Pause zählt nicht in die Runde. Fortschritt vor der ersten vollen Runde, Zurücksetzen in der nächsten Runde. Die Ergebnisse behalten den Rekord, aber keine liegenden Hürden.
  - Vier neue Ehrungen (jetzt 27).
- **JavaScript: 117/117.** Das sind 108 bisherige Tests und 9 neue in `tests/parcours.test.js`:
  - Zahlen wie in `server.py`. Gespiegelte Regeln (Kette, Abprallen, Kometenbahn, Suchkreis, Hürdenlinie) liefern exakt dieselben Werte wie Python.
  - Zwischen zwei Snapshots gleiten Kometen weiter, Truhen und liegende Hürden altern.
  - „[ E ]“ für Kometen, Sterne und Truhen erscheint nur innerhalb der Server-Reichweite (r − 0,05).
  - Tafeln und Hinweise für Eisbahn, Schatzsuche (Hinweis, „kalt“ bis „heiß“, Lichtstrahl) und Rundlauf (Rundenzeit, Rekord, Hürdenwarnung).
  - Eine umgestoßene Hürde kippt nach vorn, liegt und richtet sich wieder auf.
  - Modelle endlich, klein und passen in ihre Batches. Neue Sounds kurz, leise und vom Server verwendet.
- **`parcours_network.py`** (neu, echte WebSockets), bestanden und fünfmal wiederholt. Geprüft:
  - Beide sehen den Kometen. Der Host fängt ihn (+20) und danach einen Stern als zweites Kettenglied (+7).
  - Der Gast rutscht gegen einen Poller und prallt ab, der Host bekommt den Poller-Sound.
  - Schatzsuche: Beide sehen dieselbe Truhe mit demselben Hinweis. Der Gast öffnet sie (+40, Meldung), die neue Truhe liegt woanders. Eine Pause hält die Suchzeit an.
  - Hürdenlauf: sauberer Sprung (+3), zu tief gelaufen (Stolpern, beide sehen die liegende Hürde). Zwei Runden ergeben eine Rundenzeit und den Raumrekord mit Meldung.
  - In den Ergebnissen liegen keine Hürden mehr, der Rekord bleibt stehen.
- `release_network.py`, `world_network.py`, `nordwiese_network.py`, `festive_network.py`, `workshop_network.py`, `plaza_network.py`, `social_network.py`, `chaos_network.py`, `team_network.py`: bestanden.
- `chaos_load.py`: 100 Clients, 6 s, min./Median 51/51 Snapshots, Median-Intervall 111 ms, 95,09 MB, alle erwarteten Soundereignisse.
- `compression_load.py --seconds 10` (wie in der CI): 99 Gzip- und 1 Legacy-Client, min./Median 82/82 Snapshots, Median 120 ms, p95 153 ms. 166,72 MB dekodiert, 50,29 MB übertragen (69,8 % weniger).
- `voice_load.py`: 100 Spiel- und 100 Voice-Verbindungen, Audioframes min./Median 610/697, mindestens 33 Spiel-Snapshots, Median 126 ms.
- `world_load.py` (jetzt mit Eisbahn, Schatzsuche und Hürdenlauf), je 100 Bots über 8 s:

  | Disziplin | Snapshots min./Median | Intervall Median | Intervall max. |
  |---|---|---|---|
  | Baum mit allen Lichterstufen und dem Stern auf dem Feld | 65/65 | 135 ms | 161 ms |
  | Fabrik | 67/67 | 110 ms | 158 ms |
  | Bäckerei | 63/64 | 137 ms | 155 ms |
  | Schneeballschlacht mit 16 Zielscheiben, alle werfen | 63/63 | 135 ms | 155 ms |
  | Eisbahn mit 4 Kometen, alle auf dem Eis | 63/64 | 136 ms | 157 ms |
  | Schatzsuche mit 5 Truhen, alle in den Suchkreisen | 66/66 | 113 ms | 158 ms |
  | Hürdenlauf, alle laufen ohne Sprung gegen die Hürden | 65/65 | 110 ms | 157 ms |
- `load_test.py --seconds 30` gegen einen frisch gestarteten Server: bestanden. Min./Median 236/239 Snapshots je Client, 408,80 MB, Host-Intervall Median 136 ms, max. 158 ms (rc.14: 135 ms).
- `sfx_browser.py`: alle 38 Effekte bestanden (33 bisherige plus Komet, Poller, Truhe, umgekippte Hürde, sauberer Sprung).
- `browser_smoke.py` (Babylon): bestanden (1 von 1).
- `voice_browser.py`: bestanden (Mikrofon-Worklet, 57 weitergeleitete Frames, Stummschalten einzeln und alle).
- `python -m compileall`, `node --check` aller Client-Module einschließlich `parcours.js`, `validate_template.py`: bestanden.

## Sichtprüfung (neu in rc.15)

Babylon.js mit Grafikkarte im Browserfenster der Desktop-App, Testraum über einen lokalen Hilfsserver:

- **Eisbahn:** Schneepoller auf dem Eis, Kometen mit Funkenschweif in Bewegung, Tafel mit Kette und Hinweis zum nächsten Kometen.
- **Schatzsuche:** Truhe am Schatzort, Suchkreis auf der Minimap, Lichtstrahl mit Funken nach 45 s, Tafel mit Hinweis und Kreisgröße.
- **Hürdenlauf:** Hürden stehend und umgekippt, Hürdenwarnung im Hinweis, Tafel mit Rundenzeit und Rekord.
- **Dabei gefunden und behoben:**
  - Der Komet war zu klein und lag zu tief im Eis. Er ist jetzt größer und schwebt auf 1,25 m.
  - Der Lichtstrahl bestand nur aus einzelnen Funken und war von weitem kaum zu sehen. Jetzt gibt es eine leuchtende Lichtsäule, die Funken steigen daran auf.
  - Bei einer Truhe im Lichtstrahl führte der Hinweis zur Kreismitte statt zur Truhe. Jetzt zeigt er direkt auf die Truhe.
  - Die Hinweise zu den Schatzorten zeigten unter Windows kaputte Umlaute („MÃ¶hrennase“), weil der Server `world-layout.json` mit der Systemkodierung las. Er liest jetzt immer UTF-8.
- **Kompatibilitätsrenderer** (Chromium ohne WebGL): Eisbahn, Schatzsuche und Hürdenlauf mit Modellen, Tafeln und Hinweisen, keine Fehler in der Konsole.

## Offen und Freigabegrenzen

- **GitHub Actions, Docker-Image und Unraid für rc.15 sind noch nicht gelaufen.** Bitte vor dem Unraid-Update den Lauf auf `main` abwarten.
- **Spielgefühl:** Kometenpunkte, Kettenfenster, Größe und Tempo des Suchkreises, Hürdenhöhe und Stolperzeit sind nur mit Bots und Tests geprüft. Ob 4 s für eine Kette und 45 s bis zum Lichtstrahl gut passen, muss eine echte Runde zeigen. Die Zahlen stehen an einer Stelle (`scripts/make_world.py`).
- **Viele echte Spieler:** 100 Wichtel auf dem Eis, in der Schatzsuche und im Hürdenlauf sind im Lasttest geprüft, im Bild nur mit wenigen.
- Hörtest der neuen Sounds offen. Firefox und Safari nicht geprüft. 100 echte Spieler bleiben offen.
- `ui_isolated.py` ist nicht Teil der CI und bricht seit rc.8 beim Laden ab (siehe rc.13). Unverändert.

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
