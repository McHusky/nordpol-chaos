# Nordpol Chaos auf Unraid installieren und aktualisieren

Stand: v0.2.0 (Test-Build). Das Paket ist für **LAN-Tests auf einem x86-64-Unraid-Server** vorbereitet. Keine eigene Datenbank, kein Discord-Token, kein Appdata-Ordner und kein privilegierter Container erforderlich. HTTP und WebSocket nutzen denselben Port.

Für das bestehende Repository `McHusky/nordpol-chaos` und den bereits installierten Container siehe zuerst [Update v0.2.0](UPDATE_0.2_DE.md). Es ist kein erneuter Template-Import notwendig. Die neue Version wird erst nach erfolgreichem Push und Tests veröffentlicht. Die folgende Anleitung dient auch einer Neuinstallation.

## 1. GitHub-Repository anlegen

1. Auf GitHub ein neues Repository **nordpol-chaos** im Konto **McHusky** anlegen. Für die unkomplizierte Installation mit den folgenden Raw-URLs: Public wählen. Keine README, .gitignore oder Lizenz automatisch erzeugen lassen, wenn du diese Dateien hochlädst. Eine Quellcode-Lizenz wurde bewusst noch nicht gewählt; entscheide selbst über die Nutzungsrechte, bevor du den Code veröffentlichst.
2. ZIP entpacken. Den Inhalt des Ordners `nordpol-chaos/` (nicht den Ordner selbst) in die Repo-Wurzel übernehmen. Wichtig: `.github/workflows/docker.yml`, `.gitignore`, `.dockerignore` und `.env.example` sind versteckte Dateien; mit übertragen.
3. Auf `main` committen und pushen. Mit lokalem Git und eingerichtetem GitHub-Zugang geht das so:

   ```bash
   cd nordpol-chaos
   git init -b main
   git add .
   git commit -m "Initial Nordpol Chaos v0.2.0"
   git remote add origin https://github.com/McHusky/nordpol-chaos.git
   git push -u origin main
   ```

4. Im Repo unter **Actions** den Workflow **Test and publish Docker image to GHCR** kontrollieren. GitHub Actions muss im Repository aktiviert sein. Der Workflow führt die Regeltests, JS-Syntax- und XML-Prüfung aus, baut ein Linux/amd64-Image, startet den Container, prüft HTTP und testet 100 WebSocket-Verbindungen sowie zwei Chromium-Browser mit Babylon.js. Erst bei Erfolg wird das Image publiziert. Eine manuelle Ausführung über **Run workflow** auf `main` ist ebenfalls möglich.
5. Unter **Packages** das Container-Paket `nordpol-chaos` öffnen. Unter **Package settings > Change visibility** die Sichtbarkeit auf **Public** stellen, wenn du ohne GHCR-Anmeldung pullen willst. Die Repo-Sichtbarkeit und Paket-Sichtbarkeit sind getrennt. Das erste Paket wird in der Regel privat erstellt. Prüfe auch die Verknüpfung zum Repository und dessen Schreibberechtigung für GitHub Actions, insbesondere bei einem schon existierenden Paket. Ein separater Publish-Token ist für den Workflow nicht notwendig; er verwendet `GITHUB_TOKEN` mit `packages: write`.

Erst installieren, wenn der Workflow erfolgreich war und das Paket tatsächlich existiert. Das erwartete Image ist `ghcr.io/mchusky/nordpol-chaos:latest`.

## 2. Unraid-Template importieren

Öffne das Unraid-Webterminal und führe nach dem ersten erfolgreichen Publish aus:

```bash
mkdir -p /boot/config/plugins/dockerMan/templates-user
wget -O /boot/config/plugins/dockerMan/templates-user/nordpol-chaos-template.xml \
  https://raw.githubusercontent.com/McHusky/nordpol-chaos/main/unraid-templates/nordpol-chaos.xml
```

