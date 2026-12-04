# Update auf Nordpol Chaos 1.0.0-rc.13 – Backstube & Werkstatt

Das Update baut auf rc.12 auf (Zweig `rc13-claude`, Pull Request nach `main`). Was rc.12 gebracht hat, steht im [Changelog](CHANGELOG.md).

1. Pull Request `rc13-claude` → `main` prüfen und mergen.
   - Neue Dateien:
     - `public/workshop.js` mit Gegenständen, Backzeiten, Punkten, Hinweisen, Modellen und den Fabrikwichteln.
     - Die Tests `tests/test_rc13.py`, `tests/workshop.test.js` und `tests/workshop_network.py`.
   - `world-layout.json` und `world-layout.js` sind neu erzeugt (`scripts/make_world.py`):
     - Bäckerei mit 12 Stationen statt 3.
     - Fabrik mit drei farbigen Packtischen und zwei Werkbänken; die Stationen `wrap` und `wrap2` gibt es nicht mehr.
     - Alle Zahlen stehen unter `bakery` und `factory`.
   - Der Workflow führt zusätzlich `tests/workshop_network.py` aus und prüft die Syntax des neuen Moduls.
   - Keine neuen Abhängigkeiten, keine neuen Dateien von Dritten. Alle Modelle sind prozedural, alle neuen Sounds synthetisch.
2. GitHub Actions auf `main` abwarten. Erst wenn alle Tests grün sind, wird das Image veröffentlicht.
3. Laufende Partien beenden, den Unraid-Container aktualisieren und den Browser vollständig neu laden. Im Startmenü steht dann `v1.0.0-rc.13`.
   - Image (`ghcr.io/mchusky/nordpol-chaos:latest`), Ports und Template-Einstellungen bleiben gleich. Es gibt keine neuen Umgebungsvariablen.
   - Im Template ändert sich nur der Beschreibungstext (Backstube und Werkstatt). Ein erneuter Import ist nicht nötig.
   - Ein Neustart beendet laufende Partien.
   - Alle Gäste müssen neu laden. Ein rc.12-Client versteht die neuen Gegenstände, Bestellungen und Fließband-Zeilen nicht.

## Was du direkt ausprobieren kannst

- **Plätzchen backen:**
  - Über **Rundenplan → Eigene Auswahl** nur „Plätzchen backen“ anhaken und starten.
  - Links im Regal Teig holen, am Tisch in der Mitte ausstechen und das Blech in einen der drei Öfen hinten schieben.
  - Während es backt, schon den nächsten Teig holen. Der Ofen zählt im HUD mit, ein Ton meldet „goldbraun“.
  - Rechts verzieren und vorne an einer der beiden Abgaben abliefern.
  - Wer eine offene Bestellung genau trifft, bekommt bis zu 40 Punkte pro Blech. Wer zu lange wartet, sieht Rauch aus dem Ofen.
- **Geschenkefabrik:** „Geschenkefabrik“ anhaken und starten.
  - Spielzeug vom Band nehmen. Rauchendes, wackelndes Spielzeug ist kaputt: erst zur Werkbank zwischen den Bändern.
  - Danach an einem der Packtische hinten verpacken. Der Tisch bestimmt die Papierfarbe.
  - Abgeliefert wird vorne in der Zone dieser Farbe. Der Wunschzettel im HUD sagt, welches Spielzeug in welcher Farbe Extrapunkte bringt.
- **Fabrikwichtel:** An jedem Band legt ein Wichtel Spielzeug auf, ein anderer fängt am Ende auf, was niemand genommen hat.
- **Ehrungen:** Im Finale gibt es drei neue Kategorien: Meisterbäckerei, Wunscherfüller und Reparatur-Genie.

## Betrieb und Tests

Server und Client haben neue Spielregeln, neue Gegenstände, ein neues Snapshot-Feld (`orders`) und zwei zusätzliche Felder pro Fließband-Zeile. Ältere Clients sollten deshalb nicht mitspielen. Externe Dienste werden nicht genutzt.

Leistung:
- Die Bäckerei verteilt sich auf 12 Stationen, damit sich auch viele Wichtel nicht gegenseitig blockieren.
- Lokal liefen 100 Bots mit 200 Blechen und 8 Bestellungen so flüssig wie in der Fabrik (Median 136 ms zwischen Snapshots).
- Mit Grafikkarte waren Öfen, Feuerschein, Rauch und Spielzeug flüssig. Der Software-Renderer ohne WebGL zeigt Backstube und Werkstatt ohne Fehler.

`TEST_RESULTS.md` trennt lokal nachgewiesene Ergebnisse von offenen Prüfungen. Docker, Unraid und schwächere Grafikkarten sind offen.

Rollback: das rc.12-Image `ghcr.io/mchusky/nordpol-chaos:sha-de0532018a7f86ba785207ce822f8eeeeacdbb22` (GitHub-Actions-Lauf 47378181719 auf `main`, grün).
