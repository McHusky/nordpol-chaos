# Update auf Nordpol Chaos 1.0.0-rc.16 – Quizshow & Schneeburg

Das Update baut auf rc.15 auf (Zweig `rc16-claude`, Pull Request nach `main`). Was rc.15 gebracht hat, steht im [Changelog](CHANGELOG.md).

1. Pull Request `rc16-claude` → `main` prüfen und mergen.
   - Neue Dateien:
     - `public/arena.js` mit Regeln, Texten, Hinweisen, Modellen und Zeichnung für Quizshow und Schneeburgen.
     - Die Tests `tests/test_rc16.py`, `tests/arena.test.js` und `tests/arena_network.py`.
   - `world-layout.json` und `world-layout.js` sind neu erzeugt (`scripts/make_world.py`). Alle neuen Zahlen stehen unter `quizshow` und `snowforts`, Gebäude und Stationen sind unverändert.
   - Der Workflow führt zusätzlich `tests/arena_network.py` aus und prüft die Syntax des neuen Moduls.
   - Keine neuen Abhängigkeiten, keine neuen Dateien von Dritten. Alle Modelle sind prozedural, alle neuen Sounds synthetisch.
2. GitHub Actions auf `main` abwarten. Erst wenn alle Tests grün sind, wird das Image veröffentlicht.
3. Laufende Partien beenden, den Unraid-Container aktualisieren und den Browser vollständig neu laden. Im Startmenü steht dann `v1.0.0-rc.16`.
   - Image (`ghcr.io/mchusky/nordpol-chaos:latest`), Ports und Template-Einstellungen bleiben gleich. Es gibt keine neuen Umgebungsvariablen.
   - Im Template ändert sich nur der Beschreibungstext (Schneeburgen, Quiz mit Tempo-Bonus und Schätzfrage). Ein erneuter Import ist nicht nötig.
   - Ein Neustart beendet laufende Partien.
   - Alle Gäste müssen neu laden. Ein rc.15-Client kennt weder Schätzfrage noch Schneeburgen und zeigt sie nicht an.

## Was du direkt ausprobieren kannst

- **Tempo-Bonus:** Über **Rundenplan → Eigene Auswahl** nur „Weihnachtsquiz“ anhaken und starten.
  - Die Tafel zeigt bei jeder Frage „⚡ Tempo-Bonus jetzt +10“, danach etwa alle 3,3 s einen Punkt weniger. Wer früh richtig antwortet, bekommt 20 Punkte plus Bonus.
- **Schätzfrage:** Nach fünf Fragen kommt „Schätzfrage 6/6“.
  - Hinter A, B und C liegt der Zahlenstrahl. Links steht der kleinste Wert, rechts der größte, fünf Werte sind beschriftet.
  - An die Stelle des eigenen Tipps stellen, der Hinweis zeigt den Wert unter den Füßen. E legt den Tipp fest, ein Fähnchen markiert ihn.
  - Nach dem Abpfiff zeigt ein goldener Pfahl mit Stern die Lösung, eine Glocke läutet. Die Meldung nennt die Lösung und den nächsten Tipp, die eigene Einblendung die eigenen Punkte (doppelt gezählt).
- **Schneeburgen:** „Schneeballschlacht“ anhaken und starten.
  - Vier Burgen aus Schneeblöcken stehen schräg um den Platz. Hinter einer Mauer ist man vor Würfen aus der Ferne sicher.
  - Ein Block hält vier Treffer aus und wird dabei niedriger, dann stürzt er ein. Die Tafel unten zählt eingestürzte Blöcke.
  - Neben einem beschädigten Block E drücken: Er steht wieder, ein eingestürzter bringt +3. Sonst baut er sich nach 15 s selbst auf.
- **Ehrungen:** Im Finale gibt es drei neue Kategorien: Burgbaumeister, Blitzmerker und Schätzkönig.

## Betrieb und Tests

Server und Client haben neue Spielregeln, das Quiz hat eine sechste Frage, und es gibt ein neues Snapshot-Feld (`forts`). Ältere Clients sollten deshalb nicht mitspielen. Externe Dienste werden nicht genutzt.

Behoben: Drei Tests lasen Dateien mit der Systemkodierung und scheiterten deshalb unter Windows ohne UTF-8-Modus. Das Spiel selbst war nicht betroffen, das Docker-Image auch nicht.

Leistung:
- Lokal liefen 100 Bots auf dem Zahlenstrahl und 100 Bots um die beschädigten Schneeburgen so flüssig wie in den anderen Disziplinen. Die genauen Werte stehen in `TEST_RESULTS.md`.
- Mit Grafikkarte waren Zahlenstrahl, Lösungsstern und Schneeburgen flüssig. Der Software-Renderer ohne WebGL zeigt alles ohne Fehler.

`TEST_RESULTS.md` trennt lokal nachgewiesene Ergebnisse von offenen Prüfungen. Docker, Unraid und schwächere Grafikkarten sind offen.

Rollback: das rc.15-Image `ghcr.io/mchusky/nordpol-chaos:sha-7134247ac1fdee331240fc075b4d35f0465686ff` (GitHub-Actions-Lauf 47426804747 auf `main`, grün).
