# Testprotokoll – 1.0.0-rc.17 Rodelhang & Fachwerkdorf

Lokaler Lauf am 04.12.2026 unter Windows 11 (Python 3.13, Node 24, Playwright 1.57.0 mit dem mitgelieferten Chromium, Babylon.js 9.38.0 lokal vendort). Netzwerk-, Last- und Browsertests liefen wie in der CI gegen frisch gestartete Server. Der Test-Job für Pull Request #13 war grün. Der Image-Test auf `main` schlug fehl (siehe Nachtrag), Unraid ist offen.

## Nachtrag 05.12.2026: Korrektur nach dem Merge

Der Veröffentlichungslauf auf `main` nach dem Merge von PR #13 (Actions-Lauf 47444105131, `3de8c81`) schlug fehl:
- Grün waren alle Tests des Test-Jobs, der Docker-Build, der Web-Audio-Test und der Lasttest mit 100 Clients gegen das Image.
- `tests/browser_smoke.py` brach nach 30 s ab: `Page.wait_for_function: Timeout 30000ms exceeded` beim Warten auf den Renderer.
- Das Image wurde nicht veröffentlicht, `latest` ist weiter rc.16.

Was die Untersuchung ergab:
- **Zeitstempel im Protokoll:** Zwischen dem Ende des Lasttests und dem Abbruch lagen 32 s. Neustart des Containers, Browserstart und das Laden der Seite brauchten also zusammen höchstens etwa 2 s.
- **Lokale Messung:** Der Renderer ist gesetzt, bevor das Load-Ereignis kommt. Der Test hat ihn aber erst gesehen, als die Seite wieder ein Bild fertig hatte. Bei stark gedrosselter CPU lagen dazwischen 6 s, weil die ersten Bilder sekundenlang dauern.
- **rc.16 und rc.17 im Vergleich:** Startaufwand und erste Bilder sind fast gleich, gemessen ohne und mit 20-facher CPU-Drosselung:
  - 16 bis 17 Shaderprogramme
  - 32,5 bzw. 33,4 MB Puffer
  - 110.276 bzw. 110.351 Dreiecke
- **Fazit:** Wahrscheinlich hat die Software-Grafik in der CI die Abfrage des Tests ausgebremst. Ein Fehler im Spiel ist unwahrscheinlich. Einen JavaScript-Fehler nur unter Linux kann ich lokal nicht ausschließen; der neue Test würde ihn im Protokoll zeigen.

Lokal geprüft (Windows 11, Playwright 1.57.0):
- **Python: 356/356**, davon 4 neue in `tests/test_ci.py`.
  - Ein Gegenversuch bestätigt, dass die neuen Tests Rückschritte erkennen. Jede der folgenden Änderungen lässt einen Test fehlschlagen:
    - eine Job-Bedingung, die Pull Requests überspringt
    - die fehlende Bedingung am Veröffentlichungsschritt
    - eine Startgrenze von 90 statt 30 s
    - eine Wartestelle ohne Timer-Abfrage
- **JavaScript: 146/146.** Am Spiel wurde nichts geändert.
- **`tests/browser_smoke.py`** gegen einen lokalen Server: bestanden. Der Gastgeber hatte den Renderer nach 0,4 s in der Seite, gesehen nach 0,6 s. Beim Gast waren es 5,7 s, gesehen nach 7,2 s. Die Grenze liegt bei 30 s.

Offen: Der Image-Test läuft jetzt im Pull Request `rc17-fix-startup` auf Linux. Erst dieser Lauf zeigt, ob die CI damit grün wird.

## Lokale Ergebnisse

