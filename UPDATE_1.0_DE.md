# Update auf Nordpol Chaos 1.0.0-rc.10 – Look & Feel

Das Update baut auf rc.9 auf (Zweig `rc10-claude`, Pull Request nach `main`). Was rc.9 gebracht hat, steht im [Changelog](CHANGELOG.md).

1. Pull Request `rc10-claude` → `main` prüfen und mergen.
   - Neue Dateien: `tests/look.test.js`, `preview/rc9-lobby-before.jpg`, `preview/rc10-lobby.jpg`, `preview/rc10-village.jpg`.
   - `package.json` hat zwei neue, fest versionierte Abhängigkeiten (`@fontsource-variable/fredoka` und `@fontsource-variable/nunito`, je 5.3.0). Sie werden wie Babylon nur beim Docker-Build geladen und nach `public/vendor/fonts/` kopiert.
   - Der Workflow lädt im Image-Test zusätzlich beide Schriften und ihre Lizenztexte.
2. GitHub Actions auf `main` abwarten. Erst wenn alle Tests grün sind, wird das Image veröffentlicht.
3. Laufende Partien beenden, den Unraid-Container aktualisieren und den Browser vollständig neu laden. Im Startmenü steht `v1.0.0-rc.10`.
   - Image (`ghcr.io/mchusky/nordpol-chaos:latest`), Ports und Template bleiben gleich; es gibt keine neuen Umgebungsvariablen.
   - Ein Neustart beendet laufende Partien.
   - Das Image wird um rund 80 KB größer (zwei Schriften plus Lizenztexte).

## Was du direkt ausprobieren kannst

- **Startmenü:** neue Schrift, plastischer Schriftzug. Hinter der Karte das Dorf zur blauen Stunde mit farbigen Lichterketten, Lichtkegeln unter den Laternen und weichem Nordlicht.
- **Dorfplatz:** Kopfsteinpflaster und der neue Weihnachtsbaum. Nah herangehen: Schnee auf den Astspitzen, bunte Kugeln, Goldband und Stern.
- **Wichtel:** von vorn und hinten ansehen (Haare, Fellsaum, Stiefel).
- **Oberfläche:** Grafik auf „Hoch“ stellen, dann sind die Panels gläsern. Unten links „Steuerung ausblenden“ drücken; die Wahl bleibt beim nächsten Besuch erhalten. Ohne Klick klappt die Hilfe nach 75 Sekunden selbst ein.
- **Tageszeiten:** Die Runden wechseln zwischen Dämmerung, Nacht und Tag. Alle drei haben neue Farben.

## Betrieb und Tests

Spielregeln und Netzwerkprotokoll sind unverändert; ältere und neue Clients können zusammen spielen. Die Änderungen betreffen nur `public/` (Oberfläche, Licht, Modelle) und den Vendor-Schritt. Externe Dienste werden nicht genutzt, die Schriften kommen vom eigenen Server.

Auf schwächeren Rechnern bleibt „Niedrig“ die richtige Wahl: dort gibt es weiterhin keinen Glow, keine Schatten und keine Glasunschärfe. Die neue Farbkorrektur läuft auf allen Stufen und kostet kaum Rechenzeit.

`TEST_RESULTS.md` trennt lokal nachgewiesene Ergebnisse von offenen Prüfungen. Docker, Unraid und schwächere Grafikkarten sind offen.

Rollback: das rc.9-Image `ghcr.io/mchusky/nordpol-chaos:sha-eb24f3419ac2958b35bd7751ca3f132bd181fa18` (GitHub-Actions-Lauf 47087940440 auf `main`, grün).
