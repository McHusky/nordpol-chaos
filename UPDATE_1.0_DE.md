# Update auf Nordpol Chaos 1.0.0-rc.9 – Teamgeist

Das Update baut auf rc.8 auf (Zweig `rc9-claude`, Pull Request nach `main`). Was rc.8 gebracht hat, steht im [Changelog](CHANGELOG.md).

1. Pull Request `rc9-claude` → `main` prüfen und mergen.
   - Neue Dateien: `public/teams.js`, `tests/test_rc9.py`, `tests/teams.test.js`, `tests/team_network.py`.
   - Der Workflow `.github/workflows/docker.yml` führt zusätzlich `tests/team_network.py` aus und prüft die Syntax von `teams.js`.
2. GitHub Actions auf `main` abwarten. Erst wenn alle bisherigen und neuen Tests grün sind, wird das Image veröffentlicht.
3. Laufende Partien beenden, den Unraid-Container aktualisieren und den Browser vollständig neu laden. Im Startmenü steht `v1.0.0-rc.9`.
   - Image (`ghcr.io/mchusky/nordpol-chaos:latest`), Ports und Template bleiben gleich; es gibt keine neuen Umgebungsvariablen.
   - Ein Neustart beendet laufende Partien.
   - Es gibt keine neuen Audiodateien; das Image wird praktisch nicht größer.

## Was du direkt ausprobieren kannst

- **Teams:** Als Gastgeber in der Lobby unter **Teams** „2 Teams“ wählen und starten. Jeder bekommt ein Team und einen farbigen Ring unter den Füßen. Rechts oben zeigt die Teamleiste die Punkte. Nach jeder Runde stehen die Teamergebnisse im Rundenergebnis, am Ende wird der Teamsieg verkündet. Ohne Auswahl gilt „Automatisch“: ab 4 Wichteln zwei Teams, ab 12 vier.
- **Krampus:** In der Lobby ein bis zwei Minuten warten. Der Krampus kommt aus dem Wald und jagt den nächsten Wichtel.
  - Mit Shift davonrennen, in die Bäckerei flüchten oder sich mit C auf eine Bank setzen.
  - Zu mehreren mit F Schneebälle auf ihn werfen, bis er flieht und seinen Geschenkesack verliert.
- **Schlussspurt:** In den letzten 30 Sekunden einer Disziplin erscheint „🔥 Schlussspurt · Punkte ×2“. Ab dann zählt jeder Punkt doppelt.
- **Schneeballschlacht im Team:** Treffer auf Mitspieler aus dem eigenen Team bringen keine Punkte mehr.

## Betrieb und Tests

Das Netzwerkprotokoll bleibt kompatibel: Die Spielerdaten haben ein zusätzliches Feld am Ende, dazu kommen neue Raumfelder. Ältere Clients ignorieren beides. Teamverteilung, Krampus-Jagd, Treffer und Schlussspurt prüft der Server. Externe Dienste werden nicht genutzt.

`TEST_RESULTS.md` trennt lokal nachgewiesene Ergebnisse von offenen Prüfungen. Alle Unit-, Netzwerk-, Last- und Browsertests liefen lokal unter Windows. Dazu kam ein Live-Durchlauf mit 15 Schneeball-Bots in vier Teams. Docker, Unraid und reale Mitspieler über das Internet sind weiter offen.

Rollback: das rc.8-Image `ghcr.io/mchusky/nordpol-chaos:sha-1da10e017ce845e0dc7d1fb84d825dd20ced4d93` (GitHub-Actions-Lauf 47064377113 auf `main`, grün).
