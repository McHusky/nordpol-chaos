# Update auf Nordpol Chaos 1.0.0-rc.12 – Siegerehrung & Schneemann

Das Update baut auf rc.11 auf (Zweig `rc12-claude`, Pull Request nach `main`). Was rc.11 gebracht hat, steht im [Changelog](CHANGELOG.md).

1. Pull Request `rc12-claude` → `main` prüfen und mergen.
   - Neue Dateien: `public/festive.js` (Siegerehrung, Feuerwerk, Schneemann) sowie die Tests `tests/test_rc12.py`, `tests/festive.test.js` und `tests/festive_network.py`.
   - `world-layout.json`/`world-layout.js` sind neu erzeugt (`scripts/make_world.py`): Podest südlich des Baums, geräumte Wege und die Schneemann-Zahlen; die Station am großen Schneemann heißt jetzt „Herr Frost“.
   - Der Workflow führt zusätzlich `tests/festive_network.py` aus und prüft die Syntax des neuen Moduls.
   - Keine neuen Abhängigkeiten, keine neuen Dateien von Dritten. Alle Modelle sind prozedural, alle neuen Sounds synthetisch.
2. GitHub Actions auf `main` abwarten. Erst wenn alle Tests grün sind, wird das Image veröffentlicht.
3. Laufende Partien beenden, den Unraid-Container aktualisieren und den Browser vollständig neu laden. Im Startmenü steht `v1.0.0-rc.12`.
   - Image (`ghcr.io/mchusky/nordpol-chaos:latest`), Ports und Template-Einstellungen bleiben gleich; es gibt keine neuen Umgebungsvariablen. Im Template ändert sich nur der Beschreibungstext (Siegerehrung), ein erneuter Import ist nicht nötig.
   - Ein Neustart beendet laufende Partien.
   - Alle Gäste müssen neu laden: Ein rc.11-Client kennt die Siegerehrung, die Bewertung und die neuen Schneemann-Regeln nicht.

## Was du direkt ausprobieren kannst

- **Siegerehrung:** Eine Partie starten, eine Runde spielen, damit jemand Punkte hat, und als Gastgeber „Beenden“ drücken. Alle stehen dann am Baum, die Besten auf dem Podest. Nach 7, 10,5 und 14 Sekunden werden Platz 3, 2 und 1 geehrt, ab dem Sieg gibt es Feuerwerk. Mit [ 3 ] jubeln, mit [ 5 ] klatschen. „Gesamtwertung zeigen“ springt direkt zum Ergebnis, „Neue Partie vorbereiten“ (nur Gastgeber) startet wie bisher neu.
- **Ehrungen und Bewertung:** In der Gesamtwertung stehen unter der Rangliste die besonderen Leistungen, darunter „Wie hat euch das gefallen?“ mit 1–5 Sternen je gespielter Disziplin. „Ergebnis speichern (JSON)“ enthält jetzt auch Podest, Ehrungen und Bewertungen.
- **Schneemann bauen:** Über **Rundenplan → Eigene Auswahl** nur „Schneemann bauen“ anhaken und starten. Abseits der hellblauen Wege im Tiefschnee E drücken und die Kugel herumrollen, bis sie mindestens Ø 1,40 m hat, dann mit E als Fuß abstellen. Zwei kleinere Kugeln obendrauf setzen: Erst dann gibt es Punkte. Am großen Schneemann „Herr Frost“ gibt es Nase, Hut und Schal für fertige Schneemänner. Zu zweit oder zu dritt an einem Schneemann bauen geht auch.

## Betrieb und Tests

Server und Client haben neue Spielregeln, zwei neue Snapshot-Felder (`snowmen`, `ceremony`) und einen neuen Befehl (`rate`). Ältere Clients sollten deshalb nicht mitspielen. Externe Dienste werden nicht genutzt.

Leistung: Die Siegerehrung zeichnet höchstens 120 Funken je Farbe gleichzeitig und bis zu 80 Schneemänner je Runde. Lokal liefen Siegerehrung und Schneemänner mit Grafikkarte flüssig; der Software-Renderer ohne WebGL zeigt beides ebenfalls ohne Fehler.

`TEST_RESULTS.md` trennt lokal nachgewiesene Ergebnisse von offenen Prüfungen. Docker, Unraid und schwächere Grafikkarten sind offen.

Rollback: das rc.11-Image `ghcr.io/mchusky/nordpol-chaos:sha-c991cfb17a45eaa92eca37f3a4c2d395612cc2e1` (GitHub-Actions-Lauf 47162877458 auf `main`, grün).