- **Python: 352/352.** Das sind 327 bisherige Tests und 25 neue in `tests/test_rc17.py`. `test_rc14.py` und `test_rc16.py` erwarten jetzt 31 statt 30 Ehrungen, die Prüfungen sind genauso streng.
- **`tests/clock_boundaries.py`:** bestanden, 352 Tests bei 64 ungünstigen Uhrwerten. rc.17 bringt keine neue Frist, Schlitten nehmen und zurückstellen nutzt die bisherige E-Sperre (0,33 s).
- **Neu in `tests/test_rc17.py`:**
  - Zahlen: kommen aus `world-layout.json`.
  - Lage des Hangs: Der ganze Hang liegt mindestens 0,3 m innerhalb der Randpfosten der Bahn, östlich vom Ende des Wurffelds und weit hinter dem weitesten möglichen Wurf. Kein Hindernis steht darauf.
  - Ständer: alle erreichbar. Der obere steht mit beiden Enden auf dem flachen Plateau, der untere neben dem Hang. Knapp außerhalb der Reichweite passiert nichts.
  - Höhenprofil: Referenzhöhen, keine Stufe an Plateau, Abfahrt, Rücken und Flanken, symmetrisch, Gefälle nach Westen, Rücken nach Osten, Flanken nach außen.
  - Schlittenphysik:
    - Referenzschritte, dieselben wie im Browser.
    - Ohne Eingabe zieht der Hang nach unten, am steilen Stück kommt man auch mit Sprint nicht bergauf.
    - Auf Schnee 7,5 m/s, auf Wegen × 0,6, Turbo × 1,25. Nach dem Loslassen gleitet der Schlitten aus.
  - E:
    - Schlitten nehmen und zurückstellen, mit Sound und Reset der Gleitgeschwindigkeit. Abseits der Ständer nichts.
    - Der Ständer hat Vorrang vor einem Geschenk daneben, auch beim Absteigen wird nichts aufgehoben.
    - Kein Schlitten beim Sitzen, in der Luft, bei der Arbeit, im Wettbewerb oder in der Pause, wohl aber in der Vorbereitung. Auf dem Schlitten kein Hinsetzen.
  - Fahrt im Tick: vom Plateau mehr als 8 m bergab mit Rekord über 25 km/h, auf Schnee genau die Schlittengeschwindigkeit, Bäume halten auf. Umboxen, `clear_chaos()` und der Beginn eines Wettbewerbs beenden die Fahrt.
  - Snapshot `sleds` nur mit verbundenen Fahrern und nur in Lobby/Vorbereitung, `Player.data()` unverändert. Ehrung „Rodel-Rakete“ hinter dem Box-Champion.
- **JavaScript: 146/146.** Das sind 126 bisherige Tests und 20 neue:
  - `tests/rodel.test.js` (8):
    - Höhen, Gefälle und Schlittenschritte liefern exakt die Python-Werte.
    - „[ E ]“ am Ständer erscheint nur bei Reichweite − 0,05, nicht bei `busy` oder ohne freie Sicht.
    - Fahrhinweis mit km/h oder „Bergauf geht es zu Fuß“. Die Schlittennase zeigt bergab.
    - Modelle endlich, der Fahrer sitzt auf dem Hang, das Hanggitter folgt der Höhe.
    - Kein Vertex der Rodel-Geometrie liegt auf der Bahn.
  - `tests/village.test.js` (7):
    - Jedes Haus ist endlich, deterministisch und hat 2.000 bis 5.000 Dreiecke.
    - Unter 2,6 m ragt nichts weiter als 0,45 m aus der Wand.
    - Fenster und Lämpchen leuchten, der Rest nicht.
    - Schnee liegt oben auf dem Dach, Eiszapfen hängen unter der Traufe.
    - Schilder, Symbole und Kränze endlich. Backstube und Fabrik haben Dach und Fassade.
  - `tests/avatar.test.js` (5 neue):
    - Gesicht je Zustand. Blinzeln selten und je Wichtel zu einem eigenen Zeitpunkt.
    - Leerlaufaktionen erst nach 3 s, mit Ein- und Ausblenden, alle sechs kommen vor, mit Gegenstand nur Umsehen.
    - Der Stillstandszähler setzt bei Bewegung, Sitzen, Schlitten, Sturz und Emote zurück.
    - Sturz ohne Sprung in 5-ms-Schritten, aufrecht am Anfang und am Ende, Knie beim Aufstehen, Liegephase. Liegend ist der Kopf unten, danach wieder oben.
  - Die Bibliothek der geteilten Wichtel-Modelle hat jetzt 63 statt 53 Einträge. Jeder Wichtel zeichnet genau ein Gesicht.
- **`rodel_network.py`** (neu, echte WebSockets): bestanden und fünfmal wiederholt. Geprüft:
  - Der Host nimmt am oberen Ständer einen Schlitten, beide Clients sehen ihn in `sleds` und hören den Sound.
  - Abfahrt nach Westen mit 31 bis 32 km/h, die Spur bleibt gerade. Absteigen gibt den Schlitten zurück.
  - Der Gast nimmt unten einen. In der Vorbereitung darf er weiterfahren, mit dem Wettbewerb endet die Fahrt für alle.
