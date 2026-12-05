# Testprotokoll – 1.0.0-rc.18 Lichterdorf & Party-Gaudi

Lokaler Lauf am 05.12.2026 unter Windows 11:
- Python 3.13, Node 26
- Playwright 1.57.0 mit dem mitgelieferten Chromium
- Babylon.js 9.38.0, lokal vendort

Die CI-Folge lief Schritt für Schritt lokal nach. Netzwerk-, Last- und Browsertests liefen wie in der CI gegen frisch gestartete Server. Der Pull Request wird nur gemergt, wenn der Test-Job und der Image-Test auf GitHub grün sind. Unraid ist offen.

## Nachtrag 05.12.2026: Korrektur nach dem Merge

**Pull Request #15:** beide Prüfungen grün.
- Test-Job 7:50 min, Image-Test 6:20 min.
- Lasttest gegen das Image: 300/304 Snapshots, max. 109 ms.
- Gast nach 19,2 s in der Seite (rc.17: 26,1 s, Grenze 30 s).
- Gemergt als `5977fbb`.

**Lauf auf `main` (Actions-Lauf 47514445192):** brach nach 20 s im Test-Job ab, das Image wurde nicht veröffentlicht. Fehlgeschlagen ist `test_rc11.TreeToss.test_landing_scores_once_through_gain` mit `AssertionError: 40 != 120`.

Was die Untersuchung ergab:
- **Ursache:** Der Test fragte die Landung des zweiten Wurfs bei `t + 20.8` ab. Der Server legt sie auf `(t + 20) + 0.8`. Je nach Uhrwert des Rechners liegt die Abfrage um 2·10⁻¹³ s zu früh, dann zählt der Wurf im Test noch nicht.
- **Nachgestellt:** Der Test lief lokal mit 15.000 zufälligen Uhrwerten. Er schlug bei 2 Werten fehl, bei 2014,4378874634265 und 65504,735674803844, jeweils mit demselben Fehler wie in der CI.
- Der Fehler steckt seit rc.11 im Test. rc.18 hat ihn nicht verursacht. `clock_boundaries.py` fand ihn nicht, weil er nur Fristen der Form `(T + d) − T` prüft.
- Im Spiel ist das ohne Folgen: Eine Landung zählt höchstens einen Tick (50 ms) später.

Korrektur auf Zweig `rc18-fix-toss-clock`:
- Der Test fragt die Landezeit genau so ab, wie der Server sie berechnet. Er prüft zusätzlich, dass 10 ms vorher nichts zählt und die Abwurfzeit `t + 20.8` entspricht.
- Neu: `test_landing_scores_at_awkward_clock_values` fährt beide gefundenen Uhrwerte ab. Mit der alten Abfrage schlägt er an beiden fehl.
- Lokal: Python 384/384, `clock_boundaries.py` bestanden (384 Tests bei 64 Uhrwerten).
- **Breitere Suche:** Die ganze Unit-Suite lief an 250 zufälligen Uhrwerten zwischen 10 s und 5·10⁷ s ohne Fehler. Fälle, die so selten sind wie dieser (etwa 1 von 7.500), findet eine Stichprobe dieser Größe aber nicht sicher.

**Erster Lauf des Korrektur-PRs #16 (47516551712):**
- Der Test-Job war grün. Der Image-Test brach in `browser_smoke.py` ab: `#playlist` war nach Playwrights Voreinstellung von 5 s noch versteckt.
- Die Liste erscheint, sobald der Server die eigene Auswahl bestätigt. Der Nachrichten-Handler setzt sie, nicht der Bild-Takt. Lokal dauerte das 0,4 s.
- Der Lauf war insgesamt langsamer als der grüne Lauf von PR #15: bis „Mouse PASS“ 2:44 statt 1:55 min.
- Korrektur: Fünf Gastgeber-Steuerungen, die auf eine Serverantwort warten, nutzen jetzt dieselben 20 s wie die übrigen Serverantworten im Test (`ROUNDTRIP`): eigene Auswahl, Raumsperre, Spieldauer, Teams und Spielerliste. Die Prüfungen sind unverändert.
  - Der Test gibt aus, nach wie vielen Sekunden die Liste erschien.
  - `test_ci.py` prüft, dass diese Steuerungen die gemeinsame Wartezeit nutzen und sie bei 20 s bleibt.
