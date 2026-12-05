# Update auf Nordpol Chaos 1.0.0-rc.17 – Rodelhang & Fachwerkdorf

Das Update baut auf rc.16 auf. Was rc.16 gebracht hat, steht im [Changelog](CHANGELOG.md).

rc.17 ist ein großes Update aus drei Teilen: Rodelhang mit freien Schlitten, schöneres Dorf und lebendigere Wichtel.

> **Stand 05.12.2026:** rc.17 ist mit PR #13 gemergt. Der Lauf auf `main` hat das Image aber nicht veröffentlicht, weil der Browser-Test zu früh aufgab. `latest` ist deshalb noch rc.16, auf Unraid kam nichts Kaputtes an.
>
> Dafür gibt es den Korrektur-Pull-Request `rc17-fix-startup` → `main`. Er ändert nur den Browser-Test und den Workflow, nicht das Spiel. Der Image-Test läuft jetzt schon im Pull Request. Ist er dort grün, den Pull Request mergen. Danach veröffentlicht der Lauf auf `main` rc.17, weiter mit Schritt 2.

1. Pull Request `rc17-claude` → `main` prüfen und mergen. Erledigt (PR #13).
   - Neue Dateien:
     - `public/rodel.js` (Rodelhang, Schlitten, Hinweise) und `public/village.js` (Fachwerk, Schindeldächer, Schilder, Kränze).
     - Die Tests `tests/test_rc17.py`, `tests/rodel.test.js`, `tests/village.test.js` und `tests/rodel_network.py`.
   - `world-layout.json` und `world-layout.js` sind neu erzeugt (`scripts/make_world.py`).
     - Neu ist der Abschnitt `sledding` (Hang, Schlittenständer, Fahrwerte). Dazu kommen vier Tannen am Hang.
     - Gebäude, Stationen und alle anderen Disziplinen sind unverändert.
   - Der Workflow führt zusätzlich `tests/rodel_network.py` aus und prüft die Syntax der beiden neuen Module.
   - Keine neuen Abhängigkeiten, keine neuen Dateien von Dritten. Alle Modelle sind prozedural, der neue Sound ist synthetisch.
2. GitHub Actions auf `main` abwarten. Erst wenn alle Tests grün sind, wird das Image veröffentlicht.
3. Laufende Partien beenden, den Unraid-Container aktualisieren und den Browser vollständig neu laden. Im Startmenü steht dann `v1.0.0-rc.17`.
   - Image (`ghcr.io/mchusky/nordpol-chaos:latest`), Ports und Template-Einstellungen bleiben gleich. Es gibt keine neuen Umgebungsvariablen.
   - Im Template ändert sich nur der Beschreibungstext (Rodelhang, Fachwerkdorf). Ein erneuter Import ist nicht nötig.
   - Ein Neustart beendet laufende Partien.
   - Alle Gäste müssen neu laden. Ein rc.16-Client zeigt weder Hang noch Schlitten.

## Was du direkt ausprobieren kannst

- **Rodeln:** Im Raum (Lobby) nach Norden auf die Nordwiese laufen. Der Hang liegt im Innenfeld der Schlittenbahn, rechts vom Wurffeld.
  - Den Hang zu Fuß hinauf. Oben am Ständer zeigt der Hinweis „[ E ] Schlitten nehmen · ab den Rodelhang hinunter!“.
  - E drücken, dann mit W und Shift nach Westen den Hang hinunter. Der Hinweis zeigt die Geschwindigkeit, die Kamera folgt von hinten, Pulverschnee stiebt.
  - Unten weiterfahren oder bergauf lenken: Der Hinweis sagt „Bergauf geht es zu Fuß“. E stellt den Schlitten zurück.
  - Weitere Ständer stehen unten neben dem Hang, am Nordende der Dorfstraße und auf dem Dorfplatz.
- **Rodeln in der Vorbereitung:** Eine Partie starten. In der Vorbereitung vor jeder Runde darf man rodeln, mit dem Wettbewerb endet die Fahrt. Im Finale gibt es die Ehrung „Rodel-Rakete“.
- **Dorf:** Durch die Dorfstraße zu den Markthäusern und Hütten gehen. Zu sehen sind Fachwerk, Fensterläden und Blumenkästen, Kränze und Girlanden an den Türen, Schindeldächer mit Schnee und Eiszapfen, dazu die Schilder (Plätzchen, Geschenk, Tasse, Glocke, Tanne, Stern). An Backstube und Fabrik hängen Symbole am Namensschild.
- **Wichtel:** Ein paar Sekunden stehen bleiben: Der Wichtel schaut sich um, streckt sich, reibt die Hände oder gähnt. Beim Jubeln, nach Punkten oder auf schneller Fahrt strahlt er, wenn ihn jemand umboxt (Q in Lobby und Vorbereitung), fällt er um, bleibt kurz liegen und steht über ein Knie wieder auf.

## Betrieb und Tests

Server und Client haben neue Regeln für Lobby und Vorbereitung und ein neues Snapshot-Feld (`sleds`). Ältere Clients sollten deshalb nicht mitspielen. Die Wettbewerbe selbst sind unverändert. Externe Dienste werden nicht genutzt.

Leistung:
- Lokal liefen 100 Bots auf Schlitten am Rodelhang so flüssig wie die Disziplinen. Die genauen Werte stehen in `TEST_RESULTS.md`.
- Die Dorfgeometrie bleibt unter dem bisherigen Budget für statische Ecken. Mit Grafikkarte waren Dorf, Hang und Schlitten flüssig.

`TEST_RESULTS.md` trennt lokal nachgewiesene Ergebnisse von offenen Prüfungen. Docker, Unraid und schwächere Grafikkarten sind offen.

Rollback: das rc.16-Image `ghcr.io/mchusky/nordpol-chaos:sha-d7e1ba4f6ae3883549ddc49bbe8f46f088256282` (GitHub-Actions-Lauf 47436134610 auf `main`, grün).
