# Update auf Nordpol Chaos 1.0.0-rc.18 – Lichterdorf & Party-Gaudi

Das Update baut auf rc.17 auf. Was rc.17 gebracht hat, steht im [Changelog](CHANGELOG.md).

rc.18 ist ein großes Update aus sechs Teilen:
- Fenster, die nicht mehr durch Wände leuchten, und mehr Licht im Dorf
- begehbare Wichtelstube und Café, Marktbuden und Wegweiser
- Party-Gaudi
- Schneeballschlacht 2.0
- Bonus-Ereignisse
- Technik (kleinere Snapshots, neuer Lasttest)

1. Pull Request `rc18-claude` → `main`. Wunschgemäß merge ich ihn selbst, aber nur, wenn alle Prüfungen grün sind: der Test-Job und der Image-Test.
   - Neue Dateien:
     - `public/rooms.js` (Wichtelstube und Café)
     - `public/gaudi.js` (Kanone, Glatteis, Doppelsitzer)
     - `public/snowfight.js` (Power-ups, Burg)
     - `public/bonus.js` (Bonus-Ereignisse)
     - Die Tests `tests/rc18.test.js`, `tests/gaudi.test.js`, `tests/snowfight.test.js`, `tests/bonus.test.js`, `tests/test_rc18.py` und `tests/party_load.py`.
   - `world-layout.json` und `world-layout.js` sind neu erzeugt (`scripts/make_world.py`). Neu sind:
     - Räume mit Türlücke
     - Marktbuden und Wegweiser
     - die Abschnitte `gaudi` und `bonus`
     - `snowfight.powerups` und `snowfight.castle`
   - Der Workflow führt zusätzlich `tests/party_load.py` aus (eine ganze Partie mit 100 Clients) und prüft die Syntax der vier neuen Module. Das Zeitlimit des Test-Jobs steigt von 10 auf 15 Minuten.
   - Keine neuen Abhängigkeiten, keine neuen Dateien von Dritten. Alle Modelle sind prozedural, alle neuen Sounds synthetisch.
2. GitHub Actions auf `main` abwarten. Erst wenn alle Tests grün sind, wird das Image veröffentlicht.
3. Laufende Partien beenden, den Unraid-Container aktualisieren und den Browser vollständig neu laden. Im Startmenü steht dann `v1.0.0-rc.18`.
   - Image (`ghcr.io/mchusky/nordpol-chaos:latest`), Ports und Template-Einstellungen bleiben gleich. Es gibt keine neuen Umgebungsvariablen.
   - Im Template ändert sich nur der Beschreibungstext. Ein erneuter Import ist nicht nötig.
   - Ein Neustart beendet laufende Partien.
   - **Alle Gäste müssen neu laden.** Die Spielerzeilen der Snapshots sind kürzer: Ein rc.17-Client würde Namen und Aussehen zwischen den vollen Listen verlieren.

## Was du direkt ausprobieren kannst

- **Fenster und Licht:** Abends im Dorf hinter ein Haus gehen. Die Fenster der Vorderseite scheinen nicht mehr durch die Rückwand. Ihr Licht fällt weich auf Wand und Schnee, aus den Schornsteinen steigt Rauch (Grafik mittel oder hoch).
- **Wichtelstube und Café:** Die beiden Häuser links und rechts am Südende des Dorfplatzes haben eine Tür. Drinnen verschwindet das Dach.
  - In der Wichtelstube: Kamin, Bänke zum Feuer (C zum Sitzen) und ein Lebkuchentisch.
  - Im Café: [ E ] an der Theke gibt Kakao.
- **Marktbuden und Wegweiser:** Auf dem Weihnachtsmarkt und an den Kreuzungen. Die Schilder sind von beiden Seiten lesbar.
- **Party-Gaudi** in Lobby oder Vorbereitung:
  - Zu dritt nebeneinander dasselbe Emote drücken (zum Beispiel 3): Gruppentanz mit Konfetti.
  - Jemand fährt Schlitten, ein Zweiter drückt daneben [ E ]: Doppelsitzer.
  - Über die bläulichen Eisflächen auf den Wegen rennen.
  - Auf dem Dorfplatz an der rot-weißen Kanone [ E ] drücken.
- **Schneeballschlacht:** Die Disziplin Schneeballschlacht starten (Rundenplan „Eigene Auswahl“). Power-ups liegen mit goldenem Ring im Schnee. Mit Teams steht vor dem Baum die Burg mit Fahne.
- **Bonus-Ereignisse:** Sie kommen zufällig mitten in einer Disziplin. Das Banner unter der Rundenanzeige sagt, welches gerade läuft.

## Betrieb und Tests

Server und Client haben neue Snapshot-Felder (`powerups`, `castle`, `bonus`, `bonusGifts`, `cannon`) und kürzere Spielerzeilen. Ältere Clients sollten deshalb nicht mitspielen. Externe Dienste werden nicht genutzt.

Leistung:
- Snapshots sind im Lasttest mit 100 Clients rund 20 % kleiner (14,4 statt 18,1 kB).
- Der neue Lasttest spielt eine ganze Partie mit 9-Sekunden-Runden durch alle elf Disziplinen. Jeder Client bekam dabei mindestens 8 Snapshots pro Sekunde, die längste Lücke war 163 ms.
- Die Dorfgeometrie bleibt unter dem Budget für statische Ecken (rund 347.000 von 350.000).

`TEST_RESULTS.md` trennt lokal nachgewiesene Ergebnisse von offenen Prüfungen. Unraid und schwächere Grafikkarten sind offen.

Rollback: das rc.17-Image `ghcr.io/mchusky/nordpol-chaos:sha-3b76044633cdf71b70e7b9c509a0ccb1b8307294` (GitHub-Actions-Lauf 47463297791 auf `main`, grün).
