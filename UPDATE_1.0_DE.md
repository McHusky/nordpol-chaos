# Update auf Nordpol Chaos 1.0.0-rc.7 – Winterzauber

Das Update baut auf rc.6 auf. Es wurde über Pull Request #1 (Zweig `rc7-claude`) nach `main` gemergt; GitHub Actions hat das Image getestet und als `latest` veröffentlicht. Die Schritte 1 und 2 sind damit bereits erledigt.

1. ✓ Zweig `rc7-claude` nach `main` gemergt (PR #1). Neue Dateien: `public/atmosphere.js`, `public/krampus.js`, `public/music.js`, `public/audio/` (zwei Musikstücke, Krampus-Gebrüll, Herkunftsnachweis), `tests/test_winter.py`, `tests/winter.test.js`. Der Workflow `.github/workflows/docker.yml` prüft zusätzlich die Syntax der drei neuen Module.
2. ✓ GitHub Actions auf `main` grün, Image veröffentlicht. Alle bisherigen und neuen Tests müssen grün sein, bevor ein Image veröffentlicht wird.
3. Laufende Partien beenden, den Unraid-Container aktualisieren, Browser vollständig neu laden. Im Startmenü steht `v1.0.0-rc.7`. Gleiches Image (`ghcr.io/mchusky/nordpol-chaos:latest`), gleiche Ports, gleiches Template, keine neuen Umgebungsvariablen. Ein Neustart beendet laufende Partien. Das Image wird durch die Musik um etwa 3,2 MB größer.

## Was du direkt ausprobieren kannst

- **Tageszeiten:** Eine Partie starten und Tag, Dämmerung und Nacht ansehen. Tagsüber werfen Häuser, Baum und Wichtel Schatten. In Dämmerung und Nacht leuchten Fenster, Laternen, Baumstern und Lichterketten mit Lichthöfen. Grafikstufe Hoch zeigt die schärfsten Schatten, Mittel ist der Kompromiss, Niedrig verzichtet auf Schatten und Glow.
- **Schnee:** Über den Dorfplatz laufen und sich umdrehen. Die Fußspuren verblassen nach einigen Sekunden. Drinnen und auf der Eisfläche gibt es keine Spuren.
- **Krampus:** Ton einschalten und warten (der Server wählt wie bisher zufällig, frühestens nach der Anfangswartezeit, höchstens alle vier Minuten pro Person). Der Krampus steigt vor dir aus dem Schnee, brüllt und läuft davon. Wer ihn nicht möchte, schaltet ihn wie bisher in der Spielerliste ab. Bei reduzierter Bewegung im Betriebssystem entfällt der Kamerawackler.
- **Musik:** Während der Disziplinen läuft Wettkampfmusik. Der 🎵-Regler im Startmenü und im HUD stellt nur die Musik leiser oder lauter; die Ton-Taste schaltet alles ab. In Lobby und Pause bleibt es bei der Winter-Ambience.
- **Quiz:** Unter „Eigene Auswahl“ nur das Weihnachtsquiz aktivieren. Nach jeder Frage erscheint die Lösung, mit „Richtig“ oder „Leider falsch“, wenn du geantwortet hast. Innerhalb einer Partie wiederholen sich die 113 Fragen erst, wenn alle gestellt wurden.

## Betrieb und Tests

Keine Änderung am Netzwerkprotokoll außer dem zusätzlichen Snapshot-Feld `quizReveal`; ältere Clients ignorieren es. Musik und Gebrüll werden vom eigenen Server geladen, keine externen Dienste. Die Schatten kosten GPU-Zeit: auf schwachen Laptops zuerst Mittel oder Niedrig verwenden.

`TEST_RESULTS.md` trennt lokal nachgewiesene Ergebnisse von offenen Prüfungen. Diesmal liefen der echte Babylon-Renderer in einem Browser, eine Quizrunde mit Musik und ein Leistungstest mit 80 Wichteln lokal unter Windows. Docker, Unraid und reale Mitspieler über das Internet sind weiter offen. Rollback über das zuvor gebaute rc.6-Image bzw. `sha-`-Tag.
