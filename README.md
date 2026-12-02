# Nordpol Chaos

**Version 1.0.0-rc.3** – Release-Kandidat der Weihnachtsolympiade, selbst hostbares 3D-Multiplayer-Browsergame. Eigenständiges Design mit prozeduralen Modellen, ohne Original-Assets des Steam-Spiels.

Ein verschneites Dorf, 128 Wichtel-Kombinationen, neun Disziplinen, freies Chaos und eine Gesamtwertung. Einladungslink statt Installation oder Accounts. Desktop-Browser, Tastatur und Maus. Bis zu 100 Plätze pro Raum; 100 simulierte WebSocket-Verbindungen wurden getestet, nicht 100 echte 3D-Browser über das Internet.

## Schnellstart auf Unraid

**Image:** `ghcr.io/mchusky/nordpol-chaos:latest` · Linux/amd64 · Port `8080/tcp`.

- Bestehende Installation: Dateien auf GitHub übernehmen, Actions abwarten, Unraid **Check for Updates** / **Update**. Kein neues Template und keine neue Portfreigabe erforderlich.
- Neue Installation: [Unraid-Setup](UNRAID_SETUP_DE.md), [XML-Template](unraid-templates/nordpol-chaos.xml).
- [Update auf 1.0 RC](UPDATE_1.0_DE.md) · [Testprotokoll](TEST_RESULTS.md) · [Changelog](CHANGELOG.md)

Wichtig: Ein Neustart beendet laufende Partien. Automatische Container-Updates während der Veranstaltung deaktivieren. Dieses Paket erstellt keinen GitHub-Commit oder externen Build selbst.

## Spielablauf

Der Gastgeber erstellt einen Raum und teilt den Link. Gäste wählen einen Namen, eine Mantelfarbe, eine Mütze und einen Hautton. Vor dem Start kann man das Dorf erkunden, Geschenke aufnehmen, ablegen und werfen, sich mit Schneebällen bewerfen und Emotes benutzen.

| Dauer | Runden | Aktive Spielzeit |
|---|---:|---:|
| 30 Minuten | 6 | 30 min |
| 1 Stunde | 12 | 60 min |
| 2 Stunden | 24 | 120 min |
| 4 Stunden | 48 | 240 min |

Pro Runde: 30 s Vorbereitung, 250 s Wettbewerb, 20 s Auswertung. Lobbyzeit und vom Gastgeber ausgelöste Pausen zählen nicht mit. Die Serveruhr ist maßgeblich; die gewählte Spielzeit ist die aktive Spieldauer. Keine Eliminierung. In jeder Runde erhalten Teilnehmer mit positiven Disziplinpunkten nach Platzierung 100–1000 Gesamtpunkte. Gleichstände erhalten gleiche Punkte. Gesamtwertung nach allen Runden, bei Gleichstand geteilter Sieg.

### Rundenplan

- **Klassisch + Abwechslung:** erste sechs bekannte Spiele, bei längerer Partie folgen die drei neuen Spiele und anschließend gemischte Neuner-Zyklen ohne direkte Wiederholung am Zykluswechsel.
- **Zufallsauswahl:** zufällige Reihenfolge aus allen neun Disziplinen; 30 Minuten enthalten sechs davon. Ab einer Stunde kommen alle neun vor.
- **Eigene Auswahl:** Gastgeber aktiviert mindestens eine Disziplin. Die Auswahl wird in der Reihenfolge der Checkliste wiederholt, bis die Partiezeit erreicht ist. Gut für gezielte Einzeltests.

In längeren Partien kommen zusätzlich Turbo (25 % höhere Bewegungsgeschwindigkeit) und Mondschwerkraft (höhere, längere Sprünge) vor. Tag, Dämmerung und Nacht wechseln nach Runden. Lichtstimmungen und Nordlichter benötigen Babylon.js.

## Erweiterte Welt (rc.3)

Die begehbare Karte umfasst 136 × 106 Spieleinheiten (ca. 2,5-mal die alte Fläche). Bäckerei und Geschenkefabrik sind begehbare Innenräume. Andere Häuser sind weiterhin Kulisse und nicht betretbar. Wände, Möbel, Fließbänder, Bäume und Zäune haben gemeinsame Kollisionsdaten auf Client und Server; niedrige Hindernisse blockieren auch beim Springen. In der Fabrik bewegen sich die Spielzeuge serverseitig auf zwei Fließbändern. Die vier NPC-Wichtel sind animierte Dekoration, keine KI-Mitspieler. Die Babylon-Dächer werden beim Betreten ausgeblendet; der Kompatibilitätsrenderer nutzt offene Dächer. Die Modelle sind weiterhin prozeduraler Low-Poly-Stil.