Das XML kann alternativ aus dem ZIP über den SMB-Flash-Share oder SSH in das gleiche Verzeichnis kopiert werden. Bei einem privaten Repo funktionieren die unauthentifizierten Raw-URLs nicht; importiere das XML lokal und stelle für private GHCR-Images einen eigenen authentifizierten Pull-Zugang bereit. Für LAN-Tests ist ein öffentlich pullbares Image wesentlich einfacher.

In der Unraid-Weboberfläche:

1. **Docker > Add Container** öffnen (Docker muss aktiviert sein).
2. In der Template-Auswahl unter **User Templates** `nordpol-chaos` wählen.
3. Felder prüfen; falls notwendig Advanced View einschalten.
4. **Apply** klicken. Unraid lädt das Image und startet den Container.
5. Optional den Unraid-Autostart einschalten. Das Spiel ist danach über **WebUI** im Container-Menü erreichbar.

| Feld | Voreinstellung | Bedeutung |
| --- | --- | --- |
| Name | `nordpol-chaos` | Containername |
| Repository | `ghcr.io/mchusky/nordpol-chaos:latest` | jeweils letzter erfolgreicher Build von main |
| Network Type | `bridge` | isoliertes Docker-Netzwerk |
| WebUI Port | `8080` (TCP) | Host-Port; bei Konflikt z. B. `8095` wählen |
| Container-Port | `8080` (TCP) | unverändert lassen |
| MAX_ROOMS | `1` | Zahl paralleler Räume; bis zu 100 Spieler je Raum |
| Privileged | `false` | kein privilegierter Zugriff |

Der Server speichert alle laufenden Partien im Arbeitsspeicher. Es ist absichtlich kein `/config`- oder Appdata-Mapping definiert: ein Volume würde derzeit keine Spielstände sichern. Auch keine PUID/PGID-Einstellungen erforderlich; der Container läuft intern als UID 10001. Ändere `PORT` innerhalb des Containers nicht.

## 3. Erster Test

Im Browser `http://UNRAID-IP:8080` öffnen (bei geändertem Host-Port entsprechend anpassen). Namen und Wichtelfarbe eingeben, 30 Minuten, 1 Stunde, 2 Stunden oder 4 Stunden auswählen, Raum erstellen. In einem zweiten Browser oder privaten Fenster dem Raum mit dem Code beitreten. Der Gastgeber startet die Partie.

```bash
docker logs --tail 100 nordpol-chaos
docker inspect --format '{{.State.Health.Status}}' nordpol-chaos
curl -fsS http://127.0.0.1:8080/health
docker stats nordpol-chaos
```

`/health` sollte JSON mit `ok: true`, Anzahl der Räume und verbundenen Spieler zurückgeben. Falls der Host-Port geändert wurde, verwende diesen auch bei curl. Docker-Healthcheck läuft intern immer auf Port 8080.

Für einen 100-Client-Lasttest von einem separaten Rechner im LAN (Python 3.13, Quellcode-Ordner):

```bash
python -m pip install -r requirements.txt
python tests/load_test.py --url http://UNRAID-IP:8080 --seconds 60
```

Der Test erstellt einen eigenen Raum und braucht einen freien Raumslot. Nach dem Test kann der leere Raum noch bis zu fünf Minuten bestehen bleiben. Führe ihn nur auf dem eigenen bzw. freigegebenen Server und nicht während einer Partie aus. Der Test erzeugt Last und ist kein Ersatz für eine Probe mit echten Browsern.

## 4. Updates ohne Neuinstallation

1. Neue Version des Quellcodes auf `main` pushen. Erhöhe `VERSION` bei einer neuen Release-Version (z. B. auf `0.2.1`). Das Image `:latest` wird erst nach erfolgreichen Tests neu publiziert.
2. In GitHub unter Actions prüfen, dass der neue Build erfolgreich war.
3. In Unraid unter **Docker > Check for Updates** nach dem Update suchen und beim Container das Update ausführen. Je nach Unraid-Version ist im erweiterten Modus auch **Force Update** verfügbar. Unraid pullt das neue Image und erstellt den Container mit der gespeicherten Konfiguration neu.
4. WebUI und Logs prüfen; wenn ein Browser noch eine alte Darstellung zeigt, die Seite vollständig neu laden.

