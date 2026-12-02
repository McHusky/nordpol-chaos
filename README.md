# Nordpol Chaos

**Version 0.1.1 – spielbarer 3D-Multiplayer-Prototyp mit GitHub-/Unraid-Paket**

Ein verschneites Dorf, bunte Wichtel und eine Weihnachtsolympiade für bis zu 100 Spieler in einem Raum. Die Spieler benötigen keine Accounts und keine Installation. Für die Steuerung ist ein Desktop-Browser mit Tastatur und Maus vorgesehen.

Der Name ist ein eigenständiger Arbeitstitel. Das Spiel ist von weihnachtlichen Partyspielen inspiriert, nutzt aber selbst erzeugte geometrische Modelle und eigenen Code. Es enthält keine Original-Assets des Steam-Spiels.

## Schnellstart: GitHub + Unraid

![Spielszene aus dem isolierten UI-Test](preview/gameplay.png)

[**Unraid-Installation und Updates (Deutsch)**](UNRAID_SETUP_DE.md) · [Changelog](CHANGELOG.md) · [Testprotokoll](TEST_RESULTS.md)

Dieses Repository ist für automatisierte Docker-Builds in GitHub Actions und GHCR vorbereitet. Das Ziel `McHusky/nordpol-chaos` ist aus dem Beispielprojekt abgeleitet und kann vor der Veröffentlichung geändert werden. Noch kein Image wurde von diesem Paket auf GitHub veröffentlicht.

- Image nach erfolgreichem Push auf `main`: `ghcr.io/mchusky/nordpol-chaos:latest` (Linux/amd64)
- Unraid-Template: [`unraid-templates/nordpol-chaos.xml`](unraid-templates/nordpol-chaos.xml)
- HTTP und WebSocket über TCP 8080; Host-Port frei konfigurierbar
- Für den ersten Unraid-Test ist ein Raum mit bis zu 100 Spielern voreingestellt. Keine persistenten Spielstände; Updates und Neustarts beenden laufende Partien.
- Kein öffentlicher Community-Applications-Eintrag, keine Lizenzwahl getroffen. Die Icon-Grafik stammt aus dem früheren Konzeptbild und ist kein echter Spiel-Screenshot.

Sobald das GHCR-Paket tatsächlich veröffentlicht und öffentlich pullbar ist, kann auch jeder andere Docker-Host das vorkompilierte Image ohne lokalen Build verwenden:

```sh
docker compose -f compose.ghcr.yaml up -d
# Update, ausschließlich außerhalb laufender Partien:
docker compose -f compose.ghcr.yaml pull
docker compose -f compose.ghcr.yaml up -d
```

Die folgende Anleitung bleibt für lokale Source-Builds und VPS-Installationen gültig. Für Unraid empfiehlt sich stattdessen der XML-Import aus der verlinkten Anleitung.

## 1. In fünf Schritten auf einen eigenen Server

Voraussetzungen: Linux-VPS (z. B. Ubuntu oder Debian), SSH-Zugang, Docker Engine mit Compose-Plugin. Docker muss einmalig installiert werden; siehe die Installationsanleitung unter https://docs.docker.com/engine/install/ für deine Distribution. Die erste Image-Erstellung benötigt Internetzugriff zum Abruf des Python-Basisimages und der Python-Abhängigkeiten.

1. ZIP lokal entpacken und den gesamten Ordner `nordpol-chaos` auf den Server übertragen (z. B. mit SFTP oder `scp -r nordpol-chaos USER@SERVER_IP:~/`).
2. Per SSH auf dem Server anmelden und in den Ordner wechseln: `cd ~/nordpol-chaos`.
3. Spiel starten:

   ```sh
   docker compose up -d --build
   ```

4. Status prüfen:

   ```sh
   docker compose ps
   curl http://127.0.0.1:8080/health
   ```

5. Zum Testen im Browser `http://SERVER_IP:8080` öffnen (Port 8080 muss für diesen HTTP-Test in Server- und Anbieter-Firewall erreichbar sein). Namen eingeben, Farbe und Spieldauer wählen, Raum erstellen, Einladungslink an Teilnehmer schicken. Der Gastgeber startet die Partie.

