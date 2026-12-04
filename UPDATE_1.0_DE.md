# Update auf Nordpol Chaos 1.0.0-rc.15 – Eisbahn, Schatzkarte & Hürdenlauf

Das Update baut auf rc.14 auf (Zweig `rc15-claude`, Pull Request nach `main`). Was rc.14 gebracht hat, steht im [Changelog](CHANGELOG.md).

1. Pull Request `rc15-claude` → `main` prüfen und mergen.
   - Neue Dateien:
     - `public/parcours.js` mit Regeln, Texten, Hinweisen, Modellen und Animationen für Eisbahn, Schatzsuche und Hürden.
     - Die Tests `tests/test_rc15.py`, `tests/parcours.test.js` und `tests/parcours_network.py`.
   - `world-layout.json` und `world-layout.js` sind neu erzeugt (`scripts/make_world.py`). Alle neuen Zahlen stehen unter `icerink`, `treasure` und `hurdles`, Gebäude und Stationen sind unverändert.
   - Der Workflow führt zusätzlich `tests/parcours_network.py` aus und prüft die Syntax des neuen Moduls.
   - Keine neuen Abhängigkeiten, keine neuen Dateien von Dritten. Alle Modelle sind prozedural, alle neuen Sounds synthetisch.
2. GitHub Actions auf `main` abwarten. Erst wenn alle Tests grün sind, wird das Image veröffentlicht.
3. Laufende Partien beenden, den Unraid-Container aktualisieren und den Browser vollständig neu laden. Im Startmenü steht dann `v1.0.0-rc.15`.
   - Image (`ghcr.io/mchusky/nordpol-chaos:latest`), Ports und Template-Einstellungen bleiben gleich. Es gibt keine neuen Umgebungsvariablen.
   - Im Template ändert sich nur der Beschreibungstext (Eisbahn, Schatzsuche und Hürdenlauf). Ein erneuter Import ist nicht nötig.
   - Ein Neustart beendet laufende Partien.
   - Alle Gäste müssen neu laden. Ein rc.14-Client kennt Kometen, Truhen und Hürden nicht und zeigt sie nicht an.

## Was du direkt ausprobieren kannst

- **Eisbahn:** Über **Rundenplan → Eigene Auswahl** nur „Sterne auf dem Eis“ anhaken und starten.
  - Auf dem Eis gleiten leuchtende Kometen. Nah heranrutschen und E drücken: +20.
  - Wer innerhalb von 4 s den nächsten Stern oder Kometen fängt, baut eine Kette. Die Tafel unten zeigt Kettenlänge, Extrapunkte und wie lange die Kette noch hält.
  - Mit Anlauf gegen einen der fünf Schneepoller rutschen: Man prallt ab.
- **Schatzsuche:** „Sternenschatzsuche“ anhaken und starten.
  - Die Tafel zeigt den Hinweis zur Truhe, zum Beispiel „Hinter der Backstube, wo es nach Zimt duftet“. Auf der Minimap markiert ein goldener Kreis das Suchgebiet.
  - Im Kreis sagt der Hinweis „kalt“, „lauwarm“, „warm“ oder „heiß“. Nach 45 s zeigt ein Lichtstrahl genau auf die Truhe.
  - Truhe mit E öffnen: +40 und eine Meldung für alle. Danach ist eine neue Truhe woanders versteckt.
- **Hürdenlauf:** „Nordpol-Rundlauf“ anhaken und starten.
  - Auf jeder der acht Teilstrecken steht eine rot-weiße Hürde. Mit der Leertaste sauber drüber: +3. Wer zu tief ist, stolpert kurz und die Hürde kippt um.
  - Nach der ersten vollen Runde läuft die Uhr. Die Tafel zeigt die laufende Runde, die eigene Bestzeit und den Raumrekord.
- **Ehrungen:** Im Finale gibt es vier neue Kategorien: Kometenfänger, Schatzjäger, Schnellste Laufrunde und Hürdenkönig.

## Betrieb und Tests

Server und Client haben neue Spielregeln und vier neue Snapshot-Felder (`comets`, `chests`, `hurdles`, `runRecord`). Ältere Clients sollten deshalb nicht mitspielen. Externe Dienste werden nicht genutzt.

Behoben: Der Server liest `world-layout.json` jetzt immer als UTF-8. Vorher hing das von der Systemeinstellung ab, und unter Windows wurden Umlaute falsch gelesen. Im Docker-Image war UTF-8 schon vorher der Standard.

Leistung:
- Lokal liefen je 100 Bots auf der Eisbahn mit 4 Kometen, in der Schatzsuche mit 5 Truhen und im Hürdenlauf so flüssig wie in den anderen Disziplinen (Median 110 bis 136 ms zwischen Snapshots).
- Mit Grafikkarte waren Poller, Kometen, Truhen, Lichtstrahl und Hürden flüssig. Der Software-Renderer ohne WebGL zeigt alles ohne Fehler.

`TEST_RESULTS.md` trennt lokal nachgewiesene Ergebnisse von offenen Prüfungen. Docker, Unraid und schwächere Grafikkarten sind offen.

Rollback: das rc.14-Image `ghcr.io/mchusky/nordpol-chaos:sha-8e1fbc70d62901024bfad5ecb0f92e313462f939` (GitHub-Actions-Lauf 47403362288 auf `main`, grün).