- **Bildzeit mit Software-Grafik:** Lokal mit SwiftShader auf „niedrig“ braucht ein Bild in rc.18 rund 115–135 ms, in rc.17 85–100 ms. Auf „mittel“ sind es 215–235 statt 185 ms.
  - Gegenüber rc.17 kommen 13 Zeichenaufrufe dazu: Fenster, Lichtpfützen, Räume, Schilder, Kanone.
  - Das JavaScript pro Bild kostet gleich viel, der Hauptthread ist zu 97 % frei. Die Mehrzeit steckt im Rastern.
  - Keine der neuen Gruppen kostet einzeln messbar Zeit. Mit Grafikkarte ist das nicht gemessen.
- Lokal: `browser_smoke.py` bestanden (Liste nach 0,4 s, Gast nach 6,7 s), `test_ci.py` 5/5.
- Der zweite Lauf von PR #16 war grün. Der Nutzer hat PR #16 gemergt (`0cd49f5`).

**Zweiter Lauf auf `main` (Actions-Lauf 47519960943):**
- Der Test-Job war grün (7:45 min). Im Image-Test bestand der Lasttest (300/304 Snapshots, max. 107 ms).
- `browser_smoke.py` brach nach 2:06 min beim Winken des Gastgebers ab: `Host emote or cosmetics not synchronized`. Das Image wurde nicht veröffentlicht, `latest` bleibt rc.17.

Was die Untersuchung ergab:
- **Ursache:** Der Krampus kommt 70–130 s nach dem Öffnen des Raums und wirft den Wichtel um, den er fängt. Umgeworfen sperren Client und Server Winken und Hauen. Der Test drückt die Taste nur einmal, dieser Druck geht dann verloren.
  - Das ist seit rc.9 so. Die langsameren rc.18-Läufe erreichen das Winken jetzt in diesem Zeitfenster.
  - Andere Gründe sind ausgeschlossen: Kein Startpunkt liegt erhöht, und die Spielerliste schließt ohne Verzögerung.
- **Nachgestellt:** lokaler Server, auf dem der Krampus nach 1–2 s kommt und 900 s bleibt.
  - Bisheriger Test (Wartezeit schon 20 s): 1 von 3 Läufen scheiterte mit genau diesem Fehler.
  - Korrigierter Test: 4 von 4 Läufen bestanden.
- Die Verlangsamung durch Software-Grafik allein ließ sich lokal nicht nachstellen. Mit 8-facher CPU-Drosselung oder einer zusätzlichen Seite bestand auch der alte Test.

Korrektur auf Zweig `rc18-fix-smoke-waits`:
- Gastgeber und Gast schalten den Krampus mit ihrem eigenen Schalter ab, bevor sie beitreten (gespeicherte Einstellung `chaosScareOff`).
  - Neu geprüft: Der Schalter ist in der Spielerliste angehakt, und in keinem Snapshot jagt der Krampus den Gastgeber.
  - Fang, Schutz und Abschaltung prüfen weiter die Unit-Tests in `test_rc9.py` und `test_social.py`.
- Winken, Hupe, Hauen, Maus-Drehung, Klick und Seitwärtslaufen warten jetzt bis zu 20 s (`ROUNDTRIP`) statt fest höchstens 5 s. Die Prüfungen sind unverändert.
- `test_ci.py` prüft beides (7 Tests). Mit dem alten Browser-Test schlagen die beiden neuen Prüfungen fehl.
- Lokal: Python 387/387, JavaScript 179/179, `browser_smoke.py` gegen einen normalen Server bestanden (Gast nach 6,0 s, Liste nach 0,1 s).
- PR #17: beide Prüfungen grün. Gast nach 11,2 s in der Seite (gesehen nach 20,7 s), Liste nach 4,1 s. Der Nutzer hat PR #17 gemergt (`8186db4`).

