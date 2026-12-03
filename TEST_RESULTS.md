# Testprotokoll – 1.0.0-rc.8 Dorfleben

Die Abschnitte „Lokale Ergebnisse“ und „Echte Maus- und Spielprüfung“ stammen aus einem lokalen Lauf am 03.12.2026 unter Windows 11 (Python 3.13, Node 24, Playwright 1.57.0 mit dem mitgelieferten Chromium, Babylon.js 9.38.0 lokal vendort). Die Netzwerk-, Last- und Browsertests liefen wie in der CI jeweils gegen frisch gestartete Server (`MAX_ROOMS=1`). GitHub Actions für den rc.8-Pull-Request, das Docker-Image und Unraid sind zum Zeitpunkt dieses Protokolls nicht geprüft.

## Lokale Ergebnisse

- Python: **92/92** Regel- und Regressionstests (68 vorherige plus 24 neue in `tests/test_rc8.py`: Boxen mit Lag-Ausgleich 4, Marktstände 6, niedrige Hindernisse 6, goldene Glöckchen 4, Geschenkeregen 3, Annahme des Browsertests 1). Alle bisherigen Tests unverändert, inklusive Uhr, vier Spielzeiten und simuliertem Vierstunden-Ablauf.
- JavaScript: **54/54** Tests (38 vorherige plus 16 neue: `tests/input.test.js` 6 für Fernsteuerungs-Tasten, Maus-Ausreißerfilter, Klick-oder-Ziehen und die abgeschaltete Babylon-Eingabe; `tests/market.test.js` 6 für Stände, Erreichbarkeit, Vorhersage-Tempo, Waren, Vorhersage über niedrige Hindernisse und Glöckchen; `tests/breath.test.js` 4 für Atemwolken und fallende Geschenke). `tests/winter.test.js` prüft zusätzlich, dass beide Dorfmusik-Stücke mitgeliefert werden.
- `release_network.py`, `world_network.py`, `social_network.py`, `chaos_network.py`: bestanden.
- `chaos_load.py`: 100 Clients, 6 s, min./Median 53/53 Snapshots, Median-Intervall 108 ms, 94,53 MB, alle erwarteten Soundereignisse.
- `compression_load.py --seconds 20`: 99 Gzip- und 1 Legacy-Client, min./Median 161/161 Snapshots, Median 122 ms, p95 156 ms; 307,96 MB dekodiert gegenüber 93,66 MB übertragen (69,6 % weniger); private Krampus-Nachricht korrekt zugestellt.
- `voice_load.py`: 100 Spiel- und 100 Voice-Verbindungen, 8 synthetische Sprecher, 4 s; Audioframes min./Median 602/688, mindestens 36 Spiel-Snapshots, Host-Intervall Median 112 ms.
- `world_load.py`: 100 Clients je 8 s; Baum min./Median 66/66 Snapshots, Median 112 ms, max. 161 ms; Fabrik 64/64, Median 124 ms, max. 164 ms.
- `load_test.py --seconds 30` gegen einen frisch gestarteten Server: bestanden; min./Median 238/241 Snapshots je Client, 382,33 MB, Host-Intervall Median 137 ms, max. 162 ms. Hoststeuerung, Überlaufschutz, Reconnect, Stop und Reset bestanden. Die Intervalle liegen im selben Bereich wie rc.7 auf diesem Rechner (Windows-Timer, Testclients im selben Prozess); in der Linux-CI lag rc.7 bei 100 ms.
- `browser_smoke.py` (echter Babylon-Renderer, SwiftShader, zwei Browser, jetzt mit echten Mausereignissen): Vor der Korrektur scheiterten **3 von 6 Läufen** immer an derselben Stelle: beim Warten auf zwei sichtbare Mützen. Ursache war nicht rc.8, sondern der Test selbst. Er schaltet auf Grafik „Niedrig“, dort werden Wichtel ab 19 m Kameraabstand ohne Mütze gezeichnet, und der Gast startet zufällig auf dem Ring um den Baum bis zu ca. 25 m entfernt. Eine Simulation mit der echten Startfunktion ergibt rund 41 % Fehlschläge. Die Mützenprüfung läuft jetzt auf „Mittel“ (32 m) und schaltet danach zurück; die Bedingung selbst ist unverändert. **Danach 6 von 6 Läufen bestanden**, jeweils inklusive Mausprüfung („drag turns camera, click captures the mouse“), 7–8 FPS im Software-Rendering. Ein neuer Unit-Test hält die Annahme fest.
- `voice_browser.py`: bestanden (Mikrofon-Worklet, 57 weitergeleitete Frames, Einzel- und Gesamt-Stummschaltung).
- `sfx_browser.py`: alle **18** synthetischen Effekte (16 bisherige plus `treat` und `bell`) in Chromium berechnet, nicht still, endlich, Stereo und Headroom korrekt.
- `python -m compileall`, `node --check` aller Client-Module (jetzt inklusive `input.js` und `market.js`), `validate_template.py`: bestanden.