- `release_network.py`, `world_network.py`, `nordwiese_network.py`, `festive_network.py`, `workshop_network.py`, `plaza_network.py`, `parcours_network.py`, `arena_network.py`, `social_network.py`, `chaos_network.py`, `team_network.py`: bestanden.
- `chaos_load.py`: 100 Clients, 6 s, min./Median 48/48 Snapshots, Median-Intervall 138 ms, 91,52 MB, alle erwarteten Soundereignisse.
- `compression_load.py --seconds 10` (wie in der CI): 99 Gzip- und 1 Legacy-Client, min./Median 80/80 Snapshots, Median 137 ms, p95 154 ms. 160,41 MB dekodiert, 48,08 MB übertragen (70,0 % weniger).
- **Vergleich mit rc.16:** Diese beiden Werte lagen höher als im rc.16-Protokoll. Deshalb liefen beide Tests auf rc.16 (`d7e1ba4`) und rc.17 direkt nacheinander, zweimal:

  | Test | rc.16 | rc.17 |
  |---|---|---|
  | Chaos (Median) | 114 und 112 ms | 124 und 117 ms |
  | Gzip (Median) | 136 und 122 ms | 113 und 110 ms |

  Die Unterschiede liegen im Rauschen des Rechners, rc.17 ist nicht langsamer. Während der Suite lief noch eine Babylon-Vorschau im Browserfenster.
- `voice_load.py`: 100 Spiel- und 100 Voice-Verbindungen, Audioframes min./Median 603/689, mindestens 35 Spiel-Snapshots, Median 110 ms.
- `world_load.py` (jetzt mit Rodelhang), je 100 Bots über 8 s:

  | Szene | Snapshots min./Median | Intervall Median | Intervall max. |
  |---|---|---|---|
  | Baum mit allen Lichterstufen und dem Stern auf dem Feld | 65/65 | 123 ms | 156 ms |
  | Fabrik | 63/63 | 136 ms | 159 ms |
  | Bäckerei | 63/63 | 138 ms | 156 ms |
  | Schneeballschlacht mit 16 Zielscheiben und halb zerstörten Burgen | 65/65 | 122 ms | 158 ms |
  | Eisbahn mit 4 Kometen, alle auf dem Eis | 64/65 | 114 ms | 157 ms |
  | Schatzsuche mit 5 Truhen, alle in den Suchkreisen | 64/65 | 124 ms | 156 ms |
  | Hürdenlauf, alle laufen ohne Sprung gegen die Hürden | 64/64 | 134 ms | 156 ms |
  | Schätzfrage, alle 100 dicht auf dem Zahlenstrahl | 64/64 | 136 ms | 155 ms |
  | **Neu: Lobby, alle 100 auf Schlitten am Rodelhang, lenken und sprinten** | 67/67 | 109 ms | 155 ms |

- `load_test.py --seconds 30` gegen einen frisch gestarteten Server: bestanden. Min./Median 230/234 Snapshots je Client, 399,97 MB, Host-Intervall Median 136 ms, max. 165 ms (rc.16: 136/163 ms).
- `sfx_browser.py`: alle 41 Effekte bestanden (40 bisherige plus Schlitten).
- `browser_smoke.py` (Babylon): bestanden (1 von 1).
- `voice_browser.py`: bestanden (Mikrofon-Worklet, 56 weitergeleitete Frames, Stummschalten einzeln und alle).
- `python -m compileall`, `node --check` aller Client-Module einschließlich `rodel.js` und `village.js`, `validate_template.py`: bestanden.
- Statische Welt: 110.351 Dreiecke, 331.053 Ecken (Budget unter 350.000, unverändert).

## Sichtprüfung (neu in rc.17)

Babylon.js mit Grafikkarte im Browserfenster der Desktop-App, über eine lokale Vorschauseite mit gesetzten Wichteln (nicht Teil des Pakets):