**Dritter Lauf auf `main` (Actions-Lauf 47525284685):**
- Der Test-Job war grün (7:49 min). Im Image-Test bestand der Lasttest (300/304 Snapshots, max. 112 ms).
- `browser_smoke.py` brach nach 50 s ab: `guest.goto(…, wait_until='load')` meldete `Timeout 30000ms exceeded`. Das Image wurde nicht veröffentlicht, `latest` bleibt rc.17.

Was die Untersuchung ergab:
- **Ursache:** `game.js` baut die Babylon-Szene, während das Modul läuft. Erst danach kommen DOMContentLoaded und „load“.
- **Gemessen** mit SwiftShader, Gastgeber im Spiel, drei Gäste nacheinander:

  | Gast | Renderer | DOMContentLoaded | load |
  |---|---|---|---|
  | 1 | 7,1 s | 7,1 s | 9,8 s |
  | 2 | 5,3 s | 5,5 s | 5,5 s |
  | 3 | 4,4 s | 4,6 s | 4,6 s |

- Das Öffnen der Seite hing deshalb an Playwrights 30 s, gemessen von außen. Im grünen Lauf von PR #17 sah der Test den Gast erst nach 20,7 s.
- So war das schon in rc.17. Die Startzeit in der Seite für diesen Lauf ist unbekannt, weil der Test vor der Messung abbrach.

Korrektur auf Zweig `rc18-fix-page-open`:
- Host und Gast öffnen die Seite über `open_page()`. Das wartet bis zu 120 s (`STARTUP_WAIT`) wie die Renderer-Erkennung, bei einer Zeitüberschreitung mit denselben Startdiagnosen.
- Die Grenze bleibt 30 s für den Renderer, gemessen in der Seite. Neu ausgegeben: wann „load“ in der Seite kam.
- `test_ci.py` prüft, dass es nur diese eine Stelle zum Öffnen gibt und sie so lange wartet (8 Tests). Mit dem alten Browser-Test schlägt die neue Prüfung fehl.
- Lokal: Python 388/388, JavaScript 179/179, `browser_smoke.py` bestanden (Gast: Renderer nach 7,8 s, „load“ nach 8,0 s, gesehen nach 11,4 s).

## Lokale Ergebnisse

- **Python: 383/383.** Das sind 356 bisherige Tests und 27 neue in `tests/test_rc18.py`. Bestehende Tests wurden nicht gelockert.
- **`tests/clock_boundaries.py`:** bestanden, 383 Tests bei 64 ungünstigen Uhrwerten.
  - Im ersten Lauf schlug er fehl: Der neue Zielscheiben-Test hing vom Uhrwert ab. Ursache und Korrektur stehen unten unter „Gefunden und behoben“.
- **Neu in `tests/test_rc18.py`:**
  - **Räume:**
    - Wände wie im Browser, mit offener Türlücke. Durch die Tür kommt man hinein, durch die Wand nicht.
    - Die Möbel lassen einen Weg von der Tür zu den Leckereien frei. Die Bänke der Stube schauen zum Kamin.
    - Kakao an der Theke, Lebkuchen am Tisch. In den Räumen entstehen weder Geschenke noch Schnee noch Startplätze.
    - Wegweiser: Die Pfosten blockieren, lassen aber Wege und Rennstrecke frei.
  - **Party-Gaudi:**
    - Gruppentanz: Die Tänzer laufen im Takt, die Meldung kommt einmal.
    - Doppelsitzer: aufspringen, mitfahren, absteigen.
    - Glatteis: Die Flächen liegen auf den Wegen, man rutscht weiter.
    - Kanone: ein Fächer je Nachladezeit, nur in der freien Zeit.
  - **Schneeballschlacht 2.0:**
    - Power-ups: auf freiem Schnee, aufheben, schmelzen.
    - Riesenschneeball: stärker, Bonus, zwei Burgblöcke.
    - Dreifachwurf als Fächer. Die Schutzmütze fängt zwei Treffer.
    - König der Burg: Mehrheit, Gleichstand, einmal pro Sekunde, nur mit Teams.
    - Die Zielscheiben sind nie alle gleichzeitig weg, auch bei unregelmäßigen Ticks über zwei Minuten.
  - **Bonus-Ereignisse:**
    - Planung im Fenster vor dem Schlussspurt, nie im Quiz.
    - Die Goldene Minute verdoppelt die Punkte bis zu ihrem Ende.
    - Wind lenkt Schneebälle ab.
    - Geschenke fallen entlang der Flugbahn und zählen erst nach der Landung.
    - Eine Pause hält die Restzeit an, die Ergebnisse räumen auf.
  - **Kompakte Snapshots:** Zuerst geht die volle Liste raus, danach 0 für unveränderte Felder. Änderungen gehen sofort mit, die volle Liste alle paar Sekunden. Dazu kommt die Verdrahtung in Beitritt, Versand und CI.
  - **Spiegel im Browser:** Die Tabellen für Sitzplätze und Stände stimmen mit dem Server überein.
