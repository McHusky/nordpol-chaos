# Update Nordpol Chaos v0.3.0 – Character Update

Für das bestehende Repository `McHusky/nordpol-chaos` ab v0.2.0. Der Ubuntu-24.04-Fix aus dem erfolgreichen Build ist enthalten. Docker-Image, Unraid-Template, Host-Port und Umgebungsvariablen bleiben unverändert.

## Update installieren

1. Das Update-ZIP entpacken und den gesamten Inhalt von `nordpol-chaos/` über die entsprechenden Dateien im lokalen Git-Repository kopieren. Versteckte Dateien, insbesondere `.github/workflows/docker.yml`, mit übernehmen. Bestehende eigene Anpassungen prüfen und bei Bedarf zusammenführen.
2. Änderungen committen und auf `main` pushen. Zum Beispiel im lokalen Repository:

   ```sh
   git status
   git add .
   git commit -m "v0.3.0 Character Update"
   git push origin main
   ```

3. Unter https://github.com/McHusky/nordpol-chaos/actions kontrollieren, dass Test und Publish erfolgreich waren. Der Workflow ist auf Ubuntu 24.04 festgelegt und veröffentlicht erst nach dem Docker-, Browser- und WebSocket-Test. Wenn der Build fehlschlägt, bleibt das vorige `latest` erhalten.
4. In Unraid `Check for Updates` und anschließend `Update` beim bestehenden Container ausführen. Keine Änderungen am XML oder der Image-Adresse nötig.
5. Browser neu laden und im Menü die Version `v0.3.0` kontrollieren.

**Achtung:** Ein Container-Neustart beendet die aktuelle Partie. Keine Updates während laufender Veranstaltungen. Vor dem Update eigene Änderungen sichern. Ein alter SHA-Tag in GHCR kann als Rollback verwendet werden, siehe `UNRAID_SETUP_DE.md`.

## Neue Bedienung

- Im Startmenü Mantelfarbe, Kopfbedeckung und Hautton wählen. Die Vorschau zeigt dieselbe modulare Modellgeometrie. Auswahl wird lokal gespeichert; nach Verbindungsverlust behält der Raum die Charaktermerkmale.
- Kopfbedeckungen: Wichtelmütze, Weihnachtsmütze, Rentiergeweih und Schneemann-Zylinder.
- Im Stand die Tasten 1–4 drücken oder die HUD-Buttons anklicken: Winken, Tanzen, Jubeln, Verbeugen. Emotes dauern drei Sekunden, sind serverseitig validiert und werden beim Laufen, Werfen oder Springen abgebrochen. Kein Einfluss auf die Wertung.
- Bei Babylon.js werden alle Charakterteile GPU-seitig wiederverwendet und in jedem Frame nur transformiert. Im Fallback werden nicht alle neuen Modelle dargestellt, damit der langsame Softwaremodus nicht unnötig belastet wird.

## Kompatibilität und Testgrenzen

Dies ist ein Test-Build, kein fertiger Release. Babylon.js war lokal wegen DNS-/NPM-Zugriffs nicht installierbar; die echte Babylon- und Docker-Prüfung bleibt Bestandteil der GitHub-Publish-Schranke. Die lokale Vorschau und das HUD wurden mit Chromium im Softwaremodus geprüft. Alle 26 Unit-Tests und der echte 100-Client-WebSocket-Test sind bestanden. Siehe `TEST_RESULTS.md`.