**Für eine echte Veranstaltung HTTPS verwenden.** Unverschlüsselte Verbindungen sind nur für einen lokalen bzw. kurzfristigen Test gedacht.

### Empfohlene öffentliche Adresse mit HTTPS

Eine eigene Domain bzw. Subdomain, z. B. `weihnachten.example.org`, per DNS-A-Record (und nur bei korrekt eingerichtetem IPv6 optional AAAA) auf den Server zeigen lassen. Ports TCP 80/443 in der Firewall freigeben; optional UDP 443 für HTTP/3. Lege eine `.env` im Projektordner an:

```dotenv
GAME_DOMAIN=weihnachten.example.org
BIND_ADDRESS=127.0.0.1
PORT=8080
MAX_ROOMS=8
```

Ersetze den Beispiel-Domainnamen durch deine echte Domain. Dann:

```sh
docker compose --profile https up -d --build
docker compose --profile https ps
docker compose logs -f caddy
```

Caddy übernimmt Reverse Proxy, WebSocket-Upgrades und das TLS-Zertifikat. Sobald DNS und Zertifikat funktionieren, erreichst du das Spiel unter `https://DEINE_DOMAIN`. Port 8080 bleibt nun an localhost gebunden; schließe ihn auch in der externen Firewall. Für Zertifikate muss der Server die erforderlichen öffentlichen Dienste erreichen können.

### Wartung

```sh
docker compose logs -f game                 # Logs ansehen
docker compose --profile https down         # anhalten (löscht laufende Partien)
docker compose --profile https up -d --build # nach einem Quellcode-Update
```

Server **nicht während einer Partie neu starten**: Der Spielstand liegt im RAM. Die Caddy-Zertifikate liegen dagegen in Docker-Volumes. Keine `down -v` verwenden, wenn diese erhalten bleiben sollen.

## 2. Erst auf dem eigenen Rechner ausprobieren

Mit Docker Desktop/Compose: im entpackten Projektordner `docker compose up --build` ausführen und `http://localhost:8080` öffnen. Einen Raum erstellen und in einem zweiten Browserfenster oder privaten Fenster per Raumcode beitreten. Zum Beenden im Terminal Strg+C.

Alternativ ohne Docker (Python 3.13):

```sh
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python server.py
```

Im Browser `http://localhost:8080` öffnen. Nicht `index.html` direkt doppelklicken: Der WebSocket-Spielserver muss laufen. Python-Pakete werden bei der erstmaligen Installation aus dem Internet geladen. Danach nutzt der Client keine externen CDN- oder Grafikdienste.

## 3. Spielablauf und Dauer

| Dauer | Runden | Durchläufe der sechs Disziplinen |
| --- | ---: | ---: |
| 30 Minuten | 6 | 1 |
| 1 Stunde | 12 | 2 |
| 2 Stunden | 24 | 4 |
| 4 Stunden | 48 | 8 |

Die Lobbyzeit vor dem Start zählt nicht mit. Jede Runde dauert exakt fünf Minuten auf der Serveruhr (30 Sekunden Vorbereitung, 4 Minuten 10 Sekunden Disziplin, 20 Sekunden Auswertung). Die sechs Disziplinen laufen nacheinander; bei längeren Partien wiederholt sich der Zyklus. Die Gesamtwertung bleibt bis zum Finale erhalten. Bei einem Gleichstand gibt es einen geteilten Sieg. Die Siegerehrung bleibt nach Ablauf der gewählten Zeit geöffnet.

Der Gastgeber kann die Zeit vor Spielbeginn ändern, eine laufende Partie vorzeitig beenden und nach dem Finale eine neue Partie vorbereiten. Spieler können mit Raumcode oder Einladungslink hinzukommen, auch nach Start, solange Plätze frei sind. Es gibt keine Eliminierung. Wenn ein Spieler offline geht, bleibt sein Platz während der laufenden Partie reserviert, damit er mit seinem Punktestand zurückkehren kann. Bei Verlust des Gastgeber-Browsers wird nach 45 Sekunden ein anderer verbundener Teilnehmer Gastgeber. Beim Verlassen aller Teilnehmer wird der Raum nach fünf Minuten gelöscht.