- **JavaScript: 179/179.** Das sind 146 bisherige Tests und 33 neue:
  - `tests/rc18.test.js` (16):
    - Jedes geschlossene Haus hat sechs Fenster. Scheiben und Vorhänge liegen nur in den Fenstern.
    - Die Verdecker füllen jedes Haus, ohne aus den Wänden zu ragen. Das Fensterlicht bleibt auf seiner Wand.
    - Babylon zeichnet die Scheiben ohne Bloom.
    - Laternen, Rauch, Backstube und Fabrik. Die Schneekappen der Berge flimmern nicht mehr.
    - Räume mit eigenem Dach-Mesh, Buden und Wegweiser.
    - Startqualität direkt im Renderer.
    - `restoreRoster` setzt Name und Aussehen wieder ein.
  - `tests/gaudi.test.js` (7): Kanone, Glatteis, Doppelsitzer und Tanz, Modelle und Verdrahtung.
  - `tests/snowfight.test.js` (6): Power-ups, Burg, die Mütze über der höchsten Wichtelmütze, Anzeigen, Sounds.
  - `tests/bonus.test.js` (4): Layout passend zur Flugbahn des Weihnachtsmanns, Fall der Geschenke, Banner, Sturm, Verdrahtung.
- Netzwerktests (`release`, `world`, `nordwiese`, `festive`, `workshop`, `plaza`, `parcours`, `arena`, `social`, `chaos`, `team`, `rodel`): alle bestanden.
- `chaos_load.py`: 100 Clients, 6 s, min./Median 50/50 Snapshots, Median-Intervall 112 ms, 80,28 MB, alle erwarteten Soundereignisse.
- `compression_load.py --seconds 10` (wie in der CI):
  - 99 Gzip- und 1 Legacy-Client, min./Median 81/81 Snapshots, Median 124 ms, p95 155 ms.
  - 143,56 MB dekodiert, 40,26 MB übertragen (72,0 % weniger; rc.17: 160,41 MB dekodiert).
- `voice_load.py`: 100 Spiel- und 100 Voice-Verbindungen, Audioframes min./Median 602/688, mindestens 36 Spiel-Snapshots, Median 111 ms.
- `world_load.py`, je 100 Bots über 8 s:

  | Szene | Snapshots min./Median | Intervall Median | Intervall max. |
  |---|---|---|---|
  | Baum | 67/67 | 109 ms | 161 ms |
  | Fabrik | 65/65 | 113 ms | 155 ms |
  | Bäckerei | 64/64 | 136 ms | 155 ms |
  | Schneeballschlacht | 65/65 | 111 ms | 159 ms |
  | Eisbahn | 64/64 | 136 ms | 160 ms |
  | Schatzsuche | 66/66 | 111 ms | 155 ms |
  | Hürdenlauf | 66/66 | 111 ms | 160 ms |
  | Schätzfrage | 65/65 | 114 ms | 161 ms |
  | Lobby, alle auf Schlitten am Rodelhang | 63/63 | 136 ms | 157 ms |