- **Dorf:** Fachwerk, Fensterläden, Blumenkästen, Türkränze, Girlanden, verschneite Schindeldächer mit Eiszapfen, Giebel und Schornsteine an allen sechs Häusern, Schilder mit Symbolen. Backstube und Fabrik mit Schindeldach, Symbolen und Kränzen. Die Scheiben leuchten weiter.
- **Rodelhang:** Hang mit Startbogen, Laternen, Stangen, Kufenspuren, Ständern und Schild, frei von Bahn, Randpfosten und Wurffeld. Wichtel sitzen im Schlitten, der Schlitten neigt sich mit dem Hang.
- **Wichtel:** fröhliche, überraschte, zwinkernde, frierende und benommene Gesichter. Ein umgeboxter Wichtel liegt flach auf dem Rücken.
- **Kompatibilitätsrenderer** (Chromium ohne WebGL, Raum über einen Testserver): Hinweis am oberen Ständer, Fahrt bergab mit „🛷 30 km/h“ und Verfolgerkamera, Schlitten mit Fahrer, Fachwerk aus der Nähe, keine Fehler in der Konsole.
- **Dabei nachgebessert:** Die Schilder hatten zu wenig Kontrast und bekamen ein helleres Brett. Die ersten Vorschau-Wichtel schauten weg, das lag an der Vorschauseite, nicht am Spiel.

## Durch die neuen Tests gefunden und behoben

- **Hang auf der Bahn:** Der erste Entwurf nahm die Bahn als ±3,25 m breit an, sie ist aber ±6,5 m breit (`TRACK.width` ist die halbe Breite). Dadurch lagen Rücken und Ecken des Hangs auf der Innenseite der Ostkurve, und die Abfahrt reichte bis an die 50-m-Marke des Wurffelds.
  - Jetzt ist der Hang kleiner (3,6 statt 4,5 m hoch, 16 statt 22 m Abfahrt) und liegt zwischen Wurffeld und Ostkurve. Der obere Ständer, die Laternen und der Startbogen sind mitgewandert, zwei Tannen ebenfalls.
  - `test_rc17.py` und `rodel.test.js` sichern das ab.
- **Sprung beim Sturz:** Beim Aufschlag federte der Körper mit `cos` nach und sprang dabei um 0,12 rad zurück. Jetzt beginnt das Nachfedern flach (`sin`). Gefunden durch den Test in 5-ms-Schritten.
- **Weltbudget:** Mit den neuen Häusern lag die statische Welt zuerst bei rund 139.000 Dreiecken und damit über dem Budget von `world.test.js`. Das Budget wurde nicht angehoben. Stattdessen fallen verdeckte Flächen weg (Deckel in Stämmen, Tannen und Pfosten), Hang und Schindeln sind gröber.

## Offen und Freigabegrenzen

- **Docker-Image und Unraid für rc.17 sind noch offen.** Der erste Lauf auf `main` schlug im Browser-Test fehl (siehe Nachtrag oben), das Image wurde nicht veröffentlicht. Bitte vor dem Unraid-Update den grünen Lauf auf `main` nach dem Korrektur-PR abwarten.
- **Spielgefühl:** Hanggröße, Zug, Haftung und Tempo der Schlitten sowie Häufigkeit der Leerlaufaktionen sind nur mit Bots und Tests geprüft. Die Zahlen stehen in `scripts/make_world.py` (`sledding`) bzw. `public/avatar.js`.
- **Viele echte Spieler:** 100 Wichtel auf Schlitten am Hang sind im Lasttest geprüft, im Bild nur wenige. Schlitten sind nicht begrenzt, Ständer gibt es vier.
- **Grafikleistung:** Das Dorf hat mehr Geometrie bei gleichem Budget. Auf schwächeren Grafikkarten nicht geprüft.
- Hörtest des neuen Sounds offen. Firefox und Safari nicht geprüft. 100 echte Spieler bleiben offen.
- `ui_isolated.py` ist nicht Teil der CI und bricht seit rc.8 beim Laden ab (siehe rc.13). Unverändert.

## Frühere Freigabe: rc.16 (04.12.2026)

- Lokal unter Windows 11: Python 327/327, JavaScript 126/126, alle Netzwerk-, Last- und Browsertests bestanden.
- Sichtprüfung mit Grafikkarte: Tempo-Bonus, Zahlenstrahl mit Lösungsstern, Schneeburgen mit beschädigten und eingestürzten Blöcken.
- GitHub Actions nach dem Merge von Pull Request #12 (Merge-Commit `d7e1ba4`, Lauf [47436134610](https://github.com/McHusky/nordpol-chaos/actions/runs/47436134610)): grün, `latest` veröffentlicht. Unraid: noch keine Rückmeldung.
- Rollback-Ziel für rc.17: `ghcr.io/mchusky/nordpol-chaos:sha-d7e1ba4f6ae3883549ddc49bbe8f46f088256282`.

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
