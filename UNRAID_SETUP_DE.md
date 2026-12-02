# Unraid: Nordpol Chaos installieren und aktualisieren

## Bestehender Container

Kein neues Template erforderlich. Nach erfolgreicher GitHub Action über Docker -> Check for Updates -> Update. Nur außerhalb laufender Partien aktualisieren. Details siehe [Update-Anleitung](UPDATE_1.0_DE.md).

## Erstinstallation

Voraussetzungen: Unraid auf Linux/amd64, Docker aktiv, öffentlich pullbares GHCR-Paket aus deinem Repository. Nach einem erfolgreichen GitHub-Actions-Workflow und bei Bedarf Änderung der Package visibility auf Public:

```sh
mkdir -p /boot/config/plugins/dockerMan/templates-user
wget -O /boot/config/plugins/dockerMan/templates-user/nordpol-chaos-template.xml \
  https://raw.githubusercontent.com/McHusky/nordpol-chaos/main/unraid-templates/nordpol-chaos.xml
```

Unter Docker -> Add Container das Template `nordpol-chaos` wählen und anwenden. Einstellungen:

| Feld | Wert |
|---|---|
| Repository | `ghcr.io/mchusky/nordpol-chaos:latest` |
| Network Type | Bridge |
| Privileged | False |
| WebUI | `http://UNRAID-IP:8080` |
| Host-Port | 8080/TCP (alternativ z. B. 8095) |
| Container-Port | 8080/TCP |
| MAX_ROOMS | 1 (empfohlen für erste Tests) |
| Appdata | Nicht erforderlich |

HTTP und WebSocket teilen sich denselben TCP-Port. Der Homeserver rendert die Grafik nicht; das erledigen die Browser der Spieler. Teste zunächst im Heimnetz. Externe Gäste benötigen eine erreichbare Adresse; für Internetbetrieb HTTPS und WebSocket-fähigen Reverse Proxy mit erhaltenem Host-Header verwenden, vorzugsweise Zugang über VPN/geschützten Testbereich. Unraid-Adminoberfläche niemals als Teil dieses Games öffentlich freigeben.

## Gesundheitscheck und Rollback

Container-Logs in Unraid ansehen oder `curl http://UNRAID-IP:8080/health` (Host-Port anpassen). Unter Packages / GHCR können SHA- und Versionstags nachvollzogen werden. Für Rollback Container bearbeiten, `latest` durch ein zuvor erfolgreich getestetes, tatsächlich vorhandenes Tag ersetzen. Nicht während laufender Partien wechseln: Sessions sind im RAM. Nach einem Rollback im Browser neu laden.