**Nicht während einer laufenden Partie aktualisieren!** Ein Container-Neustart beendet alle Räume, Punktestände und Sitzungen. Bei einer vierstündigen Partie automatische Updates für diesen Container auslassen oder außerhalb der Spielzeit planen.

Das heruntergeladene Vorlagen-XML muss nur bei neuen Template-Einstellungen neu importiert werden. Unraid legt bei der Einrichtung normalerweise eine eigene Konfiguration unter `templates-user/my-nordpol-chaos.xml` an. Diese Datei nicht durch ein neues Download-Template überschreiben; sie enthält deine Host-Einstellungen. Bei neuen XML-Feldern den Container über Edit kontrolliert anpassen.

### Version pinnen oder zurückrollen

Der Workflow publiziert bei einem Push auf `main` neben `:latest` auch `:sha-<vollständiger-commit-sha>`. Ein Versions-Tag `v0.2.0` erzeugt außerdem ein Image `:v0.2.0`, wenn `VERSION` auf `0.2.0` steht:

```bash
git tag v0.2.0
git push origin v0.2.0
```

Im Unraid-Container unter Edit den Repository-Wert auf `ghcr.io/mchusky/nordpol-chaos:v0.2.0` oder einen tatsächlich vorhandenen `sha-...`-Tag ändern und Apply klicken. Erst danach wird diese Version gezogen. Zurück auf `:latest` wechseln, wenn du wieder Updates von main erhalten willst. Alte Tags nur verwenden, solange sie im GHCR-Paket vorhanden sind. Ein Tag ist keine Datensicherung für eine laufende Partie.

## 5. Netzwerk und Sicherheit

Für den ersten Test Port 8080 nur im Heimnetz nutzen. Keine pauschale Portweiterleitung ins Internet. Das Spiel hat keine Accounts, kein Passwort vor der Raum-Erstellung und keinen ausgereiften Moderations- oder Missbrauchsschutz. Raumcodes sind keine Zugangskontrolle. Eine Internetfreigabe erst nach Sicherheitsprüfung, mit HTTPS/WSS und zusätzlichem Zugangsschutz (z. B. privater VPN-Zugang für berechtigte Teilnehmer). Wenn ein Reverse Proxy eingesetzt wird, muss er HTTP und WebSocket zum gleichen Backend weiterleiten. Kein separater UDP-Port erforderlich.

Bei 100 aktiven Clients können erhebliche ausgehende Datenraten entstehen. Die Lastmessung der vorherigen Version lag lokal bei ca. 60 Mbit/s Nutzdaten; der Upload deines Internetanschlusses kann der Engpass sein. Die Kapazität des Homeservers und seiner Anbindung vorher messen.

## 6. Anderes GitHub-Konto oder anderer Repo-Name

Der Workflow leitet das Image dynamisch aus `GITHUB_REPOSITORY` (kleingeschrieben) ab. Die statischen Links müssen vor dem Push zu deinem Repo passen:

- `McHusky/nordpol-chaos` in `unraid-templates/nordpol-chaos.xml`, `compose.ghcr.yaml` und der Dokumentation durch `DEIN-KONTO/DEIN-REPO` ersetzen; GHCR-Image-Name immer kleingeschrieben. Im XML bei `Registry` auch den letzten Paketnamen nach `/pkgs/container/` anpassen.
- Wenn die Standardbranch nicht `main` heißt, Workflow-Trigger, Publish-Bedingung und Raw-URLs entsprechend angleichen.
- `python scripts/validate_template.py` vor dem Commit ausführen.

Kein Eintrag im offiziellen Community-Applications-Katalog wurde beantragt. Der direkte XML-Import ist für den eigenen Homeserver ausreichend.

Offizielle Referenzen: [GitHub: Docker-Images veröffentlichen](https://docs.github.com/en/actions/tutorials/publish-packages/publish-docker-images) und [Unraid: Repository-XML-Format](https://ca.unraid.net/submit/help/repository-xml).
