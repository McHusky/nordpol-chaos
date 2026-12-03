# Testprotokoll – 1.0.0-rc.10 Look & Feel

Lokaler Lauf am 03.12.2026 unter Windows 11 (Python 3.13, Node 24, Playwright 1.57.0 mit dem mitgelieferten Chromium, Babylon.js 9.38.0 und die Schriften lokal vendort). Netzwerk-, Last- und Browsertests liefen wie in der CI gegen frisch gestartete Server (`MAX_ROOMS=1`). GitHub Actions für den rc.10-Pull-Request, das Docker-Image und Unraid sind zum Zeitpunkt dieses Protokolls nicht geprüft.

## Lokale Ergebnisse

- Python: **115/115**, `tests/clock_boundaries.py` bestanden (115 Tests bei 46 ungünstigen Uhrwerten). rc.10 ändert den Server nicht.
- JavaScript: **66/66** (59 bisherige plus 7 neue in `tests/look.test.js`):
  - Pflaster flach, auf dem Platz und unter Kontaktschatten (7,5 cm) und Fußspuren (7 cm); die alten Fliesenfarben kommen auf dem Platz nicht mehr vor.
  - Baumhülle passt zu den Kugelplätzen aller fünf Bänder; 50 Astspitzen; Stern als Leuchtgeometrie.
  - `vivid()` sättigt kräftige Farben, lässt Warmweiß, Schwarz und alle Positionen unverändert; der Baum trägt Lampen in mindestens sechs Farben.
  - Dämmerungspalette gesättigt, Lichtbudget und Belichtung aller Tageszeiten im Rahmen.
  - Haare am Hinterkopf für alle sechs Hauttöne; Beine, Mantel, Umhang und Schürze ohne Kastenformen. Gegenprobe mit den rc.9-Modellen: 36 %, 28 %, 22 % und 100 % flache Kastenflächen, der Test schlägt dort an.
  - Schriften fest versioniert, `vendor.mjs` kopiert Schrift und Lizenz, `@font-face` lokal mit `font-display:swap` und Systemschrift als Rückfall, keine externen Hosts, Glasunschärfe nur auf „Hoch“.
  - HUD: alle Bedienelemente der Tests, beide Grafik- und Tonregler, vier Emote-Knöpfe, alle 19 Tastenbelegungen, Einklappen per Klasse und Speicherung.
- `release_network.py`, `team_network.py`, `world_network.py`, `social_network.py`, `chaos_network.py`: bestanden.
- `chaos_load.py`: 100 Clients, 6 s, min./Median 50/50 Snapshots, Median-Intervall 111 ms, 93,16 MB, alle erwarteten Soundereignisse.
- `compression_load.py --seconds 20`: 99 Gzip- und 1 Legacy-Client, min./Median 165/165 Snapshots, Median 111 ms, p95 156 ms; 319,84 MB dekodiert gegenüber 95,31 MB übertragen (70,2 % weniger).
- `voice_load.py`: 100 Spiel- und 100 Voice-Verbindungen, Audioframes min./Median 602/688, mindestens 36 Spiel-Snapshots, Median 112 ms.
- `world_load.py`: Baum min./Median 65/66 Snapshots, Median 112 ms, max. 157 ms; Fabrik 65/65, Median 125 ms, max. 159 ms.
- `load_test.py --seconds 30` gegen einen frisch gestarteten Server: bestanden; min./Median 241/244 Snapshots je Client, 410,88 MB, Host-Intervall Median 115 ms, max. 158 ms (rc.9: 137/163 ms).
- `sfx_browser.py`: alle 19 Effekte bestanden.
- `browser_smoke.py` (SwiftShader, 1280×800): **4 von 4** bestanden (ein Lauf in der Gesamtrunde, drei Wiederholungen auf frischen Servern), 7–8 FPS. Neu geprüft: beide Schriften geladen, Steuerungshilfe ein- und ausklappen samt Speicherung, Texturkoordinaten von Lichthof und Lichtkegel, Nordlicht-Verlauf, Tone-Mapping, Medaillen in der Gesamtwertung.
- `voice_browser.py`: bestanden (Mikrofon-Worklet, 56 weitergeleitete Frames, Stummschalten einzeln und alle).
- `python -m compileall`, `node --check` aller Client-Module, `validate_template.py`: bestanden.

## Sichtprüfung und Leistung (neu in rc.10)

Grafikkarte über Playwright-Chromium (Direct3D 11), Fenster 1600×900:

- **Sichtprüfung** in einer Lobby mit fünf Wichteln auf „Hoch“, Dämmerung, Nacht und Tag einzeln erzwungen. Lichterketten leuchten in ihren Farben, Lichtkegel unter Laternen und am Baum sind sichtbar, Pflaster, Baum und Wichtel bleiben in allen drei Paletten gut lesbar. Im Spiel 60 FPS (Bildwiederholrate). Vorher/Nachher: `preview/rc9-lobby-before.jpg` und `preview/rc10-lobby.jpg`, Dorf zur blauen Stunde: `preview/rc10-village.jpg`.
- **Leistung:** Startmenü-Szene ohne Bildratenbremse, je Stufe der Median aus 6 Sekunden, zwei abwechselnde Runden gegen einen rc.9-Server aus `eb24f34`:

| Stufe | rc.9 | rc.10 | Mehrkosten pro Bild |
|---|---|---|---|
| Niedrig | 4.168–4.197 FPS | 3.940–3.949 FPS | +0,014 ms (rund 6 % weniger FPS) |
| Mittel | 2.816–2.831 FPS | 2.725–2.732 FPS | +0,012 ms (rund 3 %) |
| Hoch | 2.681–2.683 FPS | 2.556–2.572 FPS | +0,017 ms (rund 4 %) |

Die Werte sind nur im Vergleich aussagekräftig: starke Desktop-Grafikkarte, ohne sichtbares Fenster, nur die Menüszene. Ein Bild bei 60 Hz hat 16,7 ms; die Mehrkosten liegen darunter um den Faktor 1.000. Auf schwächeren Rechnern ist das nicht gemessen.
- Bekannt, nicht neu: Stehen zwei Wichtel exakt übereinander (etwa direkt nach dem Beitritt), überlappen ihre Namensschilder. Die Platzierung der Schilder hat rc.10 nicht verändert.

## Offen und Freigabegrenzen

- **GitHub Actions, Docker-Image und Unraid für rc.10 sind noch nicht gelaufen.** Bitte vor dem Unraid-Update den Lauf auf `main` abwarten. Der Image-Test lädt dort zum ersten Mal die Schriften aus dem Container.
- **Nur auf einem starken Desktop angesehen.** Wie die neue Optik auf schwächeren Laptops und integrierter Grafik wirkt und läuft, ist offen. „Niedrig“ verzichtet weiterhin auf Glow, Schatten und Glasunschärfe.
- Firefox und Safari nicht geprüft. Das automatische Vergrößern des Gastgeber-Panels nach dem Einklappen nutzt `:has()` (Firefox ab 121); ältere Browser behalten die kleinere Höhe und scrollen.
- Spielgefühl, Hörtest und 100 echte Spieler bleiben wie bei rc.9 offen.
- `ui_isolated.py` wurde nicht ausgeführt (fester Linux-Pfad zu Chromium im Skript); er ist auch nicht Teil der CI.

## Frühere Freigabe: rc.9 (03.12.2026)

Lokal unter Windows 11: Python 110/110 (nach der Zeitgrenzen-Korrektur 115/115), JavaScript 59/59, alle Netzwerk-, Last- und Browsertests bestanden (`browser_smoke.py` 4 von 4). Der erste Lauf auf `main` nach Pull Request #4 scheiterte an einem alten Gleitkommafehler bei Zeitgrenzen (Lauf [47080871811](https://github.com/McHusky/nordpol-chaos/actions/runs/47080871811)); behoben mit Pull Request #5, seitdem prüft `tests/clock_boundaries.py` das in der CI. GitHub Actions nach dem Merge von Pull Request #5 (Merge-Commit `eb24f34`, Lauf [47087940440](https://github.com/McHusky/nordpol-chaos/actions/runs/47087940440)): grün, `latest` veröffentlicht. Rollback-Ziel für rc.10: `ghcr.io/mchusky/nordpol-chaos:sha-eb24f3419ac2958b35bd7751ca3f132bd181fa18`.

## Frühere Freigabe: rc.8 (03.12.2026)

Lokal unter Windows 11: Python 92/92, JavaScript 54/54, alle Netzwerk-, Last- und Browsertests bestanden (`browser_smoke.py` nach der Korrektur der Mützenprüfung 6 von 6). GitHub Actions nach dem Merge von Pull Request #3 (Merge-Commit `1da10e0`, Lauf [47064377113](https://github.com/McHusky/nordpol-chaos/actions/runs/47064377113)): grün, `latest` veröffentlicht. Rollback-Ziel für rc.9: `ghcr.io/mchusky/nordpol-chaos:sha-1da10e017ce845e0dc7d1fb84d825dd20ced4d93`.

## Frühere Freigabe: rc.7 (03.12.2026)

Lokal unter Windows 11: Python 68/68, JavaScript 38/38, alle Netzwerk-, Last- und Browsertests bestanden (`browser_smoke.py` 6 von 7 Läufen, siehe rc.7-Handover). Echte Babylon-Darstellung mit GPU sichtgeprüft, 80 Wichtel bei 240 FPS auf einem starken Desktop.

GitHub Actions nach dem Merge von Pull Request #1 (Merge-Commit `c3c195a`, Lauf [46997167154](https://github.com/McHusky/nordpol-chaos/actions/runs/46997167154), Ubuntu 24.04): komplett grün. `load_test.py` gegen den Container: Host-Intervall Median 100 ms, max. 106 ms. Veröffentlicht als `ghcr.io/mchusky/nordpol-chaos:latest` und `:sha-c3c195aef91419fe06dc7ba13af482ca51b3fda6`, Digest `sha256:8f68789b55bacb146c29c2646076f840f71e8ae31ab95f74b4066caa7bfa8ad6`. Das ist das Rollback-Ziel für rc.8.