## Echte Maus- und Spielprüfung (neu in rc.8)

- **Ursache des Mausfang-Fehlers gefunden:** Babylon hängt beim Erzeugen der Szene eigene Eingabe-Handler an und bricht `pointerdown` ab. Dadurch kamen `mousedown`, `mouseup` und Mausbewegungen mit gedrückter Taste nie beim Spiel an: kein Mausfang per Klick, kein Wurf per Klick, kein Drehen per Ziehen. Seit rc.8 ist die Babylon-Szeneneingabe abgeschaltet. Nachgewiesen mit echten Playwright-Mausereignissen in Chromium: Beide Ereignisse kommen an, Ziehen mit gedrückter linker Taste dreht die Kamera, ein Klick fängt die Maus. Diese Prüfung ist jetzt fester Teil von `browser_smoke.py` und damit der CI.
- Im Browser-Bereich der Claude-Desktop-App verweigert die Umgebung den Mausfang grundsätzlich (`WrongDocumentError`). Dort erscheint wie vorgesehen der Hinweis, dass Ziehen die Kamera dreht. Der Fehler liegt an dieser Vorschau, nicht am Spiel; in Playwright-Chromium klappt der Mausfang.
- Im Browser-Bereich mit dem echten Babylon-Renderer geprüft: Marktstände mit Waren und Leckereien (Hinweis, Abklingzeit, Symbol am Namen), Sprung auf und über eine Bank, ein Glöckchen mit Hinweis „0/8“ angesteuert, Atemwölkchen als Instanzen in der Szene, Dorfmusik gestreamt (HTTP 206). Dass alle acht Glöckchen von einem begehbaren Platz erreichbar sind (das hohe nur mit Sprung oder von der Bank), sichern die Unit-Tests. Der Geschenkeregen wurde über die Servertests und die Fallanimation in `breath.test.js` geprüft, nicht live abgewartet.

## Offen und Freigabegrenzen

- **GitHub Actions, Docker-Image und Unraid für rc.8 sind noch nicht gelaufen.** Bitte vor dem Unraid-Update den Lauf auf `main` abwarten.
- **Kein menschlicher Hörtest.** Dorfmusik, `treat`- und `bell`-Sound wurden berechnet bzw. geladen, aber niemand hat die Mischung angehört.
- **Kein Test mit TeamViewer.** Die Überbrückung von Sofort-Tipps ist mit Unit-Tests abgesichert, nicht mit einer echten Fernsteuerung.
- Keine Messung auf schwachen Laptops oder integrierter Grafik. Die Atemwölkchen sind auf Niedrig abgeschaltet.
- 100 echte Spieler, 100 echte 3D-Browser, Internet-Latenz und eine vierstündige Echtzeitpartie bleiben ungeprüft. Empfohlene Reihenfolge wie bisher: 8–12 reale Spieler in 30 Minuten, dann 24–50, dann 100.
- `ui_isolated.py` wurde nicht ausgeführt (fester Linux-Pfad zu Chromium im Skript); er ist auch nicht Teil der CI.

## Frühere Freigabe: rc.7 (03.12.2026)

Lokal unter Windows 11: Python 68/68, JavaScript 38/38, alle Netzwerk-, Last- und Browsertests bestanden (`browser_smoke.py` 6 von 7 Läufen, siehe rc.7-Handover). Echte Babylon-Darstellung mit GPU sichtgeprüft, 80 Wichtel bei 240 FPS auf einem starken Desktop.

GitHub Actions nach dem Merge von Pull Request #1 (Merge-Commit `c3c195a`, Lauf [46997167154](https://github.com/McHusky/nordpol-chaos/actions/runs/46997167154), Ubuntu 24.04): komplett grün. `load_test.py` gegen den Container: Host-Intervall Median 100 ms, max. 106 ms. Veröffentlicht als `ghcr.io/mchusky/nordpol-chaos:latest` und `:sha-c3c195aef91419fe06dc7ba13af482ca51b3fda6`, Digest `sha256:8f68789b55bacb146c29c2646076f840f71e8ae31ab95f74b4066caa7bfa8ad6`. Das ist das Rollback-Ziel für rc.8.
