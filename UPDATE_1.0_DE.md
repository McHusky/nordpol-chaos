# Update auf Nordpol Chaos 1.0.0-rc.3 – Winter Village & Workshop

Grundlage ist das lokale, vollständige rc.2-Paket mit dem Uhr-Hotfix. Der aktuelle GitHub-Branch wurde nicht erneut ausgecheckt. Das Update-ZIP enthält die gegenüber rc.2 neuen/geänderten Dateien und braucht keinen neuen Container. Unraid-Template, Image `ghcr.io/mchusky/nordpol-chaos:latest`, Port 8080 und MAX_ROOMS bleiben unverändert.

## Installation

1. Lokale Änderungen im Git-Repository sichern. ZIP entpacken und den **Inhalt** von `nordpol-chaos/` über die bestehende Projektwurzel kopieren, einschließlich `.github`. Eigene Änderungen an überschriebenen Dateien per Diff prüfen.
2. Auf `main` committen und pushen:

```sh
git add -A
git commit -m "feat: expand winter village and workshop gameplay"
git push origin main
```

3. Den Workflow unter https://github.com/McHusky/nordpol-chaos/actions kontrollieren. Der vorhandene Ubuntu-24.04-Runner bleibt. Die Tests beinhalten nun auch die neuen Disziplinen im echten Docker-/Babylon-Browsertest. `latest` wird erst nach erfolgreichem Build und Tests aktualisiert.
4. Laufende Partien beenden. Im vorhandenen Unraid-Container nach Updates suchen, aktualisieren, Browser mit Strg+F5 neu laden. Im Startmenü steht `v1.0.0-rc.3`.
5. Falls nötig, auf das bekannte funktionierende SHA-Image zurückwechseln. Keine neuen Ports oder Volumes nötig.

## Empfohlener Abnahmetest

- Freies Dorf: durch die Tür von Bäckerei und Fabrik gehen; Wände, Zäune, Bänke und Fließbänder absichtlich anrennen. Innen- und Außenkamera prüfen. Die anderen sechs Häuser sind nicht begehbar.
- Rundenplan **Eigene Auswahl** → nur **Weihnachtsbaum schmücken**: verstreute Kugeln auf Minimap entdecken, E zum Aufnehmen, E am Baum zum Abgeben. Rot 10, Blau 20, Gold 35. Ein zweiter Spieler darf dieselbe Kugel nicht ebenfalls erhalten; Ersatz erscheint anderswo.
- Nur **Geschenkefabrik**: Spielzeuge vom Fließband greifen, an einer Verpackungsstation E drücken und 1,5 s in Reichweite bleiben. Passende Farbzone anlaufen und E drücken. Falsche Farbe bringt keine Punkte.
- Nur **Plätzchen backen**: innen Zutaten holen, am Ofen E, 2 s bleiben, abgeben. Pause friert auch laufende Verarbeitung und Bandbewegungen ein.
- Nur Rundlauf: acht Checkpoints. FPS, Ping, Kameraführung und Zielhinweise auf dem Homeserver mit mehreren echten Browsern beurteilen.

## Grenzen

Die neuen Gebäude sind prozedurale Low-Poly-Modelle, nicht fotorealistische Assets. Dekorative NPC-Wichtel sind keine KI-Spieler. Spieler können sich weiterhin überlappen, damit große Gruppen sich nicht gegenseitig blockieren. Niedrige Hindernisse sind im derzeitigen X/Z-Kollisionsmodell nicht überspringbar. Der Software-Fallback ist deutlich langsamer als Babylon und zeigt keine Innenraumdächer. Keine vollständigen 100-Browser- oder vierstündigen Echtzeittests. Einzelheiten im Testprotokoll.
