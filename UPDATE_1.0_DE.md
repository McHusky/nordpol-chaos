# Update auf Nordpol Chaos 1.0.0-rc.1

Dieser Release-Kandidat fasst die Schritte nach v0.3 in einem Build zusammen. Kein neues Unraid-Template nötig; das Image `ghcr.io/mchusky/nordpol-chaos:latest`, der interne Port 8080 und MAX_ROOMS bleiben kompatibel.

## 1. Repository aktualisieren

1. Sichere deinen bestehenden Git-Stand bzw. commite lokale Änderungen. Grundlage dieses Pakets ist das vorherige vollständige v0.3-Paket, nicht ein aktueller Checkout deines GitHub-Branches; eigene Änderungen bei Konflikten vergleichen und behalten.
2. Entpacke das ZIP. Kopiere den **Inhalt** von `nordpol-chaos/` in die Wurzel deines bestehenden Repositories (auch `.github`, `.dockerignore`, `.gitignore`). Keine verschachtelte zweite Projektwurzel erzeugen. Das Update-Archiv enthält alle seit v0.1.1 neuen/geänderten Dateien und kann auch über v0.2/v0.3 gelegt werden; beim Vollpaket werden zusätzlich die unveränderten Dateien mitgeliefert.
3. Prüfe `git status` und `git diff`, dann committe und pushe auf `main`:

```sh
git add -A
git commit -m "feat: Nordpol Chaos 1.0 release candidate"
git push origin main
```

4. Öffne https://github.com/McHusky/nordpol-chaos/actions. Warte auf den erfolgreichen Workflow. Der neue Build veröffentlicht `latest` erst nach den Tests. Die Ubuntu-24.04-Festlegung bleibt erhalten. Bei Fehlschlag wird das alte `latest` nicht ersetzt.
5. Wenn du zusätzlich ein dauerhaftes Rollback-Tag willst, nach erfolgreichen Tests `git tag v1.0.0-rc.1` und `git push origin v1.0.0-rc.1` ausführen. Das löst einen weiteren Build aus, der das Versionstag veröffentlicht.

## 2. Unraid aktualisieren

Laufende Partien beenden. Im Docker-Tab **Check for Updates** und **Update** für den vorhandenen Container wählen. Bei Bedarf Browser hart neu laden (Strg+F5). Versionsnummer unten im Anmeldebildschirm prüfen: `v1.0.0-rc.1`. Sollte das neue Image nicht funktionieren, auf ein bereits veröffentlichtes, bekannt funktionierendes SHA-Tag zurückwechseln (unter Container bearbeiten -> Repository; Beispiel-Form `ghcr.io/mchusky/nordpol-chaos:sha-DEIN_COMMIT_SHA`). Kein unüberprüftes Tag annehmen.

## 3. Abnahme im Heimnetz

- Zwei unabhängige Browser-Sitzungen im selben Raum. Beide sehen einander, können sich bewegen und treffen.
- FPS/Ping prüfen, Grafik niedrig/mittel/hoch umschalten; Sound separat aktivieren.
- In der Lobby Rundenplan **Eigene Auswahl** und z. B. nur Weihnachtsquiz, Rundlauf oder Schatzsuche auswählen. Jeweils 30-Minuten-Partie starten, nach dem ersten Spiel über Beenden zurück zur Lobby. So können alle neun Disziplinen einzeln getestet werden.
- Gastgeber: Raum sperren, neuen Join ablehnen, bestehende Sitzung wiederverbinden; Pause/Fortsetzen prüfen. Nach dem Finale JSON exportieren.
- Mit 10–24 echten Rechnern und anschließend 50/100 Teilnehmern im Zielnetz testen. Server-CPU/RAM, Netzwerk, FPS/Ping beobachten. Einen vierstündigen Echtzeittest einschließlich Reconnect und Pausen durchführen, bevor v1.0 final getaggt wird.

Die lokal geprüfte RC enthält keine Garantie, dass GPU-Performance und reales Internet-Hosting mit 100 Browsern stabil sind. Details im Testprotokoll.
