# Update auf Nordpol Chaos 1.0.0-rc.11 – Nordwiese

Das Update baut auf rc.10 auf (Zweig `rc11-claude`, Pull Request nach `main`). Was rc.10 gebracht hat, steht im [Changelog](CHANGELOG.md).

1. Pull Request `rc11-claude` → `main` prüfen und mergen.
   - Neue Dateien: `public/nordwiese.js` (Bahn und Wurfplatz), `public/santa.js` (Weihnachtsmann, Rentiere, Schlitten, Tanne) sowie die Tests `tests/test_rc11.py`, `tests/nordwiese.test.js` und `tests/nordwiese_network.py`.
   - `world-layout.json`/`world-layout.js` sind neu erzeugt (`scripts/make_world.py`): Die Karte reicht weiter nach Norden, dazu Bahn, Wurfplatz, Tannenstapel und der Platz des Weihnachtsmanns.
   - Der Workflow führt zusätzlich `tests/nordwiese_network.py` aus und prüft die Syntax der beiden neuen Module.
   - Keine neuen Abhängigkeiten, keine neuen Dateien von Dritten. Alle Modelle sind prozedural, alle neuen Sounds synthetisch.
2. GitHub Actions auf `main` abwarten. Erst wenn alle Tests grün sind, wird das Image veröffentlicht.
3. Laufende Partien beenden, den Unraid-Container aktualisieren und den Browser vollständig neu laden. Im Startmenü steht `v1.0.0-rc.11`.
   - Image (`ghcr.io/mchusky/nordpol-chaos:latest`), Ports und Template-Einstellungen bleiben gleich; es gibt keine neuen Umgebungsvariablen. Im Template ändert sich nur der Beschreibungstext (elf Minispiele), ein erneuter Import ist nicht nötig.
   - Ein Neustart beendet laufende Partien.
   - Alle Gäste müssen neu laden: Ein rc.10-Client kennt die neuen Disziplinen und die größere Karte nicht.

## Was du direkt ausprobieren kannst

- **Weihnachtsmann:** Vom Dorfplatz nach Norden laufen, durch den Torbogen „NORDWIESE“. Gleich links dahinter steht der Weihnachtsmann mit seinem Schlitten und fünf Rentieren. Neben ihm E drücken: Er schenkt dir ein Geschenk (alle 45 Sekunden). Kurz vor jedem Geschenkeregen in der Lobby fliegt er über den Dorfplatz.
- **Rentierschlitten-Rennen:** Am schnellsten über **Rundenplan → Eigene Auswahl** nur „Rentierschlitten-Rennen“ anhaken und starten. Nach der Vorbereitung stehen alle in der Startaufstellung, nach „3 – 2 – 1 – LOS“ geht es los. W = Gas, A/D = lenken, Shift = schneller. Über die goldenen Pfeile fahren gibt Turbo; im Tiefschnee neben der Bahn wird es zäh.
- **Tannenbaum-Weitwurf:** Genauso einzeln starten. Hinter dem Wurfbereich am Tannenstapel mit E eine Tanne nehmen, zur roten Linie gehen (nicht drüber), F oder Maustaste halten und loslassen, wenn die Kraftanzeige voll ist. Wer beim Loslassen sprintet, wirft etwas weiter.
- **Klassische Partie:** Die 30-Minuten-Partie enthält jetzt beide neuen Disziplinen (Runde 2 und 5). Schneemann und Eis-Arena kommen dafür erst in längeren Partien oder über die eigene Auswahl vor.

## Betrieb und Tests

Server und Client haben neue Spielregeln und neue Felder im Snapshot (Countdown, Würfe, Flug des Weihnachtsmanns). Ältere Clients sollten deshalb nicht mitspielen. Externe Dienste werden nicht genutzt.

Leistung: Bis zu 40 nahe Schlitten werden mit Rentieren und Wichtel gezeichnet, weiter entfernte vereinfacht. Lokal mit Grafikkarte lief das Rennen mit 13 Schlitten auf „Hoch“ mit 240 FPS (Bildratenbremse des Browsers). Auf schwächeren Rechnern bleibt „Niedrig“ die richtige Wahl.

`TEST_RESULTS.md` trennt lokal nachgewiesene Ergebnisse von offenen Prüfungen. Docker, Unraid und schwächere Grafikkarten sind offen.

Rollback: das rc.10-Image `ghcr.io/mchusky/nordpol-chaos:sha-02873a33b530804a848fc7384b36053582eef0c9` (GitHub-Actions-Lauf 47100617833 auf `main`, grün).