### Disziplinen

- Weihnachtsbaum schmücken: Kugeln am Dekostand holen und am Weihnachtsbaum abgeben (+10).
- Plätzchen backen: Zutaten aufnehmen, am Backofen verarbeiten, am Abgabestand liefern (+15).
- Geschenkefabrik: Spielzeug holen, verpacken, am Auslieferstand abgeben (+15).
- Schneeballschlacht: Andere Wichtel mit Schneebällen treffen (+10 pro Treffer).
- Schneemann bauen: Schnee aufnehmen und zum Schneemann bringen (+10).
- Sterne auf dem Eis: Goldene Sterne in der Eis-Arena per E einsammeln (+5 pro Stern, gesammelte Sterne erscheinen neu).

Rundenpunkte werden aus dem Rang in der jeweiligen Disziplin berechnet, maximal 1000 Punkte, Teilnehmer mit null Rohpunkten erhalten null Rundenpunkte. Dadurch zählt jede Disziplin grundsätzlich gleich stark. Alle Rangpunkte summieren sich zur Gesamtwertung.

### Steuerung

| Taste | Aktion |
| --- | --- |
| WASD / Pfeiltasten | relativ zur Kamera laufen |
| Shift | sprinten |
| Leertaste | springen |
| E | an der Station interagieren / Item aufnehmen / abgeben |
| F / Linksklick | Schneeball bzw. in der Lobby gehaltenes Geschenk werfen |
| Q / Rechtsklick | andere Spieler vor dir schubsen |
| Maus mit gedrückter linker Taste ziehen | Kamera drehen |
| V | freie Maussteuerung (Pointer Lock) ein-/ausschalten |
| Escape | Pointer Lock verlassen |

Die Minikarte und goldene Beschriftung markieren das nächste Ziel. Die Würfe und Schubser wirken im gemeinsamen Spiel. Keine fremden Accounts, keine Voice-Chats, keine Ranglisten außerhalb der laufenden Partie.

## 4. Servergröße und Leistung

Startpunkt für **einen Raum mit bis zu 100 Spielern**: 4 vCPU, 8 GB RAM, guter Netzwerkanschluss (1 Gbit/s vorzugsweise; 100 Mbit/s könnte bereits knapp werden). Das ist eine Planungsannahme, keine Zusicherung. Die tatsächliche Leistung hängt von CPU, Netzwerk, VPS-Sharing und Browser-Grafik ab. Die Datenrate hängt von aktiven Spielern und Aktionen ab. Im lokalen 10-Sekunden-Lasttest wurden ca. 75 MB Nutzdaten an 100 Clients geliefert, im Mittel rund 60 Mbit/s ausgehend (ohne zusätzlichen Netzwerk-Overhead). Das kann bei vier Stunden viel Traffic ergeben. Ausreichendes Traffic-Volumen einplanen; bei dieser beobachteten Rate wären es grob 108 GB in vier Stunden, nicht garantiert.

Der Server verarbeitet Regeln und Bewegung mit 20 Hz und verschickt Zustandsbilder etwa 10 Hz. Die Clients interpolieren Positionen. Die Version verwendet bewusst einen einfachen zentralen Python/aiohttp-WebSocket-Server und eigenes WebGL-Rendering statt des zuvor diskutierten Babylon.js/Colyseus-Stacks. Die Modelle werden prozedural erzeugt; es wird kein Grafikpaket gekauft. Wenn WebGL nicht verfügbar ist, steht eine langsamere 3D-Canvas-Kompatibilitätsdarstellung zur Verfügung.

### Lasttest auf deinem Server

Im Projektordner mit einer Python-Umgebung, in der `requirements.txt` installiert wurde:

```sh
python -m unittest discover -s tests -v
python tests/load_test.py --url http://127.0.0.1:8080 --seconds 60
```