- **`party_load.py` (neu):**
  - Ablauf: 100 Clients spielen eine ganze Partie mit 9-s-Runden. Der Server wechselt selbst durch alle elf Disziplinen. Drei Bots trennen sich unterwegs und kommen mit ihrem Token zurück.
  - Ergebnis: 12 Runden in 101 s, jeder Client min./Median 8,0/8,1 Snapshots pro Sekunde. Median-Intervall 114 ms, längste Lücke 164 ms, 1.374 MB.
  - Alle drei Bonus-Ereignisse kamen vor. Die Partie endete im Finale.
  - Die Snapshots sind hier mit 16,9 kB größer als im Lasttest, weil alle Disziplinen mit Zielen, Geschenken und Effekten laufen.
- **`load_test.py --seconds 30`** gegen einen frisch gestarteten Server: bestanden.
  - Min./Median 232/236 Snapshots je Client, 340,42 MB (rc.17: 399,97 MB bei 230/234). Host-Intervall Median 136 ms, max. 161 ms (rc.17: 136/165 ms). 9 volle Spielerlisten in 30 s.
  - Gemessen mit demselben Lasttest: 14,4 statt 18,1 kB pro Snapshot (−20 %), weil Name und Aussehen nur noch bei Änderungen mitgehen.
- `sfx_browser.py`: alle 51 Effekte bestanden (41 bisherige und 10 neue).
- `browser_smoke.py` (Babylon): bestanden. Gastgeber nach 0,5 s in der Seite (gesehen nach 0,6 s), Gast nach 3,5 s (gesehen nach 6,4 s). Die Grenze liegt bei 30 s.
- `voice_browser.py`: bestanden (Mikrofon-Worklet, 57 weitergeleitete Frames, Stummschalten einzeln und alle).
- Statische Prüfungen: `python -m compileall`, `node --check` aller Client-Module einschließlich `rooms.js`, `gaudi.js`, `snowfight.js` und `bonus.js`, `validate_template.py`. Alle bestanden.
- Statische Welt: 346.689 Ecken (Budget unter 350.000, unverändert; rc.17: 331.053).

## Startzeit des Gastes in der CI

Im rc.17-Lauf auf `main` hatte der Gast den Renderer nach 26,1 s, gesehen nach 32,8 s (Grenze 30 s, gemessen wird der erste Wert). Der Gastgeber brauchte 1,3 s. Das ist knapp. Untersucht habe ich es lokal mit Software-Grafik:
- **Gast allein:** Renderer nach 1,8 s.
- **Gast mit Gastgeber daneben** (vierfache CPU-Drosselung): rund 12 s.
  - Die Zeit geht vor allem in Wartezeiten auf die Grafik.
  - Der Grund ist die Seite des Gastgebers, die gleichzeitig mit Software-Grafik zeichnet. Ein Bild dauert dort auf „niedrig“ rund 100 ms.
- **Grafikqualität direkt im Renderer (rc.18):** Median 8,37 → 7,97 s. Das liegt im Rauschen und ist keine echte Lösung.
- Der Test wurde nicht gelockert, die Grenze bleibt 30 s. Ob rc.18 in der CI darunter bleibt, zeigt erst der Image-Test im Pull Request. Liegt er darüber, wird nicht gemergt.

## Sichtprüfung

Babylon.js mit Grafikkarte im Browserfenster der Desktop-App, über einen lokalen Testserver mit Debug-Schaltern (nicht Teil des Pakets):
- **Fenster:** Vorher leuchteten die Fenster einer Wand durch die anderen Wände, in flachem, grellem Gelb. Jetzt verdecken die Wände die Fenster dahinter. Die Lichtpfützen fallen weich auf Wand und Schnee, der Rauch steigt aus den Schornsteinen.
- **Wichtelstube und Café:** Das Dach blendet drinnen aus. Kaminfeuer, Bänke, Theke, Hängelampen und Tische sind zu sehen.
  - Nachgebessert: Die Kuchenvitrine wirkte wie ein massiver Block und ist jetzt ein offener Rahmen.
- **Wegweiser und Buden:** Die Schrift ist von beiden Seiten lesbar.
- **Party-Gaudi:** Die Kanone feuert eine Salve, die Eisflächen sind auf den Wegen zu sehen, der Doppelsitzer fährt mit.
- **Schneeballschlacht:** Power-ups mit Ring, Burg mit Fahne in Teamfarbe.
  - Nachgebessert: Die getragene Schutzmütze steckte zuerst im Kopf. Jetzt schwebt sie darüber.