## Disziplinen

| Spiel | Ablauf | Disziplinpunkte |
|---|---|---|
| Baum schmücken | 40–120 zufällig verteilte Kugeln sammeln und einzeln zum Baum tragen. Seltene Kugeln bringen mehr Punkte; eingesammelte Kugeln erscheinen anderswo erneut. | Rot 10, Blau 20, Gold 35 |
| Plätzchen backen | Bäckerei betreten, Zutaten holen, 2 Sekunden am Ofen bleiben, drinnen abliefern. | 15 je Lieferung |
| Geschenkefabrik | Fabrik betreten, Spielzeug vom bewegten Fließband greifen, 1,5 Sekunden verpacken, zur passenden Farbzone bringen. | 25 je Lieferung |
| Schneeballschlacht | Andere Wichtel mit Schneebällen treffen. | 10 je Treffer |
| Schneemann bauen | Schnee sammeln und zum Schneemann bringen. | 10 je Lieferung |
| Eis-Arena | Goldene Sterne auf der Eisfläche sammeln. | 5 je Stern |
| Nordpol-Rundlauf | Acht Checkpoints in Reihenfolge anlaufen, jeweils mit E bestätigen. | 5 je Checkpoint, 20 zusätzlich je Runde |
| Sternenschatzsuche | Sterne im ganzen Dorf finden und mit E einsammeln. | 10 je Stern |
| Weihnachtsquiz | Auf Antwortfeld A, B oder C gehen und E drücken. Fünf Fragen je Runde, eine Antwort pro Frage. | 20 je richtiger Antwort |

Alle Punktentscheidungen und Objektinteraktionen werden serverseitig geprüft. Die Eis-Arena ist ein Sammelspiel auf einer Eisfläche, keine vollständige Eislaufphysik. Der Rundlauf ist ein Laufparcours, kein Schlittenrennen. Die Spiele sind bewusst unkomplizierte, gemeinsame Wettbewerbe, keine separaten Level oder Teams.

## Steuerung

| Aktion | Taste |
|---|---|
| Laufen | WASD / Pfeiltasten |
| Sprinten | Shift |
| Springen | Leertaste |
| Interagieren / aufheben / abgeben | E |
| Werfen | F oder Mausklick |
| Schubsen | Q oder Rechtsklick |
| Gegenstand ablegen | R |
| Kamera drehen | Maus ziehen oder V für Maussteuerung |
| Winken / Tanzen / Jubeln / Verbeugen | 1–4 (im Stand) |

In Lobby und Vorbereitung gibt es synchronisierte, frei liegende Geschenke sowie die Geschenkekiste. Aufheben mit E, werfen mit F, ablegen mit R. Geschenke können nach dem Wurf wieder aufgesammelt werden, sofern Platz und Position gültig sind. Während Disziplinen bleiben Aufgabenobjekte an die Regeln gebunden. Die Ton-Taste schaltet lokal erzeugten Wind und kurze Spielsignale an/aus. Standard: aus. Grafikqualität (Niedrig/Mittel/Hoch), FPS und Ping sind im Spiel sichtbar.

## Gastgeber und Moderation

Dauer, Rundenplan und optional eigene Spielauswahl werden vor dem Start festgelegt. Pause/Fortsetzen frieren Spieluhr, Bewegungen und Punkte ein. Vorzeitiges Beenden zeigt die Gesamtwertung. Die Raumsperre blockiert neue Gäste; bekannte Sitzungstokens können sich weiterhin verbinden. Über **Spieler verwalten** lassen sich Gäste entfernen. Das widerruft ihre Sitzung; ohne Raumsperre könnten sie erneut beitreten. Das ist keine dauerhafte IP-Sperre. Wer den Raum bewusst verlässt, gibt seinen Platz und seinen aktiven Punktestand auf; bei einem Verbindungsabbruch bleibt die Sitzung während der Partie erhalten. Bei einem länger getrennten Gastgeber übernimmt ein anderer verbundener Teilnehmer automatisch die Rolle. Im Finale kann jeder Teilnehmer ein JSON-Ergebnis mit Gesamtwertung und Rundenhistorie herunterladen. Finalergebnisse bleiben auch bei nachträglichen Abgängen unverändert, solange der Raum existiert.

