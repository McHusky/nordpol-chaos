# Update auf Nordpol Chaos 1.0.0-rc.14 – Lichterbaum & Schneeballkönig

Das Update baut auf rc.13 auf (Zweig `rc14-claude`, Pull Request nach `main`). Was rc.13 gebracht hat, steht im [Changelog](CHANGELOG.md).

1. Pull Request `rc14-claude` → `main` prüfen und mergen.
   - Neue Dateien:
     - `public/plaza.js` mit Texten, Hinweisen, Modellen und Animationen für Baum und Schneeballschlacht.
     - Die Tests `tests/test_rc14.py`, `tests/plaza.test.js` und `tests/plaza_network.py`.
   - `world-layout.json` und `world-layout.js` sind neu erzeugt (`scripts/make_world.py`). Alle neuen Zahlen stehen unter `treefest` und `snowfight`, Gebäude und Stationen sind unverändert.
   - Der Workflow führt zusätzlich `tests/plaza_network.py` aus und prüft die Syntax des neuen Moduls.
   - Keine neuen Abhängigkeiten, keine neuen Dateien von Dritten. Alle Modelle sind prozedural, alle neuen Sounds synthetisch.
2. GitHub Actions auf `main` abwarten. Erst wenn alle Tests grün sind, wird das Image veröffentlicht.
3. Laufende Partien beenden, den Unraid-Container aktualisieren und den Browser vollständig neu laden. Im Startmenü steht dann `v1.0.0-rc.14`.
   - Image (`ghcr.io/mchusky/nordpol-chaos:latest`), Ports und Template-Einstellungen bleiben gleich. Es gibt keine neuen Umgebungsvariablen.
   - Im Template ändert sich nur der Beschreibungstext (Lichterbaum und Schneeballkönig). Ein erneuter Import ist nicht nötig.
   - Ein Neustart beendet laufende Partien.
   - Alle Gäste müssen neu laden. Ein rc.13-Client kennt die neuen Snapshot-Felder und den Spitzenstern nicht und zeigt den Stern auf der Baumspitze immer.

## Was du direkt ausprobieren kannst

- **Baum schmücken:**
  - Über **Rundenplan → Eigene Auswahl** nur „Weihnachtsbaum schmücken“ anhaken und starten.
  - Die Tafel unten zeigt die Lichterstufe und wie viele Kugeln bis zur nächsten fehlen. Zu zweit sind es 10 Kugeln pro Stufe.
  - Bei jeder Stufe hängt eine neue Lichterkette am Baum, und jeder, der schon eine Kugel gebracht hat, bekommt +15.
  - Nach Stufe 3 erscheint weit draußen der Spitzenstern (Stern auf der Minimap). Mit E aufheben, zum Baum tragen und dort mit E aufsetzen: +50.
  - Goldene Kugeln liegen jetzt erst ab 40 m vom Baum, blaue ab 25 m.
- **Schneeballschlacht:** „Schneeballschlacht“ anhaken und starten.
  - Rund um den Platz klappen Holzwichtel mit Zielscheibe hoch. Ein Treffer bringt +5, ein goldener +15. Nach 9 s klappen sie weg und tauchen anderswo auf.
  - Wer mit mindestens 30 Punkten vorne liegt, trägt eine goldene Krone. Ein Treffer auf ihn bringt 25 statt 10 Punkte.
- **Ehrungen:** Im Finale gibt es drei neue Kategorien: Spitzenstern-Bringer, Zielscheiben-Ass und Königsjäger.

## Betrieb und Tests

Server und Client haben neue Spielregeln, einen neuen Gegenstand (`topstar`) und drei neue Snapshot-Felder (`treeFest`, `targets`, `snowKing`). Ältere Clients sollten deshalb nicht mitspielen. Externe Dienste werden nicht genutzt.

Leistung:
- Lokal liefen 100 Bots in der Schneeballschlacht mit 16 Zielscheiben so flüssig wie in den anderen Disziplinen (Median 115 ms zwischen Snapshots).
- Mit Grafikkarte waren Lichterketten, Stern, Zielscheiben und Krone flüssig. Der Software-Renderer ohne WebGL zeigt alles ohne Fehler.

`TEST_RESULTS.md` trennt lokal nachgewiesene Ergebnisse von offenen Prüfungen. Docker, Unraid und schwächere Grafikkarten sind offen.

Rollback: das rc.13-Image `ghcr.io/mchusky/nordpol-chaos:sha-880ebebefa05605c4a4e3a49e318ac3bd18485d9` (GitHub-Actions-Lauf 47392271987 auf `main`, grün).