- **Bescherung:** Die Geschenke fallen aus dem Schlitten und liegen mit goldenem Ring auf dem Platz und auf der Minikarte. Der Sturm treibt den Schnee schräg in Windrichtung.

## Gefunden und behoben

- **Zielscheiben (seit rc.14):** Alle Zielscheiben starteten gleichzeitig und klappten deshalb alle 9 s gemeinsam weg.
  - Erste Korrektur: Die Scheiben starten versetzt.
  - Lücke darin: Ruckelnde Ticks verschieben den Rhythmus jeder Scheibe ein wenig, und über eine Runde liefen sie wieder zusammen. `clock_boundaries.py` fand das, weil der Test bei einem anderen Uhrwert fehlschlug.
  - Jetzt: Höchstens die Hälfte der Scheiben ist gleichzeitig weg. Klappt eine weitere weg, taucht die nächste wartende sofort auf. Jede Scheibe klappt weiter pünktlich zu ihrer Frist weg, so wie es `test_rc14.py` verlangt.
  - Der verschärfte Test prüft zwei Minuten mit unregelmäßigen Ticks. Ohne die Korrektur schlägt er sechsmal fehl.
- **Geschenke:**
  - Das Einsammeln löste zuerst den Spielzeug-Hinweis aus. Es hat jetzt einen eigenen Sound (`present`).
  - Zwei Geschenke ließen sich auf einmal greifen. Jetzt liegen sie mindestens 2 m auseinander.
- **Sturm:** Die Schneeflocken trieben zuerst gegen den Wind.
- **Kompatibilitätsrenderer:** Er teilte die Zeit für die Schneeballschlacht noch einmal durch 1000, deshalb standen Power-ups und Fahne dort still. Ein Test hält das jetzt fest.
- **Snapshots:** Platzhalter `null` kosten 4 Byte, `0` nur eines. Dadurch spart das Weglassen 20 statt 12,5 %.

## Offen und Freigabegrenzen

- **Docker-Image und Unraid:** Der Image-Test läuft im Pull Request auf Linux. Unraid ist offen.
- **Spielgefühl:** Häufigkeit und Stärke der Bonus-Ereignisse, Power-up-Takt, Burgpunkte, Kanone und Glatteis sind nur mit Bots und Tests geprüft. Die Zahlen stehen in `scripts/make_world.py` (`gaudi`, `bonus`, `snowfight`).
- **Grafikleistung:** Rauch, Lichtpfützen und Verdecker sind auf schwächeren Grafikkarten nicht geprüft. Rauch gibt es nur auf „mittel“ und „hoch“.
- **Ton:** Ein Hörtest der zehn neuen Sounds ist offen. Firefox und Safari sind nicht geprüft. 100 echte Spieler bleiben offen.
- `ui_isolated.py` ist nicht Teil der CI und bricht seit rc.8 beim Laden ab (siehe rc.13). Unverändert.

## Frühere Freigabe: rc.17 (05.12.2026)

- Lokal unter Windows 11: Python 356/356, JavaScript 146/146, alle Netzwerk-, Last- und Browsertests bestanden. Sichtprüfung von Fachwerkdorf, Rodelhang und Wichtelgesichtern mit Grafikkarte.
- Der erste Lauf auf `main` (47444105131) brach im Browser-Test ab. Die Korrektur `rc17-fix-startup` misst den Start in der Seite und lässt den Image-Test schon im Pull Request laufen.
- GitHub Actions nach dem Merge von Pull Request #14 (Merge-Commit `3b76044`, Lauf [47463297791](https://github.com/McHusky/nordpol-chaos/actions/runs/47463297791)): grün, `latest` veröffentlicht. Unraid: noch keine Rückmeldung.
- Rollback-Ziel für rc.18: `ghcr.io/mchusky/nordpol-chaos:sha-3b76044633cdf71b70e7b9c509a0ccb1b8307294`.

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
