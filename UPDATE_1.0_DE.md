# Update auf Nordpol Chaos 1.0.0-rc.8 – Dorfleben

Das Update baut auf rc.7 auf (Zweig `rc8-claude`, Pull Request nach `main`). Was rc.7 gebracht hat, steht im [Changelog](CHANGELOG.md).

1. Pull Request `rc8-claude` → `main` prüfen und mergen. Neue Dateien: `public/input.js`, `public/market.js`, `public/audio/village-1.mp3`, `public/audio/village-2.mp3`, `tests/test_rc8.py`, `tests/input.test.js`, `tests/market.test.js`, `tests/breath.test.js`. Der Workflow `.github/workflows/docker.yml` prüft zusätzlich die Syntax von `input.js` und `market.js`.
2. GitHub Actions auf `main` abwarten. Erst wenn alle bisherigen und neuen Tests grün sind, wird das Image veröffentlicht.
3. Laufende Partien beenden, den Unraid-Container aktualisieren und den Browser vollständig neu laden. Im Startmenü steht `v1.0.0-rc.8`.
   - Image (`ghcr.io/mchusky/nordpol-chaos:latest`), Ports und Template bleiben gleich; es gibt keine neuen Umgebungsvariablen.
   - Ein Neustart beendet laufende Partien.
   - Die Dorfmusik macht das Image um etwa 4,2 MB größer.

## Was du direkt ausprobieren kannst

- **Maus:** Einmal ins Bild klicken – die Maus ist gefangen, ohne dass geworfen wird. Esc gibt sie frei. Ohne Mausfang dreht Ziehen mit gedrückter linker oder mittlerer Taste die Kamera. Das klappt auch über TeamViewer oder wenn der Browser den Mausfang verweigert.
- **Fernsteuerung:** Über TeamViewer W gedrückt halten. Der Wichtel läuft gleichmäßig, statt zu stottern.
- **Boxen:** In der Lobby neben einen laufenden Mitspieler stellen und Q drücken. Der Treffer zählt dort, wo du ihn gesehen hast. Während einer Disziplin erscheint ein Hinweis, warum Boxen gerade nicht geht.
- **Marktstände:** Mit E am Kakao-Stand wirst du schneller, am Lebkuchen-Stand springst du höher, am Geschenke-Stand gibt es ein Überraschungsgeschenk. Nach jeder Leckerei sind 25 s Pause; der Hinweis zeigt die Restzeit.
- **Springen:** Über eine Bank springen oder darauf stehen bleiben. Mit Lebkuchen kommst du auch über Zäune.
- **Goldene Glöckchen:** Acht Stück sind versteckt, unter anderem hinter Häusern, beim Schneemann und eines hoch über einer Bank. E läutet sie. Wer alle acht findet, wird angekündigt.
- **Geschenkeregen:** In der Lobby ein paar Minuten warten. Dann fallen Geschenke auf den Dorfplatz.
- **Dorfmusik und Atem:** Ton einschalten. In der Lobby läuft jetzt ruhige Musik; der 🎵-Regler gilt für Dorf- und Wettkampfmusik. Auf Grafik Mittel oder Hoch sieht man kleine Atemwölkchen.

## Betrieb und Tests

Das Netzwerkprotokoll bleibt kompatibel: Die Spielerdaten haben vier zusätzliche Felder am Ende, die ältere Clients ignorieren. Alle neuen Spielregeln (Leckereien, Glöckchen, Sprünge über Hindernisse, Geschenkeregen) prüft der Server. Externe Dienste werden nicht genutzt.

`TEST_RESULTS.md` trennt lokal nachgewiesene Ergebnisse von offenen Prüfungen. Diesmal liefen alle Unit-, Netzwerk-, Last- und Browsertests lokal unter Windows. Neu ist eine Prüfung mit echten Mausereignissen in Chromium. Docker, Unraid und reale Mitspieler über das Internet sind weiter offen. Rollback über das rc.7-Image (`sha-`-Tag des vorherigen `main`-Laufs).