Der Test erstellt einen Raum mit 100 WebSocket-Verbindungen, simuliert Bewegung, Sprünge und Würfe und überprüft Gastgeberrechte, Platzlimit, Wiederverbindung und Neustart einer Partie. Bei HTTPS kann auch die öffentliche URL an `--url` übergeben werden. Den Test nur auf einem eigenen oder freigegebenen Server ausführen. Für einen echten Abnahme-Test zusätzlich eine Probe mit realen Browsern, möglichst auf den vorgesehenen Geräten, und einen längeren Test unter Last durchführen. Beobachten: `docker stats`, Netzwerklast, Browser-FPS und Verbindungsabbrüche.

## 5. Stand und bekannte Grenzen

- Spielregeln und alle vier Zeitmodi sind automatisiert geprüft. 100 WebSocket-Testclients wurden parallel verbunden und zehn Sekunden belastet. Die volle Spielzeit von vier Stunden wurde nicht in Echtzeit durchgespielt.
- Browserdarstellung und UI wurden in Chromium isoliert mit einem simulierten Netzwerkzustand und Canvas-Fallback geprüft. Die Testumgebung blockierte lokale Browsernavigation sowie WebGL. Ein echter Browser-zu-Server-End-to-End-Test, der GPU-Renderpfad und Docker/Caddy-Deployment konnten hier nicht geprüft werden. Der Server selbst wurde über echte HTTP- und WebSocket-Verbindungen geprüft.
- Der Low-Poly-Look ist eine einfache, eigenständige Version und nicht auf dem Detailgrad eines kommerziellen Spiels oder des vorherigen Konzeptbilds. Stationen sind interaktive Außenbereiche; keine betretbaren Innenräume, Ragdoll-Physik, aufwendigen Animationen oder Soundeffekte. Baum-/Schneemannaufgaben werden über Punktestand und Itemwechsel abgebildet; die Modelle wachsen nicht für jeden Beitrag. Die Eis-Arena ist eine Sammeldisziplin, keine vollständige Rutschphysik.
- Alle 100 Teilnehmer spielen in derselben Welt. Die einfache Synchronisierung überträgt den Gesamtzustand; kein ausgefeiltes Interest Management oder serverübergreifendes Skalieren. Der 100er-Test ist kein Nachweis für 100 echte 3D-Browser über das öffentliche Internet oder für mehr als einen voll belegten Raum.
- Kein dauerhaftes Speichern, keine Accounts, kein Passwortschutz, keine Admin-Kick-/Moderationsoberfläche und kein vollständiger Schutz gegen absichtliche Störung oder DDoS. Für geschlossene, vertrauenswürdige Veranstaltungen gedacht. Ein Raumcode ist kein Authentifizierungsmechanismus. Bei einer öffentlichen Veröffentlichung erst Zugangsschutz, Moderation, Sicherheitsprüfung und Monitoring ergänzen.
- Work-in-progress: auf dem eigenen Server prüfen, bevor das Spiel für eine größere Veranstaltung eingesetzt wird.

## 6. Projektstruktur

```text
nordpol-chaos/
  server.py                Spielserver, Rooms, Regeln, WebSocket
  public/index.html        Lobby, HUD, Gastgebermenü
  public/style.css         UI-Design
  public/engine.js         3D-Renderer, Welt und Wichtel
  public/game.js           Steuerung, Multiplayer-Client, HUD
  Dockerfile              Server-Image
  compose.yaml             Docker Compose (optional HTTPS)
  Caddyfile                Reverse Proxy
  .env.example             Konfigurationsbeispiel
  requirements.txt         Python-Abhängigkeit
  tests/test_game.py        Regeltests
  tests/load_test.py        100-Client-WebSocket-Test
  TEST_RESULTS.md           Testprotokoll
  preview/                 Screenshots aus isoliertem UI-Test
  icon.png                 Icon aus dem Konzeptbild
  .github/workflows/       Test- und Publish-Workflow
  unraid-templates/        Unraid-XML-Template
  scripts/                 Template-Validierung
  compose.ghcr.yaml        Compose mit vorgebautem GHCR-Image
  UNRAID_SETUP_DE.md       GitHub, Unraid, Updates und Rollback
  VERSION                  Versionsnummer
  CHANGELOG.md             Änderungshistorie
```