## Docker / VPS

Vorbereiteter Image-Start:

```sh
docker compose -f compose.ghcr.yaml up -d
```

Oder eigener Build (benötigt Netzwerkzugriff beim Build, nicht beim Spielen):

```sh
docker compose up -d --build
curl http://127.0.0.1:8080/health
```

`http://SERVER-IP:8080` im LAN. Konfiguration in `.env` optional: `PORT=8080`, `BIND_ADDRESS=0.0.0.0`, `MAX_ROOMS=1`. Der Container-Port bleibt 8080. Für einen privaten Test genügt ein kleiner x86-64-Server; für 100 echte Gäste CPU, RAM und vor allem Upload testen. Der lokale WebSocket-Test ist kein garantierter Hardwarebedarf.

Öffentlicher Betrieb: Domain per DNS auf VPS zeigen lassen, `GAME_DOMAIN=deine.subdomain.example`, `BIND_ADDRESS=127.0.0.1` in `.env`, TCP 80/443 freigeben, dann `docker compose --profile https up -d --build`. Caddy übernimmt HTTPS und WebSocket-Upgrade. Bei einem anderen Reverse Proxy den öffentlichen Host-Header und WebSocket-Upgrade erhalten (Same-Origin-Prüfung), interne Ports nicht direkt öffentlich exponieren. Für die RC-Version zunächst LAN, VPN oder geschützte Testgruppe empfehlen; keine vollständige Sicherheitsprüfung oder DDoS-Abwehr enthalten.

## Entwicklung und Qualität

Python 3.13 + aiohttp, Babylon.js aus lokal beim Docker-Build vendorter NPM-Bibliothek, TypeScript-freies ES-Modul-JavaScript, WebSocket, serverautoritativ. Keine externen Grafik- oder Audiodienste beim Spielen. Im Fehlerfall kompatibler WebGL- oder Software-Renderer, letzterer ist erheblich langsamer und hat nicht alle visuellen Effekte. GPU-Beschleunigung im Browser empfohlen.

```sh
python -m pip install -r requirements.txt
npm install --ignore-scripts --no-audit --no-fund --package-lock=false
npm run vendor
python server.py
```

Tests (im Projektordner):

```sh
python -m unittest discover -s tests -v
npm test
python tests/release_network.py
python tests/world_network.py
python tests/world_load.py
python scripts/validate_template.py
# laufender Server, neue leere Instanz:
python tests/load_test.py --url http://127.0.0.1:8080 --seconds 30
# optional echter Browser (Docker-Build inkl. Babylon.js erforderlich):
python -m pip install playwright==1.57.0
python -m playwright install --with-deps chromium
python tests/browser_smoke.py --url http://127.0.0.1:8080
```

GitHub Actions nutzt explizit Ubuntu 24.04 und die Node-24-Actions, prüft Regeln, JavaScript, Netzwerkprotokoll, Template, testet das exakte Docker-Image mit 100 WebSocket-Clients und führt einen echten Zwei-Browser-Babylon-Test aus. Erst danach wird veröffentlicht. `main` -> `latest`; Release-Tags passend zu `VERSION` -> gleichnamiges Image-Tag; zusätzlich `sha-<commit>`. Kein fertiges GHCR-Image oder tatsächlicher GitHub-Push ist Teil des ZIP-Pakets.

## Grenzen vor 1.0 final

- Release-Kandidat, keine belegte Produktionsreife. Echte 100-Browser-Internettests, vierstündiger Echtzeit-Soak-Test, tatsächlicher Babylon.js-Test der neuen Version und Tests auf dem Ziel-Unraid stehen noch aus.
- Keine persistenten laufenden Partien; Container-Neustart beendet die Partie. Ergebnisexport nur aus der noch bestehenden Spielsitzung.
- Grafik und Animationen sind einfache prozedurale Low-Poly-Modelle; keine vollständigen Ragdolls, Schlittenphysik, Voice-Chat, Mobile-Steuerung, Teams, Matchmaking oder gekauften Assets. Das frühere Konzeptbild ist ein Zielbild, kein Screenshot.
- Keine fertige Open-Source-Lizenz festgelegt. Babylon.js-Lizenzhinweise befinden sich in `third-party/`.
