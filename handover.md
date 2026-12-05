# Nordpol Chaos — Developer Handover

**Stand:** 05.12.2026 · rc.18 „Lichterdorf & Party-Gaudi“ ist auf `main` gemergt: PR #15, Merge-Commit `5977fbb`, beide Prüfungen im PR grün, Merge durch Claude mit Erlaubnis des Nutzers. Der Lauf 47514445192 auf `main` brach im Test-Job ab, und zwar an einem uhrabhängigen Test aus rc.11, nicht am Spiel. Das Image ist deshalb nicht veröffentlicht, `latest` = rc.17. Die Korrektur dafür (PR #16, `0cd49f5`) ist gemergt. Der folgende Lauf 47519960943 brach im Image-Test ab: Der Krampus warf den Gastgeber im Browser-Test um, bevor er winken konnte. Die Korrektur dafür (PR #17, `8186db4`) ist gemergt. Der Lauf 47525284685 brach im Image-Test beim Öffnen der Gast-Seite ab (Playwrights 30 s für „load“). Die Korrektur dafür liegt auf Zweig `rc18-fix-page-open` mit Pull Request nach `main`.  
**Nächster sinnvoller Schritt:** Den Korrektur-PR `rc18-fix-page-open` mergen, wenn alle Prüfungen grün sind. Danach den Lauf auf `main` abwarten, dann aktualisiert der Nutzer Unraid. Danach mit echten Menschen ausprobieren und nachjustieren:
- Häufigkeit und Stärke der Bonus-Ereignisse
- Power-ups und Burgpunkte
- Kanone und Glatteis

Die Zahlen stehen in `scripts/make_world.py` (`bonus`, `gaudi`, `snowfight`). Die Startzeit des Gastes im CI-Browser-Test im Blick behalten: rc.17 lag bei 26,1 von 30 s (siehe `TEST_RESULTS.md`). Danach Abschnitt 10: Innenräume weiterer Häuser, Asset-Pipeline und Texturen, Handgesten, Interest Management. Der Nutzer hat wenig Zeit zum Prüfen und wünscht größere, gebündelte Updates. Keine vorschnelle Umbenennung in 1.0 final.  
**Sprache:** Deutsch für Kommunikation, Oberfläche und Anwenderdokumentation; bestehende englische Codebezeichner und Commit-Konventionen beibehalten.

> Diese Datei ist der zentrale Einstieg für einen neuen Entwicklungs-Chat. Sie dokumentiert Projektziele, Entscheidungen, technische Ausgangslage, bereits implementierte Funktionen, bekannte Grenzen und Prioritäten. Sie ersetzt nicht den Quellcode. Den tatsächlichen Repository-Stand vor Änderungen immer mit dem letzten Paket abgleichen. Nach jedem Update diese Datei fortschreiben.

## 1. Auftrag an den nächsten Chat

Der Nutzer möchte Nordpol Chaos eigenständig und iterativ weiterentwickeln lassen. Nicht nach jeder kleinen technischen oder gestalterischen Entscheidung fragen: sinnvolle Entscheidungen selbst treffen, umsetzen, testen und dokumentieren. Der Nutzer installiert Builds auf seinem kleinen Unraid-Testserver und meldet praktische Auffälligkeiten zurück. Die Entwicklung soll nicht bei immer neuen Konzepten stehen bleiben, sondern funktionsfähige, überprüfbare Update-ZIPs liefern.

- Auf bestehendem Code aufbauen, nicht das Spiel neu erfinden oder funktionierende Features entfernen.
- Immer erst `VERSION`, `CHANGELOG.md`, `TEST_RESULTS.md`, aktuelle CI und relevanten Code lesen; falls möglich aktuelles GitHub-`main` mit dem Archiv vergleichen. Eigene Nutzeränderungen nicht blind überschreiben.
- Neue Funktionen client- und serverseitig konsistent implementieren, vorhandene Tests erhalten und Regressionstests ergänzen. Kein Abschalten wichtiger CI-Tests, nur damit ein Build grün wird.
- Das bestehende Docker-/GHCR-/Unraid-Deployment beibehalten. Änderungen am Port, Image, Format oder den Hosting-Anforderungen nur aus gutem Grund und mit klarer Migrationsanleitung.
- Am Ende ein Delta-ZIP für den konkret genannten Vorgängerstand und möglichst ein vollständiges Repository-ZIP erstellen. Auch versteckte Dateien (`.github`, `.dockerignore`, `.gitignore`) berücksichtigen; keine Secrets, Caches oder temporären Dateien beilegen.
- Version an allen relevanten Stellen aktualisieren, Changelog, Update-Anleitung, Testprotokoll und `handover.md` aktualisieren. Geänderte Dateien, Testbefehle, echte Ergebnisse und bekannte Einschränkungen nennen. Commit-Message vorschlagen.
- Kein automatischer GitHub-Push/Deployment angenommen. Der Nutzer übernimmt die Pakete selbst. Ohne ausdrückliche Berechtigung und tatsächlichen Zugang keine externen Änderungen behaupten.
- Keine Hintergrundentwicklung versprechen: während einer laufenden Anfrage möglichst viel real umsetzen. Keine Zeitabschätzungen oder Bestätigungsfragen für unwesentliche Designentscheidungen.

**Startprompt für einen neuen Chat:**

> Lies die handover.md und verwende das beigefügte vollständige Nordpol-Chaos-rc.6-Paket bzw. den neuesten Repository-Stand. Setze die Entwicklung selbstständig fort. Priorisiere tatsächlichen Spielspaß, hochwertige Grafik, flüssige Animationen und intuitive Steuerung, ausgearbeitete Wettbewerbe und Stabilität mit 24–100 Spielern. Erhalte sämtliche bisherigen Funktionen und die vier Spielzeiten, führe die Tests aus und liefere ein GitHub-/Unraid-kompatibles Update-ZIP, ein vollständiges Paket und eine aktualisierte handover.md. Kennzeichne ehrlich, was du getestet hast und was noch in GitHub Actions oder auf meinem Homeserver geprüft werden muss. Keine unnötigen Nachfragen.

## 2. Projektvision und feste Nutzeranforderungen

Ein eigenständiges, selbst hostbares 3D-Multiplayer-Browser-Partyspiel für Weihnachtsfeiern mit **24–100 Teilnehmern**. Inspiration: [Christmas Chaos auf Steam](https://store.steampowered.com/app/3363730/Christmas_Chaos), kombiniert mit einer sozialen Weihnachts-Sandbox und kompetitiven Disziplinen. Keine Original-Assets aus dem Steam-Spiel übernehmen. Arbeitstitel: **Nordpol Chaos**.

- Gäste öffnen einen Link, geben einen Namen ein und sind im selben 3D-Dorf. Desktop-Browser, Third Person, keine Installation, keine Accounts und im Spielbetrieb keine externen Dienste vorausgesetzt.
- Der Gastgeber wählt **30 Minuten / 1 Stunde / 2 Stunden / 4 Stunden**. Wettbewerbe mit durchgehender Gesamtwertung und Gewinner am Ende. Keine vorzeitige Eliminierung. Auch längere Spielzeiten sollen abwechslungsreich bleiben.
- Die Welt ist nicht nur eine Kulisse: herumlaufen, Häuser betreten, Gegenstände greifen und werfen, gegenseitig schubsen/umboxen, auf Bänken sitzen, quatschen und gemeinsam Quatsch machen.
- Wettbewerbe mit echten Aufgaben, z. B. verstreute Weihnachtskugeln suchen und zum Baum tragen, in einer Bäckerei arbeiten oder an einer Geschenkefabrik mit Fließbändern und Wichteln Aufgaben erfüllen. Keine banalen Wege von einem Tisch zum nächsten.
- Große Welt, glaubwürdige Kollisionen: nicht einfach durch Wände, Möbel oder Zäune laufen. Nicht durch Wände interagieren oder punkten.
- Ingame-Voice für alle, Spielerliste mit individuellen und globalen Stummschaltungen, globaler Textchat innerhalb des Raums.
- Viele lustige Emotes, viele **zufällig vom Server zugewiesene** Skins; ausdrücklich keine freie Skin-Auswahl durch die Spieler.
- Cartoon-Spielzeugwaffen (Schneeball-Minigun, Geschenkewerfer etc.) mit passenden Sounds, humorvollem Trefferfeedback, kein realistischer Gewaltstil. Spieler sollen sich spielerisch umboxen können.
- Krampus soll zufällig einzelne Spieler erschrecken; Sound wichtig, derzeit persönliche Einblendung. Individuellen Opt-out beibehalten.
- Das ursprüngliche generierte Konzeptbild zeigt ein detailreiches verschneites Dorf bei Nacht, viele niedliche individualisierte Wichtel, zentralen Weihnachtsbaum, Bäckerei, Geschenkefabrik, fliegende Schneebälle, Nordlicht und dezentes HUD. Das ist das visuelle Zielbild, **kein Screenshot eines implementierten Builds**. Originaldatei aus dem Chat: `a_vibrant_colorful_3d_cartoon_low_poly_winter_chr.png`. Wenn verfügbar, im neuen Chat zusätzlich anhängen.

Leitidee: Die Leute sollen nach den Wettbewerben freiwillig noch im Weihnachtsdorf bleiben. Die vorhandenen Disziplinen besser machen ist wichtiger als wahllos weitere oberflächliche Sammelaufgaben hinzuzufügen. Die beiden Disziplinen aus rc.11 (Schlittenrennen, Tannenbaum-Weitwurf) hat der Nutzer ausdrücklich gewünscht; sie sind bewusst keine Sammelaufgaben, sondern Geschicklichkeit mit eigener Steuerung.

## 3. Letzter Stand und Arbeitsgrundlage

| Gegenstand | Stand |
|---|---|
| Letztes vollständiges geliefertes Archiv | `Nordpol-Chaos-v1.0.0-rc.6-GitHub-Unraid.zip` |
| Letztes Delta | `Nordpol-Chaos-v1.0.0-rc.6-Update.zip` (nur für rc.5 als Ausgangspunkt); rc.7 wird als Git-Zweig statt als ZIP geliefert |
| Version im Paket | `1.0.0-rc.18` auf `main` (PR #15, `5977fbb`). Veröffentlichung fehlgeschlagen: Lauf 47514445192 (uhrabhängiger Test aus rc.11, behoben mit PR #16) Lauf 47519960943 (Krampus im Browser-Test, behoben mit PR #17) und Lauf 47525284685 (Öffnen der Gast-Seite), Korrektur auf Zweig `rc18-fix-page-open`. Image `latest` = rc.17 (`3b76044`, Lauf 47463297791) |
| Öffentlicher Repository-Link des Nutzers | https://github.com/McHusky/nordpol-chaos |
| GitHub Actions | https://github.com/McHusky/nordpol-chaos/actions |
| Image | `ghcr.io/mchusky/nordpol-chaos:latest` |
| Zielsystem | Linux/amd64, Docker, Unraid; kleiner Homeserver zum Testen |

**Wichtig:** Der Nutzer hat früher bestätigt, dass die Deployment-Kette funktioniert, v0.2 läuft und nach dem rc.2-Uhrfix das Spiel läuft. In den letzten Nachrichten bewertet er die weitere Entwicklung positiv, nennt aber konkret Grafik, Maussteuerung, Animationen und fehlenden Krampus-Ton als Schwächen. rc.6 wurde zuletzt geliefert; eine erfolgreiche Installation bzw. ein grüner GitHub-Build von rc.6 wurde danach nicht ausdrücklich bestätigt. Diese Handover-Erstellung prüft lokale Dateien, nicht das aktuelle Remote-`main` oder den Live-Container.

**rc.7 (03.12.2026):** In einer neuen Umgebung mit lokal geklontem Repository entwickelt (Windows 11, Python 3.13, Node 24, Babylon lokal vendort). Erstmals lief der echte Babylon-Renderer im Browser, inklusive Screenshots aller Tageszeiten, Krampus, Quizrunde und 80 gleichzeitiger Wichtel. Ein Git-Zweig ersetzt hier das ZIP-Paket. Auf Wunsch des Nutzers wurde er als PR #1 nach `main` gemergt; GitHub Actions lief grün und hat das Image veröffentlicht. Die GitHub CLI (`gh`) ist auf dem Entwicklungsrechner installiert und angemeldet. Das Unraid-Update übernimmt der Nutzer.

**rc.8 (03.12.2026, nachts):** Der Nutzer bat vor dem Schlafengehen, ohne Rückfragen selbständig weiterzumachen: Maussteuerung und Mausfang per Klick, Boxen, eine interaktivere Welt und die übrigen Punkte dieser Datei. Er arbeitet per TeamViewer: Buchstabentasten kommen dort als Sofort-Tipps an. rc.8 liegt auf Zweig `rc8-claude` mit eigenem Pull Request; das Mergen bleibt dem Nutzer überlassen. Wichtigster Fund: Babylons Szene hängte sich beim Erzeugen selbst an die Eingaben (`attachControl` im `Scene`-Konstruktor) und brach `pointerdown` ab. Dadurch kamen `mousedown`/`mouseup` und `mousemove` bei gedrückter Taste nie im Spiel an. Das erklärt den nicht funktionierenden Klick-Mausfang. Behoben über `scene.detachControl()`, abgesichert durch einen Browser-Test mit echten Mausereignissen.

**rc.9 (03.12.2026):** Der Nutzer hat rc.8 gemergt, bestätigt „Hat funktioniert“ und schreibt, dass noch einiges passieren muss, damit 100 Leute Spaß haben. Er bat, ohne Rückfragen weiterzumachen. Schwerpunkt deshalb auf Mechaniken, die große Gruppen verbinden: Teams mit fairer Durchschnittswertung, ein streunender Krampus, den man nur gemeinsam vertreibt, und ein Schlussspurt mit doppelten Punkten. Zweig `rc9-claude`, Pull Request nach `main`. Gemergt wird nur, wenn der Nutzer es ausdrücklich sagt. Der Nutzer hat PR #4 mergen lassen (`474ee7b`). Der Actions-Lauf auf `main` scheiterte danach an einem alten Gleitkommafehler bei Zeitgrenzen (Emote, dann Hupe; siehe Abschnitt 8). Die Korrektur liegt auf Zweig `rc9-fix-emote-timing` (Pull Request #5).

**rc.10 (03.12.2026):** Der Nutzer hat rc.9 und die Korrektur (PR #5) mergen lassen; der Lauf auf `main` war grün. Danach: „Ich möchte vor allem, dass das Look & Feel besser wird. Es wirkt alles sehr billig.“ rc.10 lässt Regeln und Protokoll unverändert und überarbeitet Oberfläche, Licht, Platz, Baum und Wichtel. Zweig `rc10-claude`, Pull Request nach `main`. Vorher/Nachher-Bilder in `preview/`.

**rc.11 (03.12.2026):** Der Nutzer hat rc.10 (PR #6) gemergt und erfolgreich getestet. Dann: „Das ist ja immer noch alles recht simpel. Cool wäre noch mehr Weihnachtlichkeit. Ein Weihnachtsmann, ein Schlitten mit Rentieren, vielleicht auch als Wettrennen, Tannenbaum-Weitwurf wäre cool.“ rc.11 erweitert die Karte nach Norden um die Nordwiese mit Schlittenbahn und Wurfplatz, stellt den Weihnachtsmann mit Schlitten und Rentieren ins Spiel und bringt die Disziplinen `sleigh` und `treetoss`. Zweig `rc11-claude`, Pull Request nach `main`.

**rc.12 (04.12.2026):** Der Nutzer hat rc.11 (PR #7) gemergt: „Okay, das läuft alles super. Wie können wir das noch verbessern?“ Aus den Vorschlägen hat er „Siegerehrung + Schneemann“ gewählt. rc.12 bringt eine Siegerehrung mit Podest, Pokalen, Feuerwerk und Kamerafahrt, Ehrungen für besondere Leistungen, eine kleine Sternebewertung der Disziplinen im Finale (als Teil des Vorschlags mitgeliefert) und baut „Schneemann bauen“ zu Rollen, Stapeln und Schmücken um. Zweig `rc12-claude`, Pull Request nach `main`.

**rc.13 (04.12.2026):** Der Nutzer hat rc.12 (PR #8) selbst gemergt und auf dem Server aktualisiert: „Läuft super. Mach bitte mit den nächsten Patches weiter.“ Gewählt wurde der nächste offene Punkt aus Abschnitt 10: Spieltiefe für Bäckerei und Fabrik (Rezepte, Backzeiten, Qualität, Bestellungen; Spielzeugarten, kaputte Spielzeuge, Werkbank, Papierfarben, Wunschzettel), arbeitende NPC-Wichtel und mehr Stationen gegen Engpässe bei 100 Spielern. Zweig `rc13-claude`, Pull Request nach `main`.

**rc.14 (04.12.2026):** Der Nutzer hat rc.13 (PR #9) selbst gemergt und auf dem Server aktualisiert: „Läuft super. Mach bitte mit den nächsten Patches weiter.“ Gewählt wurde der nächste offene P1-Punkt aus Abschnitt 10: Spieltiefe für Baum schmücken (seltene Kugeln weiter draußen, gemeinsame Lichterstufen mit Helferbonus, Spitzenstern) und Schneeballschlacht (hochklappende Zielscheiben, Krone und Kopfgeld auf den Schneeballkönig). Zweig `rc14-claude`, Pull Request nach `main`.

**rc.15 (04.12.2026):** Der Nutzer hat rc.14 (PR #10) selbst gemergt und auf dem Server aktualisiert: „Läuft super. Mach bitte mit den nächsten Patches weiter.“ Gewählt wurden die nächsten offenen P1-Punkte aus Abschnitt 10: Spieltiefe für die Eis-Arena (Schneepoller, Kometen, Sternenkette), die Schatzsuche (Truhen mit Hinweisen, schrumpfender Suchkreis, Lichtstrahl) und den Rundlauf (Hürden mit sauberem Sprung oder Stolpern, Rundenzeiten, Raumrekord). Zweig `rc15-claude`, Pull Request nach `main`.

**rc.16 (04.12.2026):** Der Nutzer hat rc.15 (PR #11) selbst gemergt und auf dem Server aktualisiert: „Läuft super. Mach bitte mit den nächsten Patches weiter.“ Gewählt wurden die offenen Punkte aus Abschnitt 10, die dort ausdrücklich als nächster Schritt standen: Tempo-Bonus und Schätzfragen im Quiz sowie Deckung in der Schneeballschlacht (Schneeburgen, die einstürzen und wieder aufgebaut werden). Zweig `rc16-claude`, Pull Request nach `main`.

**rc.17 (04.12.2026):** Der Nutzer hat rc.16 (PR #12) selbst gemergt: „Ich krieg das ja alleine gemerged. Ich gehe mal davon aus, dass alles gut ist. Ich hab leider nicht so viel Zeit um am PC zu checken. Könntest du die nächsten Patches in ein großes Update packen?“ Er nannte drei offene Punkte: Schlittenfahren in der freien Zeit mit kleinem Rodelhang, ein schöneres Dorf (Fachwerk, verschneite Schindeldächer, Schilder, Kränze) und lebendigere Wichtel (Gesichtsausdrücke, Bewegungen im Stehen, Sturz- und Aufstehanimation). Alles kam in ein Update. Zweig `rc17-claude`, Pull Request nach `main`.

**rc.17-Korrektur (05.12.2026):** Der Nutzer hat PR #13 gemergt und Auto-fix eingeschaltet. Dann kam „Seit langem mal wieder ein failure“ mit dem Protokoll von Lauf 47444105131.
- Ablauf: Test-Job grün, Docker-Build grün, Web-Audio grün, Lasttest gegen das Image grün. `browser_smoke.py` wartete 30 s vergeblich auf `document.body.dataset.renderer`, deshalb keine Veröffentlichung.
- Laut Zeitstempeln war die Seite nach höchstens etwa 2 s geladen. Lokal ist der Renderer vor dem Load-Ereignis gesetzt, rc.16 und rc.17 sind beim Start fast gleich teuer (Shader, Puffer, Dreiecke).
- Schluss: Die Abfrage pro Bild (`polling='raf'`) kam nicht durch, weil die ersten Bilder mit Software-WebGL in der CI sehr lange dauern.
- Korrektur:
  - Die Seite misst ihren Start selbst (Init-Skript mit MutationObserver). Die Grenze bleibt 30 s.
  - Der Test wartet bis zu 120 s, um die Zeit abzulesen. Alle Wartestellen fragen per Timer ab.
  - Bei einem Fehlstart gibt der Test Diagnosen und ein Bildschirmfoto aus.
  - Der Image-Job läuft auch für Pull Requests, nur der Schritt „Publish tested image“ ist auf `main` und Tags beschränkt.
  - `tests/test_ci.py` sichert diese Punkte ab.

**rc.17 veröffentlicht (05.12.2026):** PR #14 (`rc17-fix-startup`) gemergt, Lauf 47463297791 auf `main` grün, `latest` = rc.17. Im Browser-Test hatte der Gast den Renderer erst nach 26,1 s (Grenze 30 s). Der Nutzer: „Läuft sehr gut. Wie machen wir weiter mit den Verbesserungen?“

**rc.18 (05.12.2026):** „Ich hätte das gerne grafisch anders. Die leuchtenden Fenster bei den Häusern leuchten durch mehrere Wände durch. Kann man das alles nicht schöner machen? Deine anderen Vorschläge sind auch gut. Kannst du so viel wie möglich in ein großes Update mitnehmen und automatisch mergen, sofern alle Tests durchlaufen? Du kannst gerne 10 Stunden durcharbeiten ohne Rückfragen.“
- **Fenster:** Das Fensterlicht stand im Bloom-Durchgang (Glow-Ebene) ohne Wände davor und schien deshalb durch ganze Häuser.
  - Jetzt liegen schwarze Verdecker in den Wänden, im selben Leucht-Mesh.
  - Die Scheiben haben keinen Bloom mehr. Nachts fallen weiche Lichtpfützen.
  - Dazu neue Fenster, Laternen und Rauch.
- **Orte:** begehbare Wichtelstube und Café Zuckerstern (`public/rooms.js`, `layout.rooms`), Marktbuden mit Satteldach, Wegweiser.
- **Party-Gaudi** (`public/gaudi.js`, `layout.gaudi`): Gruppentanz, Doppelsitzer, Glatteis, Schneeballkanone.
- **Schneeballschlacht 2.0** (`public/snowfight.js`): Power-ups, König der Burg mit Teams, Zielscheiben nie alle gleichzeitig weg.
- **Bonus-Ereignisse** (`public/bonus.js`, `layout.bonus`): Goldene Minute, Schneesturm, Bescherung.
- **Technik:**
  - kompakte Spielerzeilen (`ROSTER_FIELDS`, `restoreRoster` in `wire.js`)
  - Startqualität direkt im Renderer
  - neuer Lasttest `tests/party_load.py`
- Zweig `rc18-claude`, Pull Request nach `main`. Claude merged selbst, aber nur, wenn Test-Job und Image-Test grün sind.

**Archiv-Identifikation (SHA-256, lokal geprüft):**

- Vollständiges rc.6-ZIP: `d27ee2aed0fab0c515ebbdbf2ff6d3792474614c6ec73c3f94fb4dd26b6aae93`
- rc.6-Update-ZIP: `1a8e458565eb81493e3429c4f16568e2c9323ed14d0aea14042482afea6ff714`

Für einen neuen Chat bitte das vollständige ZIP zusätzlich zu dieser Datei hochladen, sofern kein Zugriff auf den tatsächlichen Repository-Quellcode besteht. Das Delta allein enthält nicht alle Dateien. Die Sandbox-Pfade aus alten Chats sind nicht als dauerhaft verfügbar anzunehmen.

## 4. Architektur — so ist das Spiel tatsächlich gebaut

Die ursprünglich diskutierten Ideen TypeScript, Colyseus, Node-Backend und Rapier wurden **nicht** so umgesetzt. Der existierende Stack ist:

| Komponente | Implementierung |
|---|---|
| Game Server | Python 3.13, `aiohttp==3.13.3`, asyncio, `server.py` |
| Rendering | Babylon.js `9.38.0`, beim Docker-Build lokal vendort, kein CDN zur Laufzeit |
| Client | Vanilla ES-Modul-JavaScript, HTML, CSS, kein React/TypeScript-Build |
| Physik | Eigene einfache serverautoritative Bewegung, AABB-/Segmentkollisionen und Impulse; kein Rapier, keine Ragdoll-Engine |
| Netz | WebSocket, 20-Hz-Server-Tick, 10-Hz-Snapshots, horizontale Client-Side Prediction und Snapshot-Interpolation |
| Kompression seit rc.6 | Gzip einmal je Raum für `nordpol-gzip-v1`; ältere Clients weiter JSON; Kontrollnachrichten JSON |
| Voice | Separater Audio-WebSocket (`voice.py`), kein WebRTC, keine externe SFU, kein TURN |
| Persistenz | In-Memory-Räume und Partien, keine Datenbank, kein persistenter Match-Recovery |
| Sounds | Lokale Web-Audio-Synthese; seit rc.7 zusätzlich mitgelieferte MP3s (Musik, Krampus-Gebrüll) aus `public/audio/`; keine externen Audiodienste zur Laufzeit |
| Deployment | Mehrstufiges Dockerfile (Node 24 zum Vendoring, Python 3.13 slim zur Laufzeit), non-root, Healthcheck |

### Server und Protokoll

- HTTP `GET /`, `GET /health`, statische Assets unter `/assets/`.
- Spiel-WebSocket `/ws`, Audio-WebSocket `/voice` (gleicher HTTP-Port 8080). Raumcodes und geheime Sitzungstokens, Reconnect, Hostrolle; Token nicht in Logs oder Beispielen veröffentlichen.
- `Player` und `Room` in `server.py` sind maßgeblich für Bewegung, interaktive Objekte, Punkte, Kollisionen, Timer, Hostberechtigungen und Ereignisse. Obergrenze 100 Spieler je Raum. Raumlimit konfigurierbar.
- `Player.data()` liefert ein positionsgebundenes Array, keine beliebig erweiterbare Objektstruktur. Beim Ändern der Felder `game.js`, Renderer und alle Protokoll-/Browser-/Lasttests mitziehen. Gleiches gilt für Snapshot- und Soundereignisformate.
- `world-layout.json` ist gemeinsame Weltgrundlage; Änderungen an Welt und Kollisionen müssen auf Server, Client, Minimap, Spawns und Tests konsistent sein.
- Kollision und Sichtlinie serverseitig prüfen, nicht allein auf Clientdarstellung verlassen. Gegenstände nur einmal vergeben; Hostaktionen nur für Host; Grenzwerte und Cooldowns erhalten.
- `Room`-Uhr intern als ganzzahlige Mikrosekunden; keine Rückkehr zu Float-Deadline-Subtraktion mit `ceil`. rc.2 war ein konkreter CI-Fix dafür.
- Kompression, begrenzte Sound-/Event-Historien, Chat-Deltas, bounded Voice-Puffer, Spatial Hash für Projektile und Verbindungs-/Raumlimits sind bereits umgesetzt. Details im Code prüfen, bevor man ein zweites System erfindet.
- Aktuell weiterhin überwiegend vollständige Snapshots an alle Spieler desselben Raums. Interest Management und Delta-Snapshots sind **noch nicht** als umfassende Netzwerkoptimierung umgesetzt.
- **Kompakte Spielerzeilen (rc.18):** Die Felder 1, 2, 11, 12 und 20 einer Spielerzeile (Name, Farbe, Mütze, Haut, Outfit; `ROSTER_FIELDS`) gehen nur mit, wenn sie sich ändern. Sonst steht dort `0`.
  - Die volle Liste geht nach jedem Beitritt und jeder Wiederverbindung (`roster_full`) und alle 3 s (`ROSTER_EVERY`) mit.
  - `restoreRoster` in `wire.js` setzt die Werte im Browser wieder ein.
  - Wer `Player.data()` erweitert, muss prüfen, ob das neue Feld sich selten ändert. Nur dann gehört es in `ROSTER_FIELDS`, in beiden Dateien gleich.

### Relevante Dateistruktur

```text
nordpol-chaos/
  server.py                       Player, Room, Uhr, Wettbewerbe, Kollision, WebSocket
  voice.py                        authentifizierter raumbezogener Audio-Relay
  public/
    index.html                    Startmenü, HUD, Host-/Chat-/Voice-/Emote-UI
    style.css                     Layout, Overlay, Krampus, Rundenbanner; ab rc.10 ein Designblock am Ende (Schriften, Glas, Knöpfe)
    game.js                       Eingaben, Netzwerk, Prediction, UI, Spielablauf
    babylon-renderer.js           primärer GPU-Renderer, Welt, Charaktere, Effekte
    engine.js                     Kompatibilitätsrenderer
    avatar.js                     modulare Charaktermodelle und Posen
    motion.js                     Bewegung, Kollision, Prediction, Interpolation
    camera.js                     Maus-Orbit, Zoom, Kamera-Kollision (rc.6)
    visuals.js                    Winterdetails, Partikel (rc.6)
    wire.js                       Gzip-/JSON-Decoding (rc.6)
    atmosphere.js                 Himmel, Licht-Paletten, Leucht-Split, Schneedecke, Fußspuren (rc.7)
    krampus.js                    prozeduraler 3D-Krampus, Ablauf und Platzierung (rc.7)
    music.js                      Wettkampfmusik, Überblendung, Ducking (rc.7)
    audio/                        MP3: Musik und Krampus-Gebrüll mit Herkunftsnachweis (rc.7)
    world-layout.json             gemeinsame statische Weltdaten
    world-layout.js               Client-Zugriff auf Weltdaten
    social.js                     soziale UI-/Spielzeug-/Emote-Helfer
    voice.js                      Browser-Voice-Client
    voice-capture.js              Mikrofonaufnahme
    sfx.js                        synthetische, räumliche Soundeffekte
    nordwiese.js                  Schlittenbahn, Tore, Turbo-Felder, Startaufstellung, Wurfkraft und -bogen; Formeln identisch zu server.py (rc.11)
    santa.js                      Weihnachtsmann, Rentiere, Schlitten, Tanne als Teilmodelle; Flugbahn des Weihnachtsmanns (rc.11)
    festive.js                    Siegerehrung (Ablauf, Banner, Kamerafahrt, Feuerwerk), Schneemann-Modelle und -Hinweise, Schneeregeln identisch zu server.py (rc.12)
    plaza.js                      Lichterbaum & Schneeballkönig: Tafeln, Hinweise, Lichterketten, Spitzenstern, Zielscheiben, Krone; Zahlen aus world-layout wie server.py (rc.14)
    arena.js                      Quizshow & Schneeburg: gespiegelte Regeln (Tempo-Bonus, Zahlenstrahl, Schätzpunkte, Blockhöhe, Mauer-Schub), Tafeln, Hinweise, Schneeblöcke, Zahlenstrahl, Lösungsstern; Zahlen aus world-layout wie server.py (rc.16)
    parcours.js                   Eisbahn, Schatzkarte & Hürdenlauf: gespiegelte Regeln (Kette, Abprallen, Kometenbahn, Suchkreis, Hürdenlinie), Tafeln, Hinweise, Poller, Kometen, Truhen, Lichtstrahl, Hürden; Zahlen aus world-layout wie server.py (rc.15)
    rodel.js                      Rodelhang & freie Schlitten: Höhenprofil, Hangneigung, Schlittenphysik und Ständer gespiegelt zu server.py, Hinweise, Schlittenmodell, Sitzpose, Hang, Ständer, Stangen, Startbogen; Zahlen aus world-layout `sledding` (rc.17)
    village.js                    Fachwerkdorf: Fachwerk, Schindeldächer mit Schnee und Eiszapfen, Giebel, Schornsteine, Fensterläden, Blumenkästen, Kränze, Girlanden, hängende Schilder mit Symbolen (rc.17); seit rc.18 Fenster mit Rahmen und Vorhängen, Verdecker gegen Licht durch Wände, Lichtpfützen, Laternen, Rauch, Marktbuden und Wegweiser
    rooms.js                      Wichtelstube und Café Zuckerstern: Wände mit Türlücke (gespiegelt zu server.py), Möbel, Kamin, Theke, eigenes Dach-Mesh (rc.18)
    gaudi.js                      Party-Gaudi: Schneeballkanone, Glatteis, Doppelsitzer, Gruppentanz, Hinweise (rc.18)
    snowfight.js                  Schneeballschlacht 2.0: Power-ups, Burg mit Fahne, getragene Schutzmütze, HUD-Zeilen (rc.18)
    bonus.js                      Bonus-Ereignisse: Geschenke der Bescherung, Banner, Sturmansicht für Schnee und Nebel (rc.18)
    workshop.js                   Backstube & Werkstatt: Gegenstände lesen, Namen, Backzeiten, Punkte, Hinweise, HUD-Texte, Modelle, Fabrikwichtel; Zahlen aus world-layout wie server.py (rc.13)
  scripts/
    make_world.py                 Weltgenerator
    vendor.mjs                    Babylon und die Schriften Fredoka/Nunito (OFL) samt Lizenzen nach public/vendor kopieren
    validate_template.py          Unraid- und Paket-Validierung
  tests/                          Python, JS, Netzwerk, Last, Browser, Audio
  .github/workflows/docker.yml    Test- und Publish-Pipeline
  Dockerfile
  compose.yaml                    eigener Build, optional Caddy-HTTPS-Profil
  compose.ghcr.yaml               Start aus vorgebautem GHCR-Image
  Caddyfile
  .env.example
  .dockerignore
  .gitignore
  package.json
  requirements.txt
  third-party/                    Babylon-Lizenzhinweise
  unraid-templates/nordpol-chaos.xml
  VERSION
  README.md
  CHANGELOG.md
  TEST_RESULTS.md
  UNRAID_SETUP_DE.md
  UPDATE_1.0_DE.md
  preview/                        ältere/isolierte Test-Screenshots
  handover.md                     diese Datei, neu hinzuzufügen
```

## 5. Aktuelles Gameplay und Regeln (rc.18)

### Ablauf und Gastgeber

| Spieldauer | Runden |
|---|---:|
| 30 Minuten | 6 |
| 1 Stunde | 12 |
| 2 Stunden | 24 |
| 4 Stunden | 48 |

Je Runde 300 s: 30 s Vorbereitung/freies Chaos, 250 s Wettbewerb, 20 s Auswertung. Lobby und vom Host ausgelöste Pausen zählen nicht zur aktiven Spielzeit. Spieler sammeln Disziplinpunkte; daraus platzierungsabhängig 100–1000 Gesamtpunkte für positive Ergebnisse, Gleichstände gleich behandeln. Am Ende Siegerehrung (seit rc.12), Gesamtwertung und Sieger, keine Eliminierung. Seit rc.9 zählen die letzten 30 s jeder Disziplin doppelt (`STRETCH_US`, alle Disziplinpunkte laufen über `Room.gain`; Snapshot-Feld `stretch`). **Bonus-Ereignisse (rc.18, `bonus_tick`, `layout.bonus`):** In 70 % der Disziplinen startet eines zufällig zwischen 15 und 55 % der Wettbewerbszeit, nie im Quiz.
- Goldene Minute: 60 s, alle Punkte doppelt, mit dem Schlussspurt nicht vierfach, nicht im Schlittenrennen.
- Schneesturm: 25 s Wind auf Schneebällen.
- Bescherung: 8 bis 16 Geschenke entlang von Santas Flugbahn, +4, golden +10.
- Snapshot-Felder `bonus` und `bonusGifts`. Die Pause verschiebt alle Zeiten.

Klassischer Ablauf (seit rc.11: Baum, Schlittenrennen, Fabrik, Schneeballschlacht, Weitwurf, Plätzchen, danach die übrigen fünf zufällig), gemischter Ablauf aus allen elf oder eigene Auswahl; längere Partien mit Turbo (+25 % Bewegung) und Mondschwerkraft. Tag/Dämmerung/Nacht wechseln nach Runden.

Host kann Start, Pause, Fortsetzen, vorzeitiges Ende, Raumsperre, Entfernen von Spielern und seit rc.9 den Teammodus (nur in der Lobby) steuern. Bekannte Reconnect-Tokens können trotz Raumsperre weiter verbinden. Hostwechsel bei längerer Trennung; JSON-Ergebnisexport inkl. Rundenhistorie. Entfernen eines Spielers widerruft seine Sitzung, ist aber keine dauerhafte IP-Sperre. Spielstände nur im RAM.

### Welt und elf Disziplinen

Karte 136 × 106 Spieleinheiten (ca. 2,5-fache nominelle Fläche der ersten Karte; nicht alles begehbar), seit rc.11 mit der Nordwiese 136 × 171 (`BOUNDS` = −68…68 × −53…118). Dorfplatz, großer Baum, Marktstände, Wald, Bänke, Zäune, Häuser, Straßenlaternen, Eisfläche, Minimap. Zwei begehbare Innenräume: Bäckerei und Geschenkefabrik. Seit rc.18 zusätzlich Wichtelstube (`lodgeWest`, Kamin, Bänke, Lebkuchentisch) und Café Zuckerstern (`lodgeEast`, Theke mit Kakao), beide mit Türlücke. Die anderen Häuser sind Kulisse. Kollisionen mit Wänden, Fließbändern, Möbeln und Bäumen. Dächer werden im Babylon-Renderer beim Betreten ausgeblendet. Spieler dürfen sich gegenseitig überlappen, damit Eingänge mit vielen Personen nicht verstopfen. Seit rc.8 sind Bänke (Oberkante 0,8 m) überspringbar und begehbar. Zäune (1,15 m, für den Sprung mit 0,1 m Zuschlag) schafft nur ein hoher Sprung mit Lebkuchen oder niedriger Schwerkraft; man kann auch auf ihnen stehen. Gleiche Regel in `server.py` (`OBSTACLE_TOPS`, `solid`, `ground_height`) und `motion.js`. Wände, Fließbänder, Stände, Bäume und Laternen bleiben fest.

**Interaktive Welt (rc.8):**
- **Marktstände** (`market.js` und `STALL_TREATS` im Server, gleiche Reihenfolge): Kakao (+20 % Tempo), Lebkuchen (+30 % Sprungkraft), Überraschungsgeschenk. Je 12 s, 25 s Wartezeit je Spieler, nur in Lobby/Vorbereitung, endet beim Disziplinstart.
- **Acht goldene Glöckchen** (`world-layout` `bells`, Bitmaske je Spieler). Eines hängt über einer Bank: Die Hände reichen 1,2 m über die Füße.
- **Geschenkeregen** alle 150–240 s in Lobby/Vorbereitung, bis zu zehn Geschenke im 40er-Budget.
- Spielerdaten (`Player.data`) haben vier neue Felder am Ende (Index 23–26: Leckerei, Restdauer, Stand-Wartezeit, Glöckchen-Maske).

**Teams (rc.9, `public/teams.js` und `TEAMS` im Server, gleiche Reihenfolge):**
- Modus `auto` (Standard), `off`, `2`, `4`; Host-Befehl `{t:'teams'}` nur in der Lobby. `team_count()`: auto = 0 unter 4 Spielern, 2 unter 12, sonst 4; nie mehr Teams als Spieler online, weniger als 2 heißt aus.
- `assign_teams()` beim Start: gemischt, reihum, also höchstens ein Spieler Unterschied. `join_team()` für Nachzügler: kleinstes Team, bei Gleichstand weniger Teampunkte. Reconnect behält das Team. Bei `reset()` werden Teams gelöscht.
- Teamrundenwertung in `award()`: Durchschnitt der Rundenpunkte (100–1000) aller gewerteten Mitglieder (online oder mit Punkten), gerundet. Damit haben große Teams keinen Vorteil. Einzelwertung unverändert.
- Snapshot: Spielerfeld 27 `team`, Raumfelder `teamMode`, `teams` (`[key, Punkte, Mitglieder online]`), `teamRound` (Auswertung/Finale), `finalTeams` (Finale). Export: `teams` und `team` je Ergebnis.
- Schneeballschlacht: Treffer auf das eigene Team zählen nicht (Treffer und Rückstoß bleiben).
- Client: Teamleiste (2×2) über der Gesamtwertung, Abzeichen an Namen und in der Rangliste, instanzierte Ringe `team:<key>` unter den Füßen (nicht im Sitzen), Minimap in Teamfarben, Teamzeilen in Rundenergebnis und Finale.

**Streunender Krampus (rc.9, Server `krampus_tick`, Client `krampusRoamParts` in `krampus.js`):**
- Nur bei `chaos_allowed()` (Lobby, Vorbereitung, ohne Pause); beim Disziplinstart verschwindet er sofort. Erstes Erscheinen nach 70–130 s, dann alle 160–260 s. Er steigt am Versteck (`KRAMPUS_DENS`, ±64/±48) nahe einem zufälligen Wichtel auf, 1,2 s Aufstehen, 50 s Jagd, danach Flucht zum nächsten Versteck.
- Jagt den nächsten Wichtel in 26 m (`KRAMPUS_SIGHT`). Tempo 6,8 (Sprint 9 entkommt, Gehen 6 nicht), Flucht 9,5. Wegfindung: Gerade bei freier Linie (`clear_line`), sonst Breitensuche auf einem 1,5-m-Raster (`nav_grid`, 8 Richtungen ohne Eckenschneiden, Neuplanung alle 0,7 s, Entklemmen nach 0,8 s).
- Fang im Radius 1,15 m: 1,3 s umgefallen, Gehaltenes fällt (Geschenk wird Requisite), 5 s Schutz. Kein Punktverlust. Nicht gejagt werden Sitzende, Leute in Innenräumen, Umgefallene, Geschützte und alle mit `scare_off`.
- Schneebälle im Radius 1,25 m zählen als Treffer. Nötig sind `5 + ceil(n/8)` (n = jagbare Spieler beim Erscheinen). Dann Flucht, fünf Geschenke fallen, die meisten Treffer werden angekündigt.
- Snapshot `krampus`: `[x, z, Winkel, flieht, Treffer, nötig, Alter, Ziel-ID]`. Sounds `krampusRoar` (räumlich) und `krampusCatch`.
- Die persönliche Abschaltung (`chaosScareOff` in localStorage) wird seit rc.9 per `{t:'prefs', scareOff}` an den Server geschickt. Wer abgeschaltet hat, wird weder gejagt noch privat erschreckt. Im Client sind für ihn Modell, Minimap-Punkt, Gebrüll und Fang-Sound ausgeblendet (`updateRoam`, `roarAt`). Nur die Statuszeile zeigt „(für dich ausgeblendet)“.

**Nordwiese und Weihnachtsmann (rc.11, `public/nordwiese.js`, `public/santa.js`, Server-Abschnitt „rc.11 Nordwiese“):**
- Gelände nördlich des Dorfes (z ≈ 50–118), Eingang durch den Torbogen „NORDWIESE“ bei z = 50,5. Weltdaten in `world-layout.json`: `track`, `toss`, `santa`, Stationen `firpile1–3`, Requisiten `firpile`, `sleigh`, `reindeer` (der geparkte Schlitten ist fest).
- Bahn: Stadion-Oval um (0; 85,5), Geraden ±34, Radius 21, Breite 6,5, Länge 4·34 + 2π·21 ≈ 267,9 m. Bahnkoordinaten `s`/`d` über `track_point`/`track_offset`/`track_coords` (Server) und `trackPoint`/`trackOffset`/`trackCoords` (Client), Referenzwerte in `test_rc11.py` und `nordwiese.test.js` identisch. 16 Tore (`gate_s`, Torfenster `gate_hit`), Ziel bei Tor 0, 8 Runden, vier Turbo-Felder (`boosts` als `[s, d]`), Startaufstellung `grid_slot` (7 je Reihe, 1,8 m, Reihen 2,6 m).
- Rennen (`sleigh`): `line_up()` beim Disziplinstart, Countdown 3 s ab Wettbewerbsbeginn (`race_go`, verschiebt sich mit Pausen). Bewegung über Schwung und Bodenhaftung (`grip` 1,9; Tempo 13, Sprint 16, neben der Bahn ×0,55, Turbo ×1,4 für 1,4 s). Client-Vorhersage `sleighVelocity` in `motion.js`. Punkte über `gain()`: 5 je Tor, +20 je Runde, Ziel nach 8 Runden mit Bonus 60/50/40/30/25/20, danach 15. Kein Springen/Schubsen. `progress[id] = [Tore, Platz, Turbo-Rest]`, Raumfeld `go` = Countdown-Rest.
- Weitwurf (`treetoss`): Aufstellung hinter der Linie x = −30, Feld z 72–99. Tanne nur am Stapel (`near` ≤ Radius 2,2) und nur im Wettbewerb. Aktionen `charge` und `toss`. Kraft `toss_power(Haltezeit)` als Dreieck mit Periode 1,6 s (voll bei 0,8 s), Weite 8 + 34·Kraft, mit Anlauf ×1,12. Haltezeit höchstens 6 s (`TOSS_MAX_HOLD`, als Endzeitpunkt). Übertreten (Werfer jenseits der Linie) oder Landung außerhalb des Feldes: 0. Sonst Meter ab Linie, mindestens 1, beim Aufprall über `gain()` gutgeschrieben; Summe aller Würfe zählt. Höchstens 150 Würfe gleichzeitig unterwegs/sichtbar (`TOSS_LIMIT`). Raumfeld `tosses` = `[seq, id, x0, z0, x1, z1, Alter, Flugdauer, Punkte, Status 0/1 Übertreten/2 Aus]`, `progress[id] = [Bestweite, Würfe, lädt]`.
- Weihnachtsmann: Platz (10; 55,8), Blick zum Dorf. Mit E in `chaos_allowed()` ein Geschenk, 45 s Abklingzeit je Spieler (`last_santa`), Reichweite 2,4 m, Hände müssen frei sein. 6 s vor jedem Geschenkeregen Flug von 14 s (`santa_tick`, Raumfeld `santa` = Flugalter oder `null`, Ereignistext). Posen im Client: winken, Fahne (Countdown), Schiedsrichter (Weitwurf).
- `Player.data()` ist unverändert. Neue Sounds `jingle`, `boost`, `toss`, `thud`, `finish`.

**Siegerehrung, Ehrungen, Bewertung (rc.12, `public/festive.js`, Server-Abschnitt „rc.12 award ceremony“):**
- `finish()` ist der einzige Weg ins Finale (Zeitablauf über `update_phase`, Gastgeber über `stop`): `award()`, `capture_final()` (inkl. `final_awards`), Phase `final`, Aufräumen, Ereignistext, `begin_ceremony()`, zuletzt `announce_team_winner()` (das Team-Ereignis muss das letzte bleiben, `test_rc9`).
- Podest südlich des Baums (`world-layout` `podium`: Stufen `[Platz, x, z, Oberkante]` bei z = −8,6, 1,6 × 1,6 m, Oberkanten 0,9/0,65/0,45; Publikum ab z = −12,6 in Reihen zu 15 mit 1,15 m Abstand, Reihen 1,5 m). Die Stufen sind dauerhafte Hindernisse, wie Bänke überspringbar (`JUMPABLE` `podium: 0` in Server und `motion.js`). Siegerblick `PODIUM_FACING` = π (Süden), Publikum schaut nach Norden.
- `begin_ceremony`: Wettkampf-Rangfolge, `honours` = `[Platz, [Namen], Punkte]` nur mit Punkten > 0; höchstens zwei Online-Gewinner je Stufe (x ± 0,3) per `place_player`, `podium` = `[[id, Platz]]`; alle anderen nach Rang in Reihen von der Mitte nach außen, blockierte Plätze werden übersprungen.
- Ablauf `CEREMONY_BEATS` (gleiche Liste `BEATS` in `festive.js`): 7 s Platz 3, 10,5 s Platz 2, 14 s Sieg, 18 s Team, 21 s Ehrungen, 26 s Ende (`CEREMONY_SECONDS`). `ceremony_tick` feuert jeden Schritt einmal per Endzeitpunkt. Ehrung: Ereignistext, `fanfare` + Konfetti, `item = 'trophy1..3'`, Emote `cheer`. `on_podium()` friert Gewinner bis zum Ende ein (Tick überspringt Bewegung, Eingabewinkel wird ignoriert).
- Ehrungen `AWARDS` (17 Kategorien, seit rc.13 20 mit `orders`, `wishes`, `repairs`, seit rc.14 23 mit `topstars`, `targets`, `kinghits`, seit rc.15 27 mit `comets`, `chests`, `runlap` als Minimum, `hurdles`) aus `Player.stats` (`count`, `record`; `lap` als Minimum, Pausen werden aus `lap_at` herausgerechnet). Glöckchen zählen über die Bitmaske. Bis zu vier Namen, Zahlen mit deutschem Komma.
- Bewertung: Befehl `{t:'rate', game, stars}` nur im Finale, `stars` als echte Ganzzahl 1–5, nur gespielte Disziplinen (`played()` aus der Historie), Abklingzeit 0,2 s; die letzte Stimme je Spieler und Disziplin zählt. Neue Ehrung setzt die Stimmen zurück.
- Snapshot `ceremony` (nur im Finale): `{age, honours, podium, awards, played, ratings}` (`ratings` = Zählungen 1–5 je Disziplin). Export (`report`) zusätzlich `podium`, `awards`, `ratings` (Durchschnitt, Stimmen, Verteilung).
- Client: Banner `#ceremony` (`ceremonyBeat`), Kamerafahrt `ceremonyCamera` (aus bei Bewegung, Mausdrehung oder Ziehen nach 1,5 s), Feuerwerk `fireworks`/`fireworkBursts` (deterministisch aus dem Alter, 56 Raketen alle 0,45 s, Funken als leuchtende Thin-Instances `spark:0..4`), Knall mit `spatialMix`. Ergebnisfenster während der Ehrung ausgeblendet; „Gesamtwertung zeigen“ überspringt. Der Gastgeber-Knopf `#reset` wandert während der Ehrung in `#ceremonyActions` und danach zurück ins Ergebnisfenster. Weihnachtsmann steht im Finale mit Pose `cheer` neben dem Podest.

**Schneemann (rc.12, `snowman_interact`, `snowman_done`, Zahlen in `world-layout` `snowman`):**
- Tiefschnee `snowy(x, z)`: außerhalb des Platzes (r 12,5), der Wege (`WORLD.paths`, auch von `engine.js` gezeichnet), der Eisfläche (r 12,5) und der begehbaren Häuser. Gleiche Funktion in `festive.js`.
- Leere Hände: an „Herr Frost“ (Station `snowman`) Deko, am Schneehaufen Kugel r 0,45, sonst im Tiefschnee r 0,3. Rollen (nur Wettbewerb, am Boden, im Tiefschnee): `r² += 0,012 · Strecke`, höchstens 1,1; Tempo × `ball_speed(r)` bis 0,65. Client-Vorhersage nutzt `ballSpeed`.
- Mit Kugel: auf einen erreichbaren Stapel (`r + 1,5` um den Fuß, freie Sicht), wenn `0,4 ≤ r ≤ oberste − 0,1`; sonst als Fuß ab r 0,7 (Mittelpunkt r + 0,45 vor dem Wichtel, Tiefschnee, nicht blockiert, freie Sicht, Kartenrand, 2,4 m Abstand, höchstens 80). R lässt die Kugel fallen (`ball` = 0).
- Fertig mit drei Kugeln: je Beteiligtem `round(40 · r³)` je eigener Kugel + 15, Riese (Fuß ≥ 0,95) + 10 und Ansage, alles über `gain()`. Deko (`deko`): bis zu drei Teile (Nase, Hut, Schal) an fertigen Schneemännern, 5 Punkte. Rundenwechsel leert `snowmen` und `ball`.
- Snapshot `snowmen` = `[[id, x, z, Blick, [Radien], Deko]]` in Wettbewerb und Auswertung; `progress[id] = [Kugelradius oder 0, fertige Schneemänner]`. Teile `snow:ball/face/nose/hat/scarf/buttons/arms` als Thin-Instances (Kapazität 360 Kugeln).

**Backstube & Werkstatt (rc.13, `public/workshop.js`, Server-Abschnitt „rc.13 Backstube & Werkstatt“, Zahlen in `world-layout` `bakery` und `factory`):**
- Gegenstände bleiben Zeichenketten in `Player.item`: `dough-<butter|ginger>[-<star|heart|tree>]`, `cookie-<teig>-<form>-<pale|golden|burnt>[-<icing|sprinkles>]`, `toy-<teddy|train|robot|rocket>[-broken]`, `gift-<red|green|blue>-<art>`. `parseItem` im Client muss jede Server-Variante lesen (70 Stück, `workshop.test.js`).
- Bäckerei-Stationen: `flour`/`spice` (Teig), `cut_star`/`cut_heart`/`cut_tree` (Arbeit 0,6 s), `oven`/`oven2`/`oven3`, `icing`/`sprinkles` (Arbeit 0,6 s), `cookies`/`cookies2` (Abgabe). Fabrik: `wrap_red`/`wrap_green`/`wrap_blue` (1,5 s, `PAPERS`), `repair`/`repair2` (1,5 s, +5), `delivery_*` unverändert. `wrap`/`wrap2` gibt es nicht mehr.
- Öfen: `room.trays` = `[id, Spieler, Ofen, Teig, Form, Start]`. `tray_quality` vergleicht Endzeitpunkte: unter 4 s roh, ab 4 hell, ab 6,5 goldbraun, ab 11 verbrannt. Höchstens 2 Bleche je Spieler (`BAKERY['trays']`); E am Ofen nimmt das älteste eigene, nicht rohe Blech. `resume()` verschiebt die Startzeiten um die Pause. Rundenwechsel, Finale und Ergebnis leeren `trays` und `orders`.
- Arbeit mit Zeit über `p.work`/`p.work_station`; `advance_work` bricht ab, wenn die Station außer Reichweite ist, `work_done` setzt Form, Verzierung, Reparatur oder Papier.
- Punkte (alle über `gain()`): goldbraun 15, hell 8, verbrannt 3, verziert +5; Bestellung +20 (goldbraun) bzw. +10 (hell), verbrannt erfüllt nie. Fabrik 25, Wunsch +15, Reparatur +5. Kaputt mit 15 % beim Erzeugen auf dem Band.
- Bestellungen/Wünsche: `room.orders` = `[id, Teig, Form, Verzierung oder '']` bzw. `[id, Art, Farbe]`. `fill_orders()` (Start und jeder Tick) füllt auf `3 + online // 12`, höchstens 8, nie doppelt; die älteste passende zählt (`deliver_cookie`, `deliver_gift`), Ersatz sofort. Ereignistexte 🧾/📜, Sound `order`.
- Snapshot: `orders` (nur im Wettbewerb von `cookies`/`gifts`), Fließband-Zeilen `[id, Band, x, z, Art, kaputt]`, `progress` in der Bäckerei = eigene Bleche `[Ofen 0–2, Teig 0–1, Form 0–2, Sekunden]` (nur Spieler mit Blechen). `Player.data()` unverändert.
- Client: `bakeryTarget`/`factoryTarget` wählen die nächste Station nach der ältesten passenden Bestellung, `bakeryHint`/`factoryHint` zeigen „[ E ]“ nur bei `< r − 0,05`, `bakeryPanel`/`factoryPanel` im Aufgabenfeld (das Wort „Fließband“ braucht `browser_smoke.py`). Ton bei neuem goldbraunem eigenem Blech. Renderer: Item-Batches aus `workshopItems()`, Ofenfeuer `shop:fire` (Glow) und Rauch `shop:smoke` aus `ovenLoad`, kaputte Spielzeuge wackeln, rauchen und sprühen Funken. `WorkerCrew` (rein im Client, aus den Fließband-Zeilen abgeleitet): je Band ein Wichtel, der auflegt, und einer, der Durchgelaufenes auffängt.

**Lichterbaum & Schneeballkönig (rc.14, `public/plaza.js`, Server-Abschnitt „rc.14 Lichterbaum & Schneeballkönig“, Zahlen in `world-layout` `treefest` und `snowfight`):**
- Kugeln: `new_ornament` wählt erst die Farbe (Gewichte 65/27/8 wie bisher), dann den Abstand ab `treefest.ring[Farbe]` (17/25/40 m) bis `outer` (63 m).
- Lichterstufen: `tree_need()` = `stage + perPlayer · online` (6 + 2 je Wichtel). Stufe k leuchtet ab `k · need` gelieferten Kugeln (`tree_count`). Eine `while`-Schleife in `deliver_ornament` kann mehrere Stufen auf einmal zünden.
  - Jede Stufe gibt allen in `tree_helpers` (wer in dieser Runde eine Kugel brachte) `gain(stageBonus)`, also im Endspurt doppelt. Dazu Burst, Sound `treestage` und Meldung ✨.
  - Nach Stufe 3 folgt `spawn_top_star`.
- Spitzenstern: `room.top_star` = `{x, z, carrier, placed}`, Gegenstand `topstar`. Er erscheint im Ring `starRing` (40–63 m), frei und im Freien (Ersatzpunkt 0/40).
  - E nimmt ihn mit freien Händen innerhalb `reach` (2,2 m) und mit freier Sicht (`take_top_star`, vor dem Kugel-Aufheben).
  - E mit Stern am Baum (`near(p,'tree')`): `place_top_star`, +50, Zähler `topstars`.
  - `star_tick` lässt ihn dem Träger folgen. Ist der Träger offline oder hält ihn nicht mehr (R, Umboxen), bleibt der Stern an der letzten Position liegen.
  - Rundenende: nicht gesetzt → `top_star=None` und `topstar` aus allen Händen. Wechsel der Disziplin setzt Stufe, Helfer und Stern zurück.
- Zielscheiben: `room.targets` = `[id, x, z, 'elf'|'gold', sichtbar ab]`. Anzahl `clamp(4 + online//4, 1, 16)`, Ring 8–26 m, 3 m Abstand, frei und im Freien, golden mit 15 %.
  - Treffer im Geschossloop vor den Wichteln: nur sichtbare Scheiben, Radius 0,75, Ballhöhe unter 1,75. Punkte +5/+15, Zähler `targets`, Sound `targethit`. Neue Scheibe nach `respawn` (1,5 s).
  - `targets_tick`: Wegklappen bei `not t < sichtbar_ab + life` (9 s), neue Scheibe nach 0,4 s. `resume()` verschiebt `sichtbar ab` um die Pause.
- Schneeballkönig: `update_king` nach jedem Tick der Schneeballschlacht. Krone für den Online-Wichtel mit den meisten `raw` (mindestens 30). Bei Gleichstand bleibt der König, offline gibt sie ab. Sound `crown` und Meldung 👑.
  - Treffer auf den König: zusätzlich `gain(kingBonus)` (+15), Zähler `kinghits`. Die Teamregel bleibt (kein Punkt für Teammitglieder).
- Snapshot:
  - `treeFest` (nur Baum in Wettbewerb und Ergebnis): `stage`, `stages`, `count`, `need`, `helpers`. Dazu `star` (nur liegend), `carrier` und `placed` (Name).
  - `targets`: nur sichtbare Scheiben, mit Alter statt Startzeit.
  - `snowKing` (Spieler-ID).
- Client:
  - `treePanel`/`snowPanel` im Aufgabenfeld; das Feld ist jetzt auch in der Schneeballschlacht sichtbar, „Gold 35“ braucht `browser_smoke.py`.
  - `treeHint`/`snowHint` zeigen „[ E ]“ nur bei `< r − 0,05`. Minimap mit Stern, Scheiben und Krone. `targetsNow` lässt das Alter zwischen Snapshots weiterlaufen.
  - Renderer: `plazaParts(view, t, add)` zeichnet für Babylon und den Software-Pfad. Dazu gehören Lichterketten (`bulbPositions`/`beadPositions`, Birnen mit eigenem unbeleuchtetem Material und Glow), Stern am Boden, Stern mit Lichterkranz, Zielscheiben (`targetPitch`: 0,35 s hoch, 0,4 s weg) und Krone.
  - Der Stern auf der Baumspitze ist **nicht mehr im Dorfmodell** (`engine.js`), sondern kommt aus `plazaParts`. `view.top=false` lässt die Spitze leer, das gilt nur beim Schmücken bis zum Aufsetzen.

**Eisbahn, Schatzkarte & Hürdenlauf (rc.15, `public/parcours.js`, Server-Abschnitte „rc.15“ nach `update_king` und `race_checkpoint`, Zahlen in `world-layout` `icerink`, `treasure` und `hurdles`):**
- Gespiegelte Helfer (gleiche Formeln in `server.py` und `parcours.js`, Referenzwerte in `test_rc15.py` und `parcours.test.js`): `on_ice`/`onIce`, `chain_points`/`chainPoints`, `bumper_bounce`/`bumperBounce`, `comet_step`/`cometStep`, `zone_radius`/`zoneRadius`, `hurdle_cross`/`hurdleCross`. Die Eisfläche ist `icerink.center` (36/34) mit Radius 12, wie die alte Eis-Station.
- Schneepoller: fünf Kreise in `icerink.bumpers` (`[x, z, r]`). `bollards()` läuft nur im Eis-Wettbewerb unter 1 m Höhe, stößt den Wichtel hinaus und spiegelt den Rutsch-Schwung (`bounce` 0,9). Sound `bump` nur bei Aufprall über 3 m/s und höchstens alle 0,25 s (`last_bump`). Die Client-Vorhersage macht dasselbe für den eigenen Wichtel. Sterne (`new_star`) liegen mindestens 0,8 m neben den Pollern.
- Kometen: `room.comets` = `[id, x, z, vx, vz, sichtbar ab]`. Anzahl `clamp(1 + online//10, 1, 4)`. `comets_tick` bewegt sie mit `comet_step` (Rand bei Radius − 1, Poller mit Radius 0,5, kein Tempoverlust) und füllt auf.
  - `catch_comet` (E, vor den Sternen in `interact`): nächster sichtbarer Komet innerhalb `cometReach` (2,4 m). Punkte über `ice_points`, Zähler `comets`, Burst und Sound `comet`. Der Ersatz startet am Rand und ist 3 s unsichtbar (`cometRespawn`).
  - Sternenkette `ice_points(p, t, base)`: Fang vor `chain_at + chain` (4 s, Endzeitpunkt) verlängert `p.chain` bis `chainMax` (5), sonst beginnt sie bei 1. Punkte `base + 2 · (Kette − 1)`. Gilt für Sterne (5) und Kometen (20), alles über `gain()`.
  - `progress` im Eis-Wettbewerb: `{id: [Kette, Restsekunden]}` nur für laufende Ketten.
- Schatztruhen: `room.chests` = `[id, x, z, Kreis-x, Kreis-z, versteckt bis, Ort]`. Anzahl `clamp(1 + online//8, 1, 5)`. `new_chest` wählt einen freien Ort aus `treasure.spots` (15 × `[x, z, Hinweis]`), sucht bis 4,5 m daneben einen freien Platz im Freien und setzt den Kreismittelpunkt höchstens `zone[1] · 0,6` daneben, damit auch der kleinste Kreis die Truhe enthält.
  - Suchkreis `zone_radius(Alter)`: linear von 16 auf 6 m bis `reveal` (45 s), danach Lichtstrahl im Client.
  - `open_chest` (E, vor den Sternen): Reichweite 1,8 m, freie Sicht. +40, Zähler `chests`, Burst, Sound `chest`, Meldung 🗝️ mit dem Hinweis. Der Ersatz liegt an einem anderen Ort und bleibt 2 s versteckt. Sterne der Schatzsuche geben weiter 10 (`treasure.star`).
- Hürden: `hurdles.list` = `[x, z, Laufrichtung, Teilstrecke]`, eine je Teilstrecke zwischen zwei Checkpoints, erzeugt von `_hurdle()` in `make_world.py`. Breite 5 m, Latte 0,5 m.
  - `hurdle_check(p, alt_x, alt_z, t)` im Tick vor `race_checkpoint`: Teilstrecke `(checkpoint − 1) % 8`, Überqueren nur vorwärts und innerhalb der Breite (`hurdle_cross`). Jede Hürde zählt je Runde einmal (`hurdle_mark[i] = checkpoint`).
  - Bei `p.y ≥ clear` (0,3 m): +3, Zähler `hurdles`, Sound `hop`. Sonst: `hurdles_down[i] = t`, `knock_until` um 0,6 s, Rutsch-Schwung weg, Sound `hurdle`. Eine liegende Hürde ist bis `down + reset` (2,5 s) für alle neutral.
- Rundenzeiten: `finish_lap` bei jeder vollen Runde. Die erste volle Runde startet nur die Uhr (`run_at`). Danach Zeit auf 0,1 s, `record('runlap', …, low)`, `run_best`, Raumrekord `room.run_record = [Name, Sekunden]` mit Sound `bonus` und Meldung ⏱️. `progress` im Rundlauf: `[Checkpoint, laufende Rundenzeit oder −1, Bestzeit]`.
- Pause: `resume()` verschiebt `chain_at`, `run_at`, Kometen- und Truhenzeiten und `hurdles_down`. Ergebnisphase und Finale räumen Kometen, Truhen und liegende Hürden weg; `runRecord` bleibt in den Ergebnissen sichtbar.
- Snapshot: `comets` (nur Eis-Wettbewerb, sichtbare als `[id, x, z, vx, vz]`), `chests` (nur Schatzsuche im Wettbewerb, sichtbare mit Alter), `hurdles` (`[[i, Alter]]` liegender Hürden, nur Rundlauf im Wettbewerb), `runRecord` (Rundlauf in Wettbewerb und Ergebnis). `Player.data()` unverändert.
- Client:
  - `icePanel`/`huntPanel`/`racePanel` im Aufgabenfeld. `iceHint`/`huntHint`/`raceHint` zeigen „[ E ]“ nur bei `< r − 0,05`. Die Schatzsuche zeigt im Kreis „kalt“ bis „heiß“ (`heat`), eine Truhe im Lichtstrahl führt direkt zur Truhe.
  - `cometsNow` rechnet die Kometen zwischen Snapshots in 0,05-s-Schritten weiter, `chestsNow`/`hurdlesNow` lassen das Alter laufen.
  - Renderer: `parcoursParts(view, t, add)` für Babylon und den Software-Pfad (`fallbackParcours`, ab 60 m ausgeblendet). Modelle `parc:bumper`, `parc:chest`, `parc:hurdle`, leuchtend mit Glow `parc:comet`, `parc:spark`, `parc:beam`. `hurdleTilt`: 0,25 s umfallen, liegen, in den letzten 0,4 s aufrichten.
  - Minimap: Poller und Kometen (orange) auf dem Eis, gestrichelte goldene Suchkreise und Truhen im Lichtstrahl, rote Hürdenlinien im Rundlauf.
- Behoben: `server.py` liest `world-layout.json` mit `encoding='utf-8'`. Vorher hing es von der Systemkodierung ab, unter Windows wurden die Hinweise zu Mojibake.

**Quizshow & Schneeburg (rc.16, `public/arena.js`, Server-Abschnitt „rc.16 Quizshow & Schneeburg“ vor dem rc.13-Abschnitt, Zahlen in `world-layout` `quizshow` und `snowforts`, Schätzfragen in `ESTIMATES` in `server.py`):**
- Gespiegelte Helfer (gleiche Formeln in `server.py` und `arena.js`, Referenzwerte in `test_rc16.py` und `arena.test.js`): `speed_bonus`/`speedBonus` (Server in Mikrosekunden, Client in Sekunden), `on_line`/`onLine`, `estimate_value`/`estimateValue`, `estimate_x`/`estimateX`, `estimate_points`/`estimatePoints`, `block_height`/`blockHeight`, `fort_push`/`fortPush`, `german_number`/`germanNumber`.
- Quiz mit sechs Fächern (`QUIZ_SLOTS = 6`, `ESTIMATE_INDEX = 5`): `quiz_index = min(5, (inside − FREE) · 6 // (CONTEST_END − FREE))`, also je 41,67 s. Frage 5 endet bei 238,33 s, der Endspurt (ab 250 s) fällt in die Schätzfrage. Die alte Grenzprüfung in `test_clock.py` (30 + 50 · i s → Frage i) gilt weiter.
  - Tempo-Bonus: `quiz_age_us(t)` = Mikrosekunden seit Beginn der Frage, `None` ohne laufende Uhr (dann Bonus 0; Tests, die `quiz_index` von Hand setzen, bekommen weiter genau 20). `speed_bonus(age, window) = max(0, 10 − 10 · age // until)` mit `until = int(window · 0,8)`. Richtige Antwort: `gain(20 + Bonus)`, Zähler `quiz` und `speedy` (Bonuspunkte).
  - Schätzfrage: `ESTIMATES` = 23 Tupel `(Frage, Antwort, von, bis, Schritt, Einheit)`. Zwölf Antworten werden aus dem Code berechnet (`len(BELLS)`, `len(FORT_BLOCKS)`, Wichtel-Kombinationen usw.). `pick_quiz` wählt eine noch nicht gestellte (`estimate_seen`), erst danach wiederholt sich der Pool. Jede Antwort liegt auf dem Raster, `test_rc16.py` prüft das (die Outfit-Frage brauchte deshalb Schritt 8 statt 10).
  - E im Schätzfach: `lock_estimate` nur auf dem Strahl (`x0 − 0,5 ≤ x ≤ x1 + 0,5`, `|z − z0| ≤ Breite/2`). `p.answered = 5`, `p.answer = estimate_value(x)`, Sound `lockin`, ein Tipp je Runde. Die Antwortfelder tun in dieser Zeit nichts.
  - `resolve_estimate(t)`: einmalig (`estimate_done`). Für jeden Tipp `estimate_points` (bis 25, linear 0 ab einem Viertel der Skala, Volltreffer ≤ 2 % +10) über `gain(p, pts, double=True)`. `gain(…, double)` ersetzt den Endspurt, die Schätzfrage zählt also immer doppelt und nie vierfach. Zähler `bullseyes`, `estimate_result = {answer, best}` (drei nächste Tipps, nach Abstand und Name), Meldung 📏, Sound `bell` an der Lösung.
  - Aufgelöst wird immer **vor** `award()`: beim Wechsel in die Ergebnisse (nach `clear_chaos()`, das die Sounds leert, sonst wäre die Glocke weg), beim Rundenwechsel ohne Ergebnisphase und in `finish()`.
  - Snapshot: Die Multiple-Choice-Frage hat `age` und `window` in Sekunden. Die Schätzfrage kommt als `{'index': 5, 'text', 'answers': [], 'estimate': [von, bis, Schritt, Einheit]}`. `quizReveal` zeigt während der Schätzfrage noch die Lösung von Frage 5 und in den Ergebnissen `{'index': 5, 'estimate', 'answer', 'best'}`. `progress` bleibt `[Checkpoint, beantwortet, Antwort]`.
- Schneeburgen: `snowforts.blocks` = 20 × `[x, z, Ausrichtung, Burg]`, vier Burgen bei 45°, 135°, 225° und 315°, je fünf Blöcke auf einem Bogen, dessen Mauer zum Baum zeigt (`_forts()` in `make_world.py`). Höhe 1,05 m, Radius 0,55, 4 Treffer, Wiederaufbau 15 s, +3, Reichweite 1,8 m.
  - `room.fort_hp` (20 Werte) und `room.fort_down` (`{i: Einsturzzeit}`). `reset_forts()` beim Start jeder Schneeballschlacht, in den Ergebnissen, beim Rundenwechsel, in `finish()` und `reset()`.
  - Im Geschossloop vor Zielscheiben und Wichteln: `block_hit(s)` trifft bei `hp > 0`, Ballhöhe unter `block_height(hp)` und Abstand unter Radius + 0,1. `damage_block`: ein Treffer weniger, Sound `snowhit`; bei 0 `fort_down[i] = t` und Sound `crumble`. Keine Punkte.
  - Ein Schneeball startet auf 1,15 m und sinkt mit 0,5 m/s. Er erscheint 0,9 m vor dem Werfer, ein voller Block fängt deshalb Würfe aus mehr als etwa 5 m ab; wer direkt an der Mauer steht, wirft darüber.
  - `forts_tick`: bei `not t < Einsturz + rebuild` wieder voll, Sound `snowstack`. `resume()` verschiebt `fort_down` um die Pause.
  - `rebuild_block` (E in der Schneeballschlacht): nächster beschädigter Block in Reichweite mit freier Sicht. Eingestürzt: `gain(build)` und Zähler `forts`. Danach voll, Sound `snowstack`.
  - Kollision: `fort_collide(p)` nach jeder Bewegung im Wettbewerb. `fort_push` mit der Fußhöhe (über niedrigere Blöcke springt man hinweg). Steckt jemand in der Fuge zweier Blöcke, geht es entlang der Wandnormalen auf die eigene Seite hinaus; ein einfacher Schub weg vom nächsten Block hätte ihn in den Nachbarblock und zurück geschoben. Übernommen wird der Punkt nur, wenn er nicht `blocked()` ist. Die Client-Vorhersage benutzt dasselbe `fortPush`.
  - `new_target` hält Radius + 1,2 Abstand zu jedem Block.
  - Snapshot `forts`: `[[i, Treffer übrig, Sekunden seit Einsturz oder −1]]` für beschädigte Blöcke, nur im Schneeball-Wettbewerb.
- Client:
  - `quizPanel` (Frage n/6, Tempo-Bonus, Schätzfrage mit Skala), `estimateHint` („[ E ]“ nur mit 0,05 Abstand zum Rand des Strahls), `estimateReveal` als Einblendung mit eigenen Punkten, `lineTicks` für fünf Beschriftungen, Schild „Lösung“. Die Schilder A, B und C sind während der Schätzfrage aus.
  - `fortLine` unter der Schneeball-Tafel, `fortHint` hat Vorrang vor dem Wurf-Hinweis („[ E ]“ bei Reichweite − 0,05). `fortsNow` lässt eingestürzte Blöcke zwischen Snapshots altern. Minimap mit Strahl und Blöcken.
  - Renderer: `arenaParts(view, t, add)` für Babylon und den Software-Pfad (`fallbackArena`, ab 60 m ausgeblendet). Modelle `arena:block:1` bis `arena:block:4` (Höhe = Kollisionshöhe), `arena:heap`, `arena:line`, `arena:pole`, `arena:flag`, leuchtend `arena:star`. In der Leuchtliste steht `arena:star` vor `parc:beam`; `parcours.test.js` prüft das Listenende.

**Rodelhang & Fachwerkdorf (rc.17, `public/rodel.js`, `public/village.js`, Server-Abschnitt „rc.17 Rodelhang“ hinter `on_path`, Zahlen in `world-layout` `sledding`):**
- Hang: `hill_height(x, z)`/`hillHeight` mit Plateau (`top` ist sein Westrand, 3 m), Kosinus-Abfahrt `length` = 16 m nach −x, steiler Rücken `back` = 2,4 m, volle Breite 9 m und weiche Flanken `side` = 2,2 m; Höhe 3,6 m. `hill_slope`/`hillSlope` mit zentralen Differenzen (±0,05). Der ganze Fußabdruck (x 24 bis 45,4, z 78,8 bis 92,2) liegt im Innenfeld: mindestens 0,3 m innerhalb der Randpfosten der Bahn (Mittellinie ± 6,85 m) und östlich vom Ende des Wurffelds (x 23). `test_rc17.py` und `rodel.test.js` prüfen das.
- Positionen bleiben bodenbezogen: Server-Logik mit `p.y < .15`, Sprünge, Treffer, Bänke und Hindernisse sehen den Hang nicht. Die Höhe kommt nur in der Darstellung (`p.ground` in `game.js`, Renderer, Labels, Atemwolken, Geschosse und Geschenke), in der Kamera (Augenhöhe über dem Hang) und im Hangzug der Schlitten dazu.
- Schlitten: `p.sled` (Player), Ständer `SLED_RACKS` (oben auf dem Plateau, unten neben dem Hang, Nordende der Dorfstraße, Dorfplatz), Reichweite 2,2 m mit freier Sicht. `toggle_sled` läuft bei E außerhalb von Wettbewerben vor allem anderen (vor Geschenken, Kiste, Weihnachtsmann, Glöckchen und Ständen): auf dem Schlitten immer absteigen, sonst nur am Ständer, nicht sitzend, nicht in der Luft, nicht bei der Arbeit. Nur bei `chaos_allowed()` (Lobby/Vorbereitung ohne Pause).
- `sled_velocity(p, dt, scale)`/`sledVelocity`: Ziel = Eingabe × (7,5 bzw. 9,5 mit Shift) × Turbo/Kakao × 0,6 auf geräumten Wegen − Gefälle × `pull` (30); die Geschwindigkeit folgt mit `grip` 1,6. Am steilsten Stück ist der Zug (10,6 m/s) stärker als der Sprint, bergauf geht es nur zu Fuß. Kollision wie beim Laufen (`move_axis`), Anstoßen setzt die Achse auf 0. Rekord `sledspeed` in km/h.
- Ende der Fahrt im Tick: Phase nicht mehr Lobby/Vorbereitung, Umboxen (`knock_until`) oder Sitzen; `clear_chaos()` setzt `p.sled` zurück, `sit()` geht auf dem Schlitten nicht.
- Snapshot `sleds`: IDs der verbundenen Wichtel auf einem Schlitten, nur in Lobby/Vorbereitung, sonst `[]`. `Player.data()` unverändert.
- Client: `p.sledding` aus `sleds`; Vorhersage mit `predict(…, {free: true})` → `sledVelocity`. Verfolgerkamera und geglättete Fahrtrichtung wie im Rennen. `sledHint`: am Ständer „[ E ] Schlitten nehmen“ (oben mit „· ab den Rodelhang hinunter!“, nur bei Reichweite − 0,05), auf dem Schlitten km/h oder „⛰️ Bergauf geht es zu Fuß“. Er ist die letzte Überschreibung des Hinweises.
- Renderer: `sledParts` (Schatten, Schlitten mit `sledPitch` nach dem Gefälle, Wichtel in Sitzpose `seat: 'sled'` mit `SLED_SEAT` −0,40 und Neigung `tilt`), Pulverschnee ab 4 m/s. Modelle `rodel:sled`, `rodel:shadow`; im Software-Renderer `fallbackSled`. Hang, Ständer, Stangen, Laternen (Glow `#f9d381`), Startbogen und Schild sind statische Weltgeometrie (`rodelWorld`).
- Dorf (`village.js`): `house(m, x, z, w, d, h, c, roofc, key)` mit Steinsockel, Putz `mix(c, '#f6ecdc', .55)`, Fachwerk (`timber`) auf allen vier Seiten mit Aussparungen für Fenster und Tür, Fenster mit Läden und Blumenkästen, Plankentür, Kranz, Girlande, Giebel mit rundem Dachfenster, `shingleRoof` (Schindelreihen nur unterhalb der Schneegrenze, wellige Schneedecke, Firstwehen, Ortgangbretter, Eiszapfen), Schornstein, Traufenlichter und `hangingSign` mit `icon` je Haus (`SIGNS`). `openRoof`/`openFacade` für Backstube und Fabrik.
  - Leuchtende Scheiben behalten `#f9d783`, Lämpchen `#fce096`/`#e76c58`/`#80d7bd` (Glow-Liste `GLOW_COLORS`). Andere Teile dürfen diese Farben nicht benutzen.
  - Unter 2,6 m Höhe ragt nichts mehr als 0,45 m aus dem Mauerumriss (Kollisionsabstand der Wichtel), `village.test.js` prüft das.
  - Budget: `world().a.length / 9 < 350000` bleibt (jetzt rund 331.000). Dafür hat `Mesh.cyl` einen Parameter `caps` (Bit 1 oben, Bit 2 unten), verdeckte Deckel von Stämmen, Tannenstufen, Bahnpfosten und Bändern fallen weg, Glühbirnen sind gröber.
- Wichtel (`avatar.js`):
  - Gesicht als eigenes Teil `elf:face:<Ausdruck>` (10 `FACES`, 63 geteilte Meshes statt 53), platziert wie der Kopf. `expression(p, t)` wählt nach Zustand: benommen beim Umfallen, Emote-Gesichter, fröhlich/überrascht nach Schlitten-/Rennschlitten-Tempo, fröhlich für 1,8 s nach Punkten (`joyUntil` in `game.js`), überrascht im hohen Sprung, konzentriert beim Boxen und Sprinten, frierend/gähnend in den passenden Leerlaufaktionen, sonst neutral mit Blinzeln je Wichtel (`seedOf`).
  - `advanceAnimation` zählt `idle` (Sekunden Stillstand). Ruhepose mit Atmen, Gewichtsverlagerung und Umsehen. `idleAction(p, idle)`: ab 3 s je 7-s-Fenster eine Aktion für 2,6 s (`look`, `stretch`, `rub`, `tap`, `scratch`, `yawn`), deterministisch je Wichtel, mit Gegenstand in der Hand nur `look`.
  - `knockPose(p)`: Kippen (30 % der Zeit, höchstens 0,3 s) mit rudernden Armen, Liegen mit Nachfedern (beginnt flach bei −1,5 rad, ohne Sprung), Aufstehen über ein Knie (45 %, höchstens 0,55 s). Die Gesamtdauer kommt aus `knockTotal` (erste gesehene Restzeit in `game.js`), ohne sie 1,05 s.

**Skalierung (rc.9):** Sterne in Eis-Arena `clamp(online//2, 24, 48)` und Schatzsuche `clamp(online*2//3, 32, 64)`.

| Spiel-ID | Disziplin | Derzeitiger Mechanismus |
|---|---|---|
| `tree` | Baum schmücken | 40–120 zufällig verteilte Kugeln, eine gleichzeitig tragen, an den Baum bringen; rot 10, blau 20, gold 35 Punkte; eingesammelte Kugeln erscheinen an anderer Stelle, Baum zeigt tatsächliche Farben. Seit rc.14: Blau ab 25 m, Gold ab 40 m; drei gemeinsame Lichterstufen (+15 je Helfer), danach Spitzenstern holen und aufsetzen (+50) |
| `cookies` | Plätzchen backen | Seit rc.13: Teig (Butter/Lebkuchen), ausstechen (Stern/Herz/Tanne), Blech in einen von drei Öfen (backt allein; hell/goldbraun/verbrannt nach 4/6,5/11 s, höchstens zwei je Bäcker), verzieren (Zuckerguss/Streusel), abgeben; 15/8/3 Punkte, verziert +5, Bestellung +20/+10; 3–8 offene Bestellungen |
| `gifts` | Geschenkefabrik | Seit rc.13: vier Spielzeugarten auf zwei serverseitigen Fließbändern, 15 % kaputt (erst Werkbank, +5), drei Packtische bestimmen die Papierfarbe, Lieferung in die Zone der Papierfarbe; 25 Punkte, Wunsch +15; vier NPC-Wichtel legen auf und fangen ab (Dekoration) |
| `snowballs` | Schneeballschlacht | 10 Punkte je Treffer; Spielzeugwaffen zugelassen. Seit rc.14: Holzwichtel-Zielscheiben (+5, golden +15, 4–16 Stück, 9 s Standzeit), Schneeballkönig ab 30 Punkten (Treffer auf ihn +15 extra). Seit rc.16: vier Schneeburgen aus je fünf Blöcken (Deckung bis 1,05 m, vier Treffer bis zum Einsturz, Wiederaufbau mit E +3 oder nach 15 s). Seit rc.18: Power-ups (Riesenschneeball, Dreifachwurf, Schutzmütze; bis zu drei, alle 6 s), König der Burg mit Teams (+3 pro Sekunde), höchstens die Hälfte der Zielscheiben gleichzeitig weg |
| `snowman` | Schneemann bauen | Seit rc.12: Kugel im Tiefschnee rollen (wächst mit der Strecke), Fuß ab Ø 1,40 m abstellen, zwei kleinere Kugeln aufsetzen; Punkte erst für den fertigen Schneemann (40·r³ je eigener Kugel + 15, Riese + 10), Deko bei Herrn Frost 5 je Teil |
| `ice` | Eis-Arena | Goldene Sterne sammeln, 5 Punkte; seit rc.6 Trägheit auf dem Eis. Seit rc.15: fünf Schneepoller zum Abprallen, 1–4 Kometen (+20), Sternenkette binnen 4 s (+2 je Glied, bis +8) |
| `race` | Nordpol-Rundlauf | Acht Checkpoints in Reihenfolge, seit rc.6 automatisch registriert (E auch möglich); 5 je Checkpoint, 20 Zusatz pro Runde. Seit rc.15: acht Hürden (sauber +3, zu tief 0,6 s stolpern), Rundenzeiten ab der ersten vollen Runde, Bestzeit und Raumrekord |
| `hunt` | Sternenschatzsuche | Im Dorf verteilte Sterne finden und einsammeln, 10 Punkte. Seit rc.15: 1–5 Schatztruhen an 15 Orten mit Hinweis, Suchkreis 16 → 6 m in 45 s, dann Lichtstrahl; +40 |
| `sleigh` | Rentierschlitten-Rennen | 8 Runden auf der Nordwiese aus der Startaufstellung, Tore in Reihenfolge, Tiefschnee bremst, Turbo-Felder; 5 je Tor, +20 je Runde, Zielbonus 60–20 bzw. 15 (rc.11) |
| `treetoss` | Tannenbaum-Weitwurf | Tanne holen, Kraft per Halten/Loslassen, Weite ab der Linie in Metern, jede gültige Weite zählt (rc.11) |
| `quiz` | Weihnachtsquiz | Fünf Fragen mit Feld A/B/C und E; einmal antworten, 20 Punkte für richtige Antwort. Seit rc.7: 113 Fragen, keine Wiederholung je Partie (`quiz_seen`), gemischte Antworten (`quiz_perm`), Lösung der Vorfrage im Snapshot (`quizReveal`). Seit rc.16: Tempo-Bonus bis +10, sechste Frage als Schätzfrage auf dem Zahlenstrahl (bis 25, Volltreffer +10, doppelt), 23 Schätzfragen ohne Wiederholung je Partie |

Keine separaten Instanzen; Teams seit rc.9 nur als gemeinsame Wertung, nicht als getrennte Spielfelder. Seit rc.11 ein Schlittenrennen mit einfacher Schwung-/Haftungsphysik (keine Kollision zwischen Schlitten); seit rc.13 Rezeptkette in der Bäckerei, Fehlerfall und Wünsche in der Fabrik und arbeitende (dekorative) NPC-Wichtel; seit rc.15 Abprallen an Pollern auf dem Eis und Hürden im Rundlauf (keine Kollision zwischen Wichteln); seit rc.16 Schneeburgen als Hindernis und Deckung in der Schneeballschlacht. Gegen Engpässe hat die Bäckerei 12 statt 3 Stationen und die Fabrik 5 statt 2 Arbeitsplätze; ein Lasttest mit 100 Bots in der Bäckerei ist grün, ob sich 100 Menschen dort wohlfühlen, ist nicht geprüft.

### Social & Chaos

- **4.608 kombinatorische Skins** (16 Mantelfarben × 8 Kopfbedeckungen × 6 Hauttöne × 6 Outfits), keine 4.608 eigenständigen Modelle. Zufällig serverseitig vergeben, innerhalb eines Raums eindeutig, bei Reconnect erhalten. Keine Charakterauswahl wieder einführen. Mützen u. a. Wichtel, Santa, Rentier, Schneemann, Krone, Lebkuchen, Pinguin und Baum; Outfits u. a. klassisch, Schal, Bäckerschürze, Rentier, Schneemann, königlich.
- **12 Emotes:** Winken, Tanzen, Jubeln, Verbeugen, Klatschen, Lachen, Dab, Muskeln zeigen, Frieren, Facepalm, Herz, Pirouette.
- **20 Sitzplätze** (10 Bänke à 2: sechs draußen, seit rc.18 zwei im Café und zwei mit Blick zum Kamin der Wichtelstube, `benchSouth`), serverseitig reserviert; Bewegung/Sprung steht auf; sitzende Wichtel vor Boxen geschützt.
- **Globaler Raumchat:** begrenzter Verlauf, Rate-Limit, Reconnect. Spieler-Liste, Voice-Status, Mute einzeln/alle.
- **Drei Spielzeuge** mit zufälligen Pickups: Schneeball-Minigun (48 Schuss, etwa 7–8/s), Geschenkewerfer (6 Geschenke, Konfetti), Dreifach-Blaster (18 Salven). Munition, Treffer, Cooldowns und Phasenbeschränkung serverseitig. Lobby/Vorbereitung und Schneeballschlacht; nicht in anderen Wettbewerben.
- **Boxen:** Q, Schlag, kurzer Rückstoß, Umfallen ca. 1 s, Sterne, Wiederaufstehen, Schutz vor Dauerschlägen. Sichtlinie und Reichweite beachten. Seit rc.8 mit Laufzeitausgleich: Eine 0,45-s-Positionsspur je Spieler (`trail`) lässt Treffer auch dort zählen, wo das Ziel vor 0,1–0,2 s stand. Dazu Reichweite 2,6 m, Kegel 0,45, Drehung zum Getroffenen und sofortige eigene Schlaganimation. Weiterhin nur in Lobby/Vorbereitung; ein Hinweis erklärt das während Disziplinen. Rechtsklick bleibt Schubsen. Cartoon-Sturzpose, keine echte Ragdoll; seit rc.17 in drei Phasen (hinfallen mit rudernden Armen, liegen, über ein Knie aufstehen). Chaosaktionen in dafür vorgesehenen freien Phasen, keine unfaire Störung von Aufgaben.
- **Party-Gaudi (rc.18, Lobby und Vorbereitung):**
  - Gruppentanz: dasselbe Emote in der Nähe, ab drei Wichteln Konfetti.
  - Doppelsitzer: E neben einem rodelnden Wichtel.
  - Glatteis: fünf Flächen auf den Wegen, Ausrutschen beim Rennen.
  - Schneeballkanone auf dem Dorfplatz: sieben Bälle als Fächer, 6 s Nachladen, Snapshot-Feld `cannon`.
- **Geschenke:** frei liegende gemeinsam nutzbare Gegenstände. Aufheben/ablegen/werfen. Öffnen mit H: Konfetti, Sprungfeder oder Spielzeugbonus. Vier Sprungbretter, Partyhupe (3 s Cooldown).
- **Krampus:** privates Ereignis an eine zufällige Person, ungefähr alle 50–110 s je Raum nach Anfangswarten, mindestens 4 min je Spieler. Kein Punkt-/Steuerungsverlust, abschaltbar. rc.6 ergänzt tieferes Knurren/Rasseln, animierte Annäherung; kein Sound bei ausgeblendetem Tab. Seit rc.7 im Babylon-Renderer ein prozeduraler 3D-Krampus nur beim betroffenen Client (steigt vor der Kamera aus dem Schnee, brüllt, läuft weg, 2,7 s), aufgenommenes Gebrüll mit Synth-Fallback, Musik-Ducking. Seit rc.9 zusätzlich ein streunender Krampus für alle (siehe oben); die private Überraschung läuft unverändert weiter. Der Nutzer hatte zuvor ausdrücklich fehlenden Sound bemängelt; tatsächlichen Hörtest auf Zielbrowser nach Update noch durchführen.

### Steuerung (letzter implementierter Stand)

| Eingabe | Aktion |
|---|---|
| WASD / Pfeile | Bewegung relativ zur Blickrichtung; im Schlittenrennen relativ zur Verfolgerkamera, also W = Gas, A/D = lenken (rc.11) |
| Maus | Kamera direkt, wenn Mausfang aktiv |
| Klick ins Bild oder V | Mausfang (der Klick schießt nicht). Lehnt der Browser ab, zuerst ohne rohe Mausbewegung erneut versuchen, dann Hinweis |
| Weitere Linksklicks / F | Werfen / schießen, bei Spielzeug halten möglich; beim Tannenbaum-Weitwurf halten zum Aufladen, loslassen zum Werfen (rc.11) |
| Rechtsklick | Schubsen |
| Esc / V | Maus freigeben, Menüs schließen entsprechend Kontext |
| Ziehen mit linker oder mittlerer Taste | Kamera drehen ohne Mausfang (ab 5 px Weg ist es kein Klick mehr) |
| Mausrad | Kamera zoomen |
| Shift / Leertaste | Sprinten / springen (auf und über Bänke, mit Lebkuchen über Zäune) |
| E / R | Interagieren (auch Marktstände, Glöckchen, seit rc.17 Schlittenständer: nehmen und zurückstellen) bzw. Gegenstand ablegen |
| Q | Boxen |
| G / X | Spielzeug aufnehmen / verwerfen |
| H / J | Überraschungsgeschenk öffnen / Partyhupe |
| C | Hinsetzen / aufstehen |
| B / 1–9 | Emote-Menü / Schnellwahl |
| P | Spieler-Liste |
| T halten | Push-to-talk nach Mikrofonfreigabe |
| Enter | Raumchat |

Mausempfindlichkeit, Y-Invertierung, FPS/Ping/Renderer-Diagnose, Grafikqualität Niedrig/Mittel/Hoch, Spielsound-Einstellung vorhanden. Kamera zieht sich vor Hindernissen heran und kehrt sanft zurück. Fokusverlust/Menüs müssen Eingaben zuverlässig zurücksetzen; Maus-/Chat-/Voice-Tasten dürfen nicht unbeabsichtigt Aktionen auslösen. Seit rc.8 (`input.js`): Sofort-Tipps aus Fernwartungsprogrammen gelten bei Bewegungstasten als gehalten (`HeldKeys`, 620 ms nach dem ersten, 140 ms nach weiteren Tipps). Einzelne `movementX/Y`-Ausreißer über 160 px nach ruhiger Bewegung werden verworfen (`filterMouse`). Wichtig: Babylons Szene-Eingabe muss abgekoppelt bleiben (`detachControl`), sonst gehen die Mausereignisse wieder verloren.

### Grafik und Ton

Prozedurale Low-Poly-Geometrie, Babylon GPU-Batching/Thin Instances, vereinfachte entfernte Wichtel, laufende Gelenk-/Posenanimationen. Seit rc.7: Himmelskuppel mit Farbverlauf, Licht-Paletten je Tageszeit, PCF-Echtzeitschatten (Mittel 1024, Hoch 2048, kamerafolgend), Leucht-Mesh für Fenster/Lichter mit Lichthöfen, schattierte Schneedecke, Schneefall in Schichten, Fußspuren. Wichtig für Änderungen: Materialien mit `disableLighting` zeigen nur `emissiveColor × Vertexfarbe`; Licht-Budget `hemi + sunPower·cos` unter ca. 1,0 halten, sonst verschwinden Schatten auf hellem Schnee (Test in `winter.test.js`). Winterdetails, Nordlichter, Tag/Nacht, Mond/Sterne, Schneekanten, Fensterläden, Lichterketten, Holzböden und Werkstatt, Kontaktschatten, optional Glow, Schneestaub und Treffer-/Konfettipartikel. rc.6 hat Lauf-/Sprint-, Schlag- und Rückstoßpose verbessert. Noch weit entfernt von Studio-Assets oder dem Konzeptbild. Software-Kompatibilitätsrenderer ist funktional, aber visuell reduziert und langsam (isoliert ca. 9 FPS). Nicht als Zielrenderer optimieren, ohne Babylon zu prüfen.

Seit rc.10 („Look & Feel“):
- Bild: Tone-Mapping Khronos PBR Neutral, Kontrast 1,2, Sättigung +22, Dämmerung als „blaue Stunde“ (`SKY` in `atmosphere.js`).
- Glow: Kernel 16; Lichterketten und Fenster werden mit ihrem eigenen Material in die Glow-Ebene gezeichnet (`referenceMeshToUseItsOwnMaterial`), sonst glüht alles weiß. `vivid()` sättigt kräftige Lampenfarben.
- Lichthöfe und neue Lichtkegel am Boden sind Quads mit Texturkoordinaten (`planarUV`); Nordlicht mit Vertex-Alpha.
- Welt: Kopfsteinpflaster (`plaza()` in `engine.js`, höchstens 6,6 cm hoch), Baum aus `christmasTree()`/`treeStar()` mit gleicher Hülle wie vorher (`treeRadius()` setzt die gesammelten Kugeln), Lampen an `treeTips()`.
- Wichtel: runde Teile, Haare, Augenbrauen; 53 geteilte Meshes (seit rc.17 63 mit zehn Gesichtern).
- Oberfläche: Fredoka/Nunito (OFL, lokal), Glas-Panels (Unschärfe nur auf „Hoch“), Medaillen, einklappbare Steuerungshilfe (`chaosControls` in `localStorage`, automatisches Einklappen nach 75 s).

Synthetische Soundeffekte (seit rc.11: 24 im Browser-Test, darunter Schlittenglocken, Turbo, Wurf, Aufprall und Zielfanfare), einschließlich eigener Waffen-, Treffer-, Box-, Umfall-, Konfetti-, Sprung- und Krampus-Effekte; Distanzabschwächung und Stereo-Panning; separate Spielsound- und Voice-Einstellungen. Seit rc.7 zwei Wettkampf-Musikstücke und ein Krampus-Gebrüll, erzeugt mit dem PixelLab-Konto des Nutzers (Herkunft in `public/audio/README.md`), eigener Musikregler. Seit rc.8 zwei ruhige Dorfstücke (`village-1/2.mp3`, ca. −18,5 LUFS, leiser als die Wettkampfmusik) in Lobby und Vorbereitung, Atemwölkchen (Mittel/Hoch) und eigene Töne für Leckereien (`treat`) und Glöckchen (`bell`). Seit rc.13 30 Effekte im Browser-Test (neu: Blech `clank`, Bestellglocke `order`, Reparatur `repair`). Seit rc.16 40 Effekte (einstürzender Schneeblock `crumble`, eingerasteter Tipp `lockin`), seit rc.17 41 (Schlitten nehmen und zurückstellen `sled`), seit rc.18 51 (u. a. Kanone, Power-ups, Burg, Goldene Minute, Sturm und Geschenk `present`). Tatsächlicher subjektiver Hörtest und Mischqualität noch offen.

## 6. Voice-Betrieb und Netzwerkbudget

Der aktuelle selbst gehostete Audio-Relay über `/voice` authentifiziert sich mit dem vorhandenen Spielraum/Sitzungstoken. Alle 100 können beitreten und zuhören; standardmäßig dürfen 8 gleichzeitig senden, konfigurierbar über `VOICE_MAX_TALKERS` (1–16). Push-to-talk, Stummschalten einzelner Teilnehmer bzw. aller, Sprechindikator und begrenzte Pakete/Warteschlangen. Kein Audioarchiv, kein externer Dienst; keine Ende-zu-Ende-Verschlüsselung (Server verarbeitet Audio).

Format: 16 kHz, Mono, logarithmisch komprimiert auf 8 Bit (mu-law-artig), 40 ms/640 Byte pro Frame. Ein aktiver Sender benötigt ca. 128 kbit/s Nutzdaten; Relay sendet an alle nicht stummgeschalteten anderen Zuhörer. Bei 100 Teilnehmern und acht gleichzeitigen Sprechern ca. **101,4 Mbit/s Server-Upload** nur für Voice; bei zwei ca. 25,3 Mbit/s (ohne Header/TLS). Spielverkehr kommt dazu. Das ist für einen typischen kleinen Heimserver potenziell der Flaschenhals, nicht nur CPU/RAM. Für den ersten Test 2–4 Sprecher erwägen. Professionellere Opus-Kompression, serverseitiges Mixing oder WebRTC-SFU/Proximity-Voice sind Optionen für später, aber nicht ohne Prüfung der Hosting-Komplexität oder ohne Erhalt der Mute-Funktionen einführen.

**HTTPS ist für Mikrofone verpflichtend:** normaler Browserzugriff auf `http://192.168.x.x:8080` erlaubt kein Mikrofon. Vertrauenswürdige HTTPS-Domain über vorhandenen Reverse Proxy oder localhost am selben Rechner verwenden. Bei eigener CA muss diese auf Endgeräten vertrauenswürdig sein. Keine Browser-Sicherheit deaktivieren. Proxy muss WebSocket-Upgrades für `/ws` und `/voice` sowie den öffentlichen Host-Header erhalten (Origin-Prüfung). Keine zusätzlichen Ports für den jetzigen Voice-Relay erforderlich.

## 7. Deployment, GitHub und Unraid

### Feste Infrastruktur

- Repository: `McHusky/nordpol-chaos`, Branch `main`.
- Image: `ghcr.io/mchusky/nordpol-chaos:latest`, Linux/amd64. GHCR-Paket muss für anonymes Pull öffentlich zugänglich sein.
- Unraid XML: `unraid-templates/nordpol-chaos.xml`, Bridge-Netz, nicht privilegiert, Container-Port `8080/tcp`, Host-Port frei wählbar (8080 standardmäßig, z. B. 8095 bei Konflikt).
- Unraid `MAX_ROOMS=1` standardmäßig, `VOICE_MAX_TALKERS=8` optional. Der nackte Server/Source-Compose hat teilweise Standardwert 8 Räume; für ersten Test einen Raum setzen. `PORT=8080`, optional `BIND_ADDRESS`, `GAME_DOMAIN` in Compose. `ROUND_SECONDS` ist serverseitiger Testparameter, im normalen Betrieb 300 belassen.
- Kein Appdata-Mount erforderlich, da keine Persistenz. **Updates/Neustarts beenden laufende Partien.** Automatische Container-Updates während der Feier ausschalten. Rollback mit vorherigem SHA- oder passendem Versionstag.

### Normaler Update-Ablauf

1. Delta für genau den installierten Vorgängerstand entpacken (sonst vollständiges Paket verwenden). Dateien ins vorhandene Repository übernehmen, versteckte Workflow-Dateien nicht vergessen und Nutzeränderungen per Diff prüfen.
2. Auf `main` committen und pushen. [GitHub Actions](https://github.com/McHusky/nordpol-chaos/actions) muss erfolgreich sein, bevor das getestete Image publiziert wird.
3. Unraid: Docker → Check for Updates → Container aktualisieren. Kein neuer Container und für rc.6 kein neues Template notwendig. Browser vollständig neu laden; Versionsanzeige im Menü kontrollieren.
4. Funktionstest mit mindestens zwei echten Browsern durchführen. Bei Fehler nicht sofort weitere Features stapeln: Fehlerlog, Renderer/FPS, Ping, Browserkonsole und konkrete Reproduktionsschritte sichern. Bei Bedarf vorheriges Image zurückrollen.

Letzte Commit-Message für rc.6: `feat: polish camera, visuals, audio and network performance`.

Template-Erstimport (nur falls benötigt):

```sh
mkdir -p /boot/config/plugins/dockerMan/templates-user
wget -O /boot/config/plugins/dockerMan/templates-user/nordpol-chaos-template.xml \
  https://raw.githubusercontent.com/McHusky/nordpol-chaos/main/unraid-templates/nordpol-chaos.xml
```

In Unraid Docker → Add Container → Template `nordpol-chaos` auswählen. Lokal über `http://SERVER-IP:8080`, für Voice über HTTPS. Weitere Informationen im vorhandenen `UNRAID_SETUP_DE.md`.

Alternativ eigener Docker-Build bzw. vorgebautes Image:

```sh
docker compose up -d --build
# oder
docker compose -f compose.ghcr.yaml up -d
curl http://127.0.0.1:8080/health
```

`compose.yaml` enthält optional das Profil `https` mit Caddy. Für öffentlichen VPS-Betrieb DNS, vertrauenswürdiges Zertifikat, Proxy und Firewall korrekt einrichten; privaten Spiel-Port möglichst nicht direkt ins Internet veröffentlichen. Keine vollständige Sicherheitsprüfung/DDoS-Abwehr vorhanden; vorerst geschützte Testgruppe/LAN/VPN bevorzugen. Kein bestimmter Hardwarebedarf für 100 echte Teilnehmer belegt.

### GitHub-Actions-Pipeline — unbedingt erhalten

Datei `.github/workflows/docker.yml`:

- Trigger: PR auf main, Push auf main, Tags `v*`, manuell `workflow_dispatch`.
- **Beide Jobs fest auf `ubuntu-24.04`**, nicht `ubuntu-latest`. Vorheriger CI-Fehler: `Playwright does not support chromium on ubuntu26.04-x64`, obwohl Playwright installiert wurde. Dieser Fehler war Runner-Inkompatibilität, kein Spielfehler.
- Action-Versionen im rc.6-Paket: `actions/checkout@v7`, `actions/setup-python@v7`, `actions/setup-node@v7`; Python 3.13, Node 24, `package-manager-cache: false`. Ältere Node-20-Actions hatten Deprecation-Warnungen. Die Versionen bei Änderungen anhand tatsächlicher Upstream-Releases prüfen, nicht raten.
- Job `test`: Python-Unittests, Node-Tests, echte lokale Netzwerk-/Lasttests, Syntaxprüfung und Templatevalidierung. Job `publish` hängt davon ab, baut exaktes amd64-Docker-Image, installiert `playwright==1.57.0` und Chromium auf Ubuntu 24.04, prüft Web-Audio, Healthcheck, lokal ausgelieferte Babylon-Bibliothek, 100 WebSocket-Clients für 30 s, echten Babylon-Browsertest und separaten Zwei-Browser-Mikrofon-/Mute-Test mit synthetischem Audio. Server zwischen Last- und Browsertests neu starten, weil `MAX_ROOMS=1`.
- Erst nach allen Pflichtprüfungen Image pushen. `sha-<commit>` immer für Publish, `latest` nur für aktuellen main-HEAD (Schutz vor älteren Builds); passende Git-Tags `v<VERSION>` ergeben Versionstags. PRs veröffentlichen keine Images. `VERSION` und Release-Tag müssen übereinstimmen.
- Bei Browserfehlern Logs und `browser-smoke`-Artefakte prüfen; nicht still auf Software-Rendering ausweichen und dann einen Babylon-Test als bestanden melden.
- Erstes Workflow-Event des initialen Repositories musste einmal manuell ausgelöst werden. Ursache nicht sicher festgestellt. Spätere Änderungen per normalem Push sollen Actions automatisch triggern.

## 8. Teststatus und reproduzierbare Checks

### Aktuell nachgewiesen

**rc.18, 05.12.2026, lokal unter Windows 11 (Details in `TEST_RESULTS.md`):**
- **Unit-Tests:**
  - Python **383/383** (27 neue in `test_rc18.py`).
  - `clock_boundaries.py`: 383 Tests bei 64 Uhrwerten.
  - `npm test` **179/179** (33 neue in `rc18.test.js`, `gaudi.test.js`, `snowfight.test.js` und `bonus.test.js`).
- **Angepasste Alttests:** Neue Referenzwerte für die neue Welt, ohne Lockerung:
  - `festive.test.js` und `test_rc12.py`: 1997 statt 2015 Schneepunkte, weil die Räume jetzt innen sind.
  - `test_rc8.py` und `world.test.js`: mehr Bänke, `benchSouth`, die Räume sind innen.
  - `village.test.js`: vier statt zwei Dächer.
- **Netzwerk und Last:** Alle `*_network.py` und alle Lasttests bestanden.
  - Neu `party_load.py`: 100 Clients, zwölf Runden durch alle elf Disziplinen, längste Lücke 164 ms.
  - `load_test.py`: 14,4 statt 18,1 kB pro Snapshot.
- **Browser:** `sfx_browser.py` (51), `browser_smoke.py` (Gast lokal 3,5 s) und `voice_browser.py` bestanden.
- **Statische Welt:** 346.689 Ecken (Budget 350.000).
- **Gefunden:** `clock_boundaries.py` fand, dass die versetzten Zielscheiben bei ruckelnden Ticks wieder zusammenlaufen. Behoben: Höchstens die Hälfte ist gleichzeitig weg.
- **GitHub Actions:** Ergebnis im Pull Request. Gemergt wird nur bei Grün.

**rc.17, 04.12.2026, lokal unter Windows 11:**
- Python **352/352** (25 neue in `test_rc17.py`, `test_rc14.py`/`test_rc16.py` erwarten 31 Ehrungen), `clock_boundaries.py` (352 Tests bei 64 Uhrwerten), `npm test` **146/146** (8 neue in `rodel.test.js`, 7 in `village.test.js`, 5 in `avatar.test.js`; 63 statt 53 geteilte Wichtel-Meshes).
- Neuer `rodel_network.py` (fünfmal hintereinander bestanden), alle bisherigen `*_network.py` und alle Lasttests bestanden. `world_load.py` jetzt mit 100 Bots auf Schlitten am Hang (Median 109 ms). `load_test.py` 30 s: Median 136 ms. `chaos_load`/`compression_load` lagen zuerst höher als in rc.16; ein direkter Vergleich rc.16 gegen rc.17 (je zweimal hintereinander) zeigte nur Rauschen.
- `sfx_browser.py` (41 Effekte), `browser_smoke.py` (1 von 1), `voice_browser.py`, Syntax-/Template-Prüfungen bestanden. Statische Welt 331.053 Ecken (Budget 350.000).
- Sichtprüfung mit Grafikkarte: Fachwerkhäuser mit Schindeldächern, Eiszapfen und Schildern, Rodelhang mit Fahrern, Gesichter, liegender Wichtel. Software-Renderer mit Schlittenfahrt, Hinweisen und Fachwerk ohne Konsolenfehler.
- Durch die neuen Tests gefunden: Der erste Hang lag mit Rücken und Ecken auf der Bahn und reichte bis ans Wurffeld (Bahnbreite falsch angenommen). Der Sturz sprang beim Aufschlag zurück. Beides behoben, siehe `TEST_RESULTS.md`.
- GitHub Actions: Pull Request #13 grün, Lauf 47444105131 auf `main` im Browser-Test rot (Renderer nach 30 s nicht gesehen). Das Image wurde nicht veröffentlicht, `latest` = rc.16.
- **Korrektur 05.12.2026** (Zweig `rc17-fix-startup`): Python **356/356** (4 neue in `test_ci.py`, Gegenversuch mit vier Rückschritten schlägt jeweils fehl), `npm test` **146/146**, `browser_smoke.py` lokal bestanden (Gastgeber 0,4 s, Gast 5,7 s in der Seite, Grenze 30 s). **Image-Test auf Linux und Unraid: offen**, siehe Pull Request.

**rc.16, 04.12.2026, lokal unter Windows 11:**
- Python **327/327** (42 neue in `test_rc16.py`, `test_rc14.py` erwartet 30 statt 27 Ehrungen), `clock_boundaries.py` (327 Tests bei 64 Uhrwerten), `npm test` **126/126** (9 neue in `arena.test.js`). Die Python-Suite läuft jetzt auch ohne UTF-8-Modus unter Windows durch.
- Neuer `arena_network.py` (fünfmal hintereinander bestanden), alle bisherigen `*_network.py` und alle Lasttests bestanden. `world_load.py` jetzt mit halb zerstörten Schneeburgen (Median 110 ms) und der Schätzfrage mit allen 100 Bots dicht auf dem Strahl (Median 136 ms, so hoch wie die dichte Menge auf dem Eis in rc.15). `load_test.py` 30 s: Median 136 ms.
- `sfx_browser.py` (40 Effekte), `browser_smoke.py` (1 von 1), `voice_browser.py`, Syntax-/Template-Prüfungen bestanden.
- Sichtprüfung mit Grafikkarte: Tempo-Bonus auf der Tafel, Zahlenstrahl mit Bots, Tipp mit Fähnchen, Auflösung mit Pfahl und Stern (Tipp 16, Lösung 15, Skala 0–40: 46 Punkte auf Server und Client), Schneeburgen mit beschädigten und eingestürzten Blöcken.
  - Dabei nachgebessert: Pfahl und Stern höher, weil der Stern in der Menge verschwand. „1 Block“ statt „1 Blöcke“.
  - Software-Renderer ohne Konsolenfehler.
- Durch die neuen Tests gefunden: Die Glocke nach der Schätzfrage wurde von `clear_chaos()` gelöscht. Die Outfit-Schätzfrage (4.608) lag nicht auf dem Raster. In den Fugen der Mauer konnte man sich durchschieben. Drei Tests lasen Dateien ohne UTF-8. Alles behoben, siehe `TEST_RESULTS.md`.
- GitHub Actions für rc.16 grün (Pull Request #12 und Lauf 47436134610 auf `main`), Image `latest` veröffentlicht. Unraid: keine Rückmeldung, der Nutzer geht davon aus, dass alles läuft.

**rc.15, 04.12.2026, lokal unter Windows 11:**
- Python **285/285** (43 neue in `test_rc15.py`, `test_rc14.py` erwartet 27 statt 23 Ehrungen), `clock_boundaries.py` (285 Tests bei 64 Uhrwerten), `npm test` **117/117** (9 neue in `parcours.test.js`).
- Neuer `parcours_network.py` (fünfmal hintereinander bestanden), alle bisherigen `*_network.py` und alle Lasttests bestanden. `world_load.py` jetzt mit Eisbahn (4 Kometen), Schatzsuche (5 Truhen) und Hürdenlauf: je 100 Bots, Median 110–136 ms. `load_test.py` 30 s: Median 136 ms.
- `sfx_browser.py` (38 Effekte), `browser_smoke.py` (1 von 1), `voice_browser.py`, Syntax-/Template-Prüfungen bestanden.
- Sichtprüfung mit Grafikkarte: Poller, Kometen, Truhen mit Lichtstrahl, Hürden stehend und umgekippt, Tafeln und Hinweise.
  - Dabei nachgebessert: Der Komet ist größer und schwebt auf 1,25 m. Der Lichtstrahl ist jetzt eine leuchtende Säule statt einzelner Funken. Der Hinweis führt bei einer Truhe im Lichtstrahl direkt zur Truhe.
  - Gefunden: kaputte Umlaute in den Schatzhinweisen unter Windows, weil `server.py` die Weltdaten mit der Systemkodierung las. Jetzt immer UTF-8.
  - Software-Renderer ohne Konsolenfehler.
- GitHub Actions nach dem Merge von PR #11 (`7134247`, Lauf 47426804747): grün, `latest` = rc.15. Laut Nutzer auf Unraid aktualisiert: „Läuft super.“

**rc.14, 04.12.2026, lokal unter Windows 11:**
- Python **242/242** (40 neue in `test_rc14.py`), `clock_boundaries.py` (242 Tests bei 58 Uhrwerten), `npm test` **108/108** (10 neue in `plaza.test.js`).
- Neuer `plaza_network.py` (fünfmal hintereinander bestanden), alle bisherigen `*_network.py` und alle Lasttests bestanden. `world_load.py` jetzt mit Schneeballschlacht: 100 Bots, 16 Zielscheiben, Median 115 ms. `load_test.py` 30 s: Median 135 ms.
- `sfx_browser.py` (33 Effekte), `browser_smoke.py` (1 von 1), `voice_browser.py`, Syntax-/Template-Prüfungen bestanden.
- Sichtprüfung mit Grafikkarte und 8 Bots: Lichterstufen, Stern am Boden, getragen und gesetzt, Zielscheiben und Krone.
  - Dabei nachgebessert: größere Birnen mit Perlenschnur, weil die ersten Ketten zwischen den Baumlichtern untergingen.
  - Der feste Stern auf der Spitze kam aus dem Dorfmodell heraus, sonst hätte „Spitzenstern aufsetzen“ keinen Sinn ergeben.
  - Das Aufgabenfeld ist jetzt in der Schneeballschlacht sichtbar.
  - Software-Renderer ohne Konsolenfehler.
- GitHub Actions nach dem Merge von PR #10 (`8e1fbc7`, Lauf 47403362288): grün, `latest` = rc.14. Laut Nutzer auf Unraid aktualisiert: „Läuft super.“

**rc.13, 04.12.2026, lokal unter Windows 11:**
- Python **202/202** (27 neue in `test_rc13.py`), `clock_boundaries.py` (202 Tests bei 56 Uhrwerten), `npm test` **98/98** (15 neue in `workshop.test.js`).
- Neuer `workshop_network.py`, alle bisherigen `*_network.py` und alle Lasttests bestanden. `world_load.py` jetzt mit voller Bäckerei: 100 Bots, 200 Bleche, Median 136 ms wie die Fabrik.
- `sfx_browser.py` (30 Effekte), `voice_browser.py`, Syntax-/Template-Prüfungen bestanden.
- `browser_smoke.py`: 1 von 1 nach Korrektur. Das Fabrik-Panel sagte „Band“ statt „Fließband“; das Panel wurde korrigiert, nicht der Test.
- `world_network.py` auf die neuen Fließband-Zeilen umgestellt, mit gleicher Abdeckung.
- Sichtprüfung mit Grafikkarte und 12 Bots (Öfen mit Feuerschein und Rauch, alle Spielzeuge, Werkbank, NPC-Wichtel, HUD), dabei Nudelhölzer, Feuerschein und Rauch nachgebessert. Software-Renderer ohne Konsolenfehler.
- GitHub Actions nach dem Merge von PR #9 (`880ebeb`, Lauf 47392271987): grün, `latest` = rc.13, laut Nutzer auf Unraid aktualisiert und läuft.

**rc.12, 04.12.2026, lokal unter Windows 11:** Python **175/175** (38 neue in `test_rc12.py`), `clock_boundaries.py` (175 Tests bei 50 Uhrwerten), `npm test` **83/83** (9 neue in `festive.test.js`), neuer `festive_network.py` und alle bisherigen `*_network.py`, alle Lasttests, `sfx_browser.py` (27 Effekte), `browser_smoke.py` (1 von 1 nach Korrektur), `voice_browser.py`, Syntax-/Template-Prüfungen bestanden. `browser_smoke.py` fand einen echten Rückschritt: „Neue Partie vorbereiten“ war während der 26-sekündigen Siegerehrung unerreichbar; der Knopf steht jetzt im Banner. `load_test.py`: Median 136 ms wie rc.11; die Intervalle von `chaos_load.py`/`compression_load.py` schwanken abwechselnd gemessen bei rc.11 und rc.12 gleich (109–138 ms). Sichtprüfung mit Grafikkarte und bis zu 12 Wichteln: Siegerehrung mit Kamerafahrt, Pokalen und Feuerwerk, Schneemänner mit Deko, Riesenschneemann; Software-Renderer ohne Konsolenfehler. **GitHub Actions nach dem Merge** (PR #8, `de05320`, [Lauf 47378181719](https://github.com/McHusky/nordpol-chaos/actions/runs/47378181719)): grün, `latest` veröffentlicht; laut Nutzer auf Unraid aktualisiert. Details in `TEST_RESULTS.md`.

**rc.11, 03.12.2026, lokal unter Windows 11:** Python **137/137** (22 neue in `test_rc11.py`), `clock_boundaries.py` (137 Tests bei 46 Uhrwerten), `npm test` **74/74** (8 neue in `nordwiese.test.js`), neuer `nordwiese_network.py` und alle bisherigen `*_network.py`, alle Lasttests, `sfx_browser.py` (24 Effekte), `browser_smoke.py` (1 von 1), `voice_browser.py`, Syntax-/Template-Prüfungen bestanden. `load_test.py`: Median 136 ms; abwechselnd mit rc.10 auf demselben Rechner 133–135 ms gegenüber 136–138 ms, also im Rauschen, Snapshots rund 1 % größer. Sichtprüfung mit Grafikkarte und 12 Bots: Nordwiese, Weihnachtsmann (winken, Fahne, Schiedsrichter, Flug), Rennen mit 13 Schlitten bei 240 FPS auf „Hoch“, Weitwurf mit Kraftanzeige und Weitenschildern. Software-Renderer ohne Konsolenfehler. **GitHub Actions nach dem Merge** (PR #7, `c991cfb`, [Lauf 47162877458](https://github.com/McHusky/nordpol-chaos/actions/runs/47162877458)): grün, `latest` veröffentlicht. Unraid nicht bestätigt. Details in `TEST_RESULTS.md`.

**rc.10, 03.12.2026, lokal unter Windows 11:** Python **115/115**, `clock_boundaries.py`, `npm test` **66/66** (7 neue in `look.test.js`), alle `*_network.py`, alle Lasttests, `load_test.py` (Median 115 ms), `sfx_browser.py` bestanden. `browser_smoke.py` **4 von 4**, `voice_browser.py` bestanden. Sichtprüfung mit Grafikkarte in allen drei Tageszeiten, Vorher/Nachher in `preview/`. Menüszene mit Grafikkarte ohne Bildratenbremse: rc.10 braucht 0,012–0,017 ms mehr pro Bild als rc.9 (3–6 % weniger FPS bei über 2.500 FPS). **GitHub Actions, Docker-Image und Unraid für rc.10: noch offen**, siehe Pull Request. Details in `TEST_RESULTS.md`.

**rc.9, 03.12.2026, lokal unter Windows 11:** Python **110/110**, `npm test` **59/59**, neuer `team_network.py` und alle bisherigen `*_network.py`, alle vier Lasttests, `load_test.py` (Median 137 ms, wie rc.8), `voice_browser.py`, `sfx_browser.py` (19 Effekte), Syntax-/Template-Prüfungen bestanden. Ein abwechselnder Vergleich rc.8/rc.9 auf demselben Rechner zeigt keine Verlangsamung, die Snapshots sind etwa 5–7 % größer. `browser_smoke.py` mit zwei Teams: **4 von 4 Läufen bestanden**. Live mit Babylon und Bots geprüft: Krampus-Jagd und Vertreiben, vier Teams mit 26 Wichteln, Schlussspurt-Banner, Teamergebnisse je Runde, Teamsieg im Finale. Dabei die überlaufende Teamleiste gefunden und behoben. **GitHub Actions, Docker-Image und Unraid für rc.9: noch offen**, siehe Pull Request. Details in `TEST_RESULTS.md`.

**rc.8, 03.12.2026, lokal unter Windows 11:** Python **92/92**, `npm test` **54/54**, alle vier `*_network.py`, alle vier Lasttests, `load_test.py` (Median 137 ms, wie rc.7 auf diesem Rechner), `voice_browser.py`, `sfx_browser.py` (18 Effekte), Syntax-/Template-Prüfungen bestanden. `browser_smoke.py` mit echtem Babylon und neuem Mausblock: vor der Korrektur 3 von 6 Läufen an der Mützenprüfung gescheitert (zufälliger Startplatz außerhalb der „Niedrig“-Detailreichweite, Testfehler, nicht rc.8), danach **6 von 6 bestanden**. Echte Mausereignisse in Chromium nachgewiesen: Ziehen dreht die Kamera, Klick fängt die Maus. Im Browser-Bereich der Desktop-App ist Mausfang grundsätzlich gesperrt (`WrongDocumentError`), dort greift der Hinweis. **GitHub Actions, Docker-Image und Unraid für rc.8: noch offen**, siehe Pull Request. Details in `TEST_RESULTS.md`.

**rc.7, 03.12.2026, lokal unter Windows 11:** Python **68/68**, `npm test` **38/38**, alle vier `*_network.py`, alle vier Lasttests, `load_test.py`, `voice_browser.py`, `sfx_browser.py`, Syntax-/Template-Prüfungen bestanden. `browser_smoke.py` mit echtem Babylon 6 von 7 Läufen bestanden (erster Lauf nach Chromium-Installation mit 20-s-Timeout gescheitert, danach sechs Erfolge ohne Codeänderung; in CI im ersten Anlauf grün). Echte Babylon-Darstellung mit GPU sichtgeprüft, 80 Wichtel bei 240 FPS auf Mittel und Hoch (starker Desktop). Snapshot-Intervalle unter Windows 110–137 ms statt 100 ms; derselbe Test mit rc.6 auf demselben Rechner zeigt 111–125 ms, also Plattform, nicht rc.7. **GitHub Actions nach dem Merge** ([Lauf 46997167154](https://github.com/McHusky/nordpol-chaos/actions/runs/46997167154)): komplett grün, Image-Test mit 100 Clients Median 100 ms / max. 106 ms, Babylon- und Mikrofon-Browsertest bestanden, `latest` veröffentlicht. Details in `TEST_RESULTS.md`.

Früher (rc.6-Handover): `python -m unittest discover -s tests -q` 64/64, `npm test` 31/31, Unraid-Template/Paketreferenzen bestanden, vollständiges rc.6-ZIP ohne Archivfehler.

Die folgenden Ergebnisse stammen aus dem dokumentierten rc.6-Entwicklungslauf (Linux-Sandbox); die aktuellen rc.9-Werte stehen in `TEST_RESULTS.md`:

| Prüfung | Dokumentiertes Ergebnis / Aussagegrenze |
|---|---|
| `compression_load.py --seconds 20` | 100 aktive WebSocket-Spieler (99 Gzip, 1 Legacy); min./median 198 Snapshots, Host-Intervall Median 100 ms, p95 114 ms; 336,40 MB JSON vs. 103,69 MB übertragene Snapshot-Nutzdaten, 69,2 % weniger; keine Voice, kein Protokoll-Overhead. Entspricht grob 41,5 Mbit/s aggregiertem Snapshot-Upload im Szenario. |
| `voice_load.py` | 100 komprimierte Spiel- plus 100 Voice-Verbindungen, 8 synthetische Sprecher, 4 s; min./median 614/702 Audioframes, min. 40 Spiel-Snapshots, Host-Intervall Median 100 ms. Keine echten Mikrofone/Lautsprecher in diesem Lasttest. |
| `world_load.py` | 100 Legacy-JSON-Clients, je 8 s Schmückwettbewerb/Fabrik, Median 100 ms; aktive Pickups/Fließband. |
| `chaos_load.py` | 100 Legacy-JSON-Clients, 6 s, Median 100 ms; Boxen, Minigun und SFX, 99,22 MB. |
| `release_network.py`, `world_network.py`, `social_network.py`, `chaos_network.py` | Echte WebSockets, Raumtrennung, Hostrechte, Pause, Export, Reconnect, einmalige Items, Fabrik, Voice-Mute/Auth, Sitzplätze, Waffen, Boxen, Krampus. |
| Vierstunden-Modus | 48 Runden auf simulierter Spieluhr; **kein vierstündiger Echtzeit-Test**. |
| `sfx_browser.py --executable /usr/bin/chromium` | Alle 16 Effekte mit echter Chromium-Web-Audio-Engine zu PCM berechnet, nicht-stille und endliche Samples, unterscheidbare Waffensounds, Stereo-Ortung und Peak-Headroom. Kein physischer Hörtest. |
| `ui_isolated.py` | Chromium-UI mit simuliertem Socket und Software-Renderer, keine Seitenfehler, ca. 9 FPS. Nicht die echte Babylon-Performance. |

**Ausstehend/unbekannt:** (seit rc.7 erledigt: echter Babylon-Renderer lokal und sichtgeprüft) visuelle Qualität/FPS auf schwächeren Nutzergeräten, menschlicher Hörtest von Musik und Krampus, echter Browser-Spielablauf und Mikrofon-Test des rc.6-Containers, rc.6-CI- und Unraid-Status, Internet-Latenz und reale 100-Spieler-Veranstaltung, vierstündiger Soak-Test. Die früher verwendete Entwicklungsumgebung konnte Babylon-NPM wegen DNS/Netzwerkbeschränkungen nicht herunterladen, Browserzugriff auf lokalen HTTP-Server war eingeschränkt, Docker/Unraid nicht lokal verfügbar. Eine neue Umgebung kann andere Möglichkeiten haben — zuerst tatsächlich prüfen. Niemals aus einem UI-Mock, einem Syntaxcheck oder einer simulierten Verbindung auf fertige reale Spielbarkeit schließen.

### Lokaler Start und Testbefehle

Im entpackten Repository (Python 3.13 und Node 24 empfohlen, beim Vendoring Netzwerk nötig):

```sh
python -m pip install -r requirements.txt
npm install --ignore-scripts --no-audit --no-fund --package-lock=false
npm run vendor
python server.py
```

Testbefehle (eigene Shell, die Netzwerk-/Lastskripte erzeugen überwiegend selbst Testserver; bei Portkonflikten frische Umgebung verwenden):

```sh
python -m unittest discover -s tests -v
python tests/clock_boundaries.py
npm test
python scripts/validate_template.py
python -m compileall -q server.py voice.py tests scripts
python tests/release_network.py
python tests/team_network.py
python tests/world_network.py
python tests/nordwiese_network.py
python tests/festive_network.py
python tests/workshop_network.py
python tests/plaza_network.py
python tests/parcours_network.py
python tests/arena_network.py
python tests/social_network.py
python tests/chaos_network.py
python tests/chaos_load.py
python tests/compression_load.py --seconds 20
python tests/voice_load.py
python tests/world_load.py
```

Echte End-to-End-Prüfung mit lokal laufendem Server und lokal vendortem Babylon; die CI-Datei ist maßgeblich für Reihenfolge und Setup:

```sh
python -m pip install playwright==1.57.0
python -m playwright install --with-deps chromium
python tests/sfx_browser.py
python tests/load_test.py --url http://127.0.0.1:8080 --seconds 30
# frische Serverinstanz starten, dann:
python tests/browser_smoke.py --url http://127.0.0.1:8080
# erneut frische Serverinstanz starten, dann:
python tests/voice_browser.py --url http://127.0.0.1:8080
```

### Konkrete Regressionen, die nicht wiederkommen sollen

- rc.1-Pausentest `test_pause_no_motion_no_clock_no_points` in CI: `239 != 238`, weil Float-Rundung plus Aufrunden eine Sekunde ergänzte. rc.2: ganzzahlige Mikrosekunden, fünf Regressionstests inkl. 200 Pausen und exakten Übergängen. Test niemals abschwächen.
- rc.17-Veröffentlichung (Lauf 47444105131): `browser_smoke.py` sah den Renderer nicht innerhalb von 30 s, obwohl die Seite geladen war. Die Abfrage pro Bild kam bei Software-WebGL nicht durch. Seitdem misst die Seite ihren Start selbst (Grenze 30 s), alle Wartestellen fragen per Timer ab (`tests/test_ci.py`), und der Image-Test läuft schon im Pull Request.
- Playwright/Ubuntu 26.04-Fehler: Ubuntu 24.04 fixieren, Runner-Upgrades bewusst testen.
- Node.js-20-Deprecation-Warnung: geprüfte moderne Actions-Versionen beibehalten.
- Keine Kugeln/Spielzeuge doppelt vergeben, keine Lieferungen oder Schläge durch Wände, erreichbare Stationen, keine unfairen Treffer während Aufgaben; Eingabe und Timer während Pause eingefroren.
- Keine zweite Stimme für denselben Spieler ohne Authentifizierung, keine Audioframes zwischen Räumen oder an stummgeschaltete Teilnehmer; Mute und Krampus-Opt-out auch bei Reconnect kontrollieren.
- Unbeleuchtete Babylon-Materialien (`disableLighting`) brauchen `emissiveColor`, sonst bleiben sie schwarz (rc.6-Festbeleuchtung war deshalb fast unsichtbar). Licht-Budget nicht überschreiten, sonst verschwinden die Schatten auf Schnee. Schatten-Bias/`forceBackFacesOnly` nicht entfernen, sonst Streifen auf den Platzfliesen.
- Quiz: Wertung immer über `quiz_correct()` (angezeigte Position), nie über den Rohindex in `QUIZ`; die ersten 12 Fragen nicht umsortieren, Tests verweisen darauf.
- Kamerafokus, Pointer Lock, Chat und Menüs dürfen nicht hängende Bewegungs-/Schusstasten verursachen. Soundeffekte deduplizieren, keine Lautstärkesprünge oder Stille durch fehlende Nutzerinteraktion verschweigen.
- rc.8: Die Babylon-Szene hängt beim Erzeugen eigene Eingabe an und bricht `pointerdown` ab; dann kommen `mousedown`/`mouseup` nie an (kein Mausfang, kein Klickwurf, kein Ziehen). `scene.detachControl()` in `babylon-renderer.js` nie entfernen und nirgends `attachControl()` aufrufen. Abgesichert durch `tests/input.test.js` und den Mausblock in `browser_smoke.py`.
- rc.8: Neue Sounds dürfen höchstens 0,5 s lang sein (`sfx`-Test); lieber den Sound kürzen als den Test lockern. `make_world.py` schreibt UTF-8 – unter Windows ohne `encoding='utf-8'` entstehen sonst cp1252-Dateien.
- rc.9 (Nachtrag): Zeitgrenzen immer als Endzeitpunkt vergleichen (`t < start + d`), nie als verstrichene Zeit (`t - start < d`). `(t+d)-t` kann in Gleitkomma knapp neben `d` liegen. Deshalb scheiterten nach dem rc.9-Merge zufällig `test_cosmetics` (Emote) und `test_chaos` (Hupe), je nach Stand von `time.monotonic()` auf dem Runner.
  - Alle 30 Stellen sind umgestellt.
  - `CooldownDeadlines.test_no_elapsed_time_comparisons_in_server` schlägt an, wenn wieder `t-x<d` im Server steht.
  - `tests/clock_boundaries.py` (CI) führt alle Unit-Tests bei ungünstigen Uhrwerten aus.
  - Tests, die genau auf eine Grenze prüfen, nie mit Spielraum „entschärfen“.
- rc.9: Alle Disziplinpunkte laufen über `Room.gain()`, sonst verdoppelt der Schlussspurt sie nicht. Neue Punktequellen nie direkt auf `p.raw` addieren (`test_rc9` prüft, dass kein direktes `raw+=` mehr im Server steht).
- rc.9: Der Krampus darf nur in `chaos_allowed()` existieren, niemanden mit `scare_off`, auf Bänken oder in Innenräumen jagen und keine Punkte nehmen. Beim Ändern von Häusern, Zäunen oder Bänken die Navigation mitprüfen (`nav_grid` ist gecacht, `test_rc9` prüft Wege von allen Verstecken).
- rc.9: Die Teamleiste ist ein 2×2-Raster in einer 180 px schmalen Spalte. `minmax(0,1fr)` und das Kürzen des Namens nicht entfernen, sonst laufen vierstellige Punktzahlen aus dem Kasten (in rc.9 live gefunden; `browser_smoke.py` prüft das mit „48.000“).
- rc.10: Babylons Glow-Ebene nutzt nur die Emissionsfarbe, keine Vertexfarben. Bunte Lampen nur über `referenceMeshToUseItsOwnMaterial` farbig halten, sonst wird wieder alles weiß.
- rc.10: Flächen mit Textur (Lichthöfe, Lichtkegel) brauchen Texturkoordinaten. Die prozedurale `Mesh`-Klasse erzeugt keine; ohne `planarUV` liest der Shader die Textur an einer durchsichtigen Ecke und die Fläche ist unsichtbar (seit rc.7 unbemerkt). `browser_smoke.py` prüft die UVs.
- rc.10: Das Pflaster muss unter 7 cm bleiben: Kontaktschatten liegen bei 7,5 cm, Fußspuren bei 7 cm (`look.test.js`). Die Baumhülle (`treeRadius`) nicht ändern, ohne die Kugelplätze im Renderer mitzuprüfen.
- rc.10: `backdrop-filter` nur für `body[data-quality="high"]`; über dem WebGL-Bild kostet Unschärfe sonst auf schwachen Rechnern Bildrate (`look.test.js`).
- rc.10: Beim Umbau des HUD die Test-Selektoren behalten: `#hud .quality`, `.sound-toggle`, `.diagnostics` (FPS per `textContent`), `#population`, `#captureMouse`, `[data-emote]`, `#mouseSensitivity`, `#invertMouse`, `#controlsToggle`/`#controlKeys` und alle 19 Tastenbelegungen.
- rc.11: Bahn- und Wurfformeln gibt es zweimal (`server.py` und `public/nordwiese.js`). Immer beide ändern; `test_rc11.py` und `nordwiese.test.js` prüfen dieselben Referenzwerte. Nichts Festes auf die Bahn stellen (Test prüft 540 Stellen × 7 Querlagen).
- rc.11: Countdown und Weitwurf-Haltezeit als Endzeitpunkt (`race_go`, `TOSS_MAX_HOLD`). Während einer Pause rechnet der Snapshot `go` mit `paused_at`, sonst läuft der Countdown im Client weiter.
- rc.11: Hinweise im Client müssen die Serverreichweite einhalten: Der Server prüft `<= r`, der Tannen-Hinweis zeigt „[ E ]“ erst ab `< r − 0,05` (vorher `r + 0,1`, E ging dann ins Leere).
- rc.11: Selbst gebaute Flächen in `engine.js` brauchen die richtige Eckenreihenfolge, sonst zeigt die Normale nach unten und die Fläche ist im Babylon-Licht dunkelblau (Schneewall).
- rc.11: Die Marktstand-Tests in `test_rc8.py` räumen die 18 zufälligen Geschenke weg. Lag eines direkt am Stand, nahm E zuerst das Geschenk (in `clock_boundaries.py` reproduzierbar).
- rc.11: Kartengrenzen nicht fest in Tests eintragen. `motion.test.js` und `winter.test.js` prüfen die neuen Grenzen; der Schnee lag nach der Erweiterung im Norden sonst im Zaun.
- rc.12: Der Gastgeber muss im Finale jederzeit „Neue Partie vorbereiten“ (`#reset`) erreichen. Während der Ehrung ist das Ergebnisfenster ausgeblendet, deshalb wandert der Knopf in `#ceremonyActions`. `browser_smoke.py` wartet nach „Beenden“ höchstens 20 s darauf; den Test nicht verlängern, sondern den Knopf erreichbar halten.
- rc.12: Ablauf der Ehrung (`CEREMONY_BEATS` ↔ `BEATS`) und Schneeregeln (`snowy`, Wege, Kugeltempo, Größen) stehen in `server.py` und `public/festive.js`. Immer beide ändern; `test_rc12.py` liest die JS-Liste per Regex, `festive.test.js` liest die Python-Liste, beide prüfen dasselbe Schnee-Raster (2015 von 2520 Punkten).
- rc.12: Das Feuerwerk muss in den Funken-Puffer passen (`capacity('spark:0')` = 200, Spitze 120 je Farbe, `festive.test.js`). Mehr Raketen oder Funken nur mit größerem Puffer.
- rc.12: Die Kamerafahrt muss über dem Publikum bleiben (Augenhöhe ≥ 3,9 m, Blick nach Norden), sonst verdecken die Reihen das Podest. Gewinner-Namensschilder brauchen die `onPodium`-Ausnahme, weil die Sichtlinie sonst an der eigenen Stufe hängen bleibt.
- rc.12: Das Podest ist ein dauerhaftes Hindernis südlich des Baums. Nichts Festes darauf oder in die Publikumsreihen stellen; `test_rc12.py` prüft freie Plätze für 100 Wichtel. `test_rc8.py` und `market.test.js` kennen es als überspringbar (`JUMPABLE` `podium: 0`).
- rc.13: Backstube und Werkstatt haben ihre Zahlen nur in `world-layout.json` (`scripts/make_world.py`); `server.py` und `workshop.js` lesen dieselben Werte. Neue Gegenstände immer an vier Stellen ergänzen: Server, `parseItem`, Modell in `workshopItems()`/`heldItemKey` und Name in `workshopItemName`. `workshop.test.js` zählt alle 70 Server-Varianten durch.
- rc.13: Backzeiten als Endzeitpunkt (`tray_quality`), Startzeiten der Bleche in `resume()` um die Pause verschieben. `clock_boundaries.py` kennt die Back- und Arbeitszeiten.
- rc.13: Stationen dürfen sich die Reichweite nicht teilen (`test_rc13`), ihr Mittelpunkt darf nicht blockiert sein. Die Ostseite der Fabrik (um x = 44, z = −25) muss frei bleiben: `quality.test.js` prüft dort die Kamera an der Wand. Die Werkbank stand zuerst dort und steht deshalb zwischen den Bändern.
- rc.13: Das Fabrik-Panel muss „Fließband“ enthalten (`browser_smoke.py`, festgehalten in `workshop.test.js`).
- rc.14: Baum und Schneeballschlacht haben ihre Zahlen nur in `world-layout.json` (`treefest`, `snowfight`); `server.py` und `plaza.js` lesen sie dort. Punkte für Stufen, Stern, Scheiben und König laufen über `gain()`.
- rc.14: Der Spitzenstern auf der Baumspitze gehört nicht ins Dorfmodell (`plaza.test.js` prüft das). Sonst steht beim Schmücken schon ein Stern oben.
- rc.14: Zielscheiben verfallen nach `life` Sekunden. Tests und Debug-Werkzeuge, die feste Scheiben setzen, müssen sofort prüfen oder die Startzeit selbst setzen.
- rc.14: Die Aufgabentafel am Baum muss „Gold 35“ enthalten (`browser_smoke.py`, festgehalten in `plaza.test.js`).
- rc.15: Eisbahn, Schatzsuche und Hürden haben ihre Zahlen nur in `world-layout.json` (`icerink`, `treasure`, `hurdles`, erzeugt von `scripts/make_world.py`). Die gespiegelten Formeln (`chain_points`, `bumper_bounce`, `comet_step`, `zone_radius`, `hurdle_cross`) immer in `server.py` und `parcours.js` gleich ändern; `test_rc15.py` und `parcours.test.js` vergleichen dieselben Referenzwerte.
- rc.15: `world-layout.json` immer mit `encoding='utf-8'` lesen. Die Hinweise der Schatzorte haben Umlaute; mit der Systemkodierung wurden sie unter Windows zu „MÃ¶hrennase“.
- rc.15: Jede Teilstrecke braucht genau eine Hürde mit freiem Anlauf (`test_rc15.py`). Wer Checkpoints verschiebt, muss die Hürden in `make_world.py` mitziehen. Die erste Runde beginnt auf Teilstrecke 7 (Checkpoint 0 noch nicht erreicht).
- rc.15: Die Kette ist ein Endzeitpunkt (`t < chain_at + chain`), keine Differenz. Tests mit der Uhr rufen `catch_comet(p, t)`, `open_chest(p, t)` oder `ice_points(p, t, base)` direkt mit fester Zeit auf, weil `action()` `now()` nimmt.
- rc.15: Truhen müssen auch im kleinsten Suchkreis liegen (Kreismittelpunkt höchstens `zone[1] · 0,6` neben der Truhe). Nicht größer machen, sonst zeigt der Kreis an der falschen Stelle.
- rc.16: Quizshow und Schneeburgen haben ihre Zahlen nur in `world-layout.json` (`quizshow`, `snowforts`, erzeugt von `scripts/make_world.py`), die Schätzfragen in `ESTIMATES` in `server.py`. Die gespiegelten Formeln (`speed_bonus`, `estimate_value`, `estimate_points`, `block_height`, `fort_push`) immer in `server.py` und `arena.js` gleich ändern; `test_rc16.py` und `arena.test.js` vergleichen dieselben Referenzwerte.
- rc.16: Die Schätzfrage wird vor jedem `award()` aufgelöst (Ergebnisse, Rundenwechsel ohne Ergebnisphase, `finish()`). Beim Wechsel in die Ergebnisse **nach** `clear_chaos()`, sonst löscht es die Glocke. Die Schätzpunkte laufen über `gain(p, pts, double=True)`, nie zusätzlich über den Endspurt.
- rc.16: Jede Schätzantwort muss auf dem Raster ihrer Skala liegen und vom Strahl aus erreichbar sein (`test_rc16.py`). Neue Dorf-Fragen aus dem Code berechnen, nicht als feste Zahl eintragen.
- rc.16: Der Mauer-Schub braucht die Fugenregel (hinaus entlang der Wandnormalen). Ein einfacher Schub weg vom nächsten Block lässt Wichtel in kleinen Schritten durch die Fuge. `test_rc16.py` und `arena.test.js` laufen gegen jeden Block und jede Fuge.
- rc.16: Ohne laufende Uhr (`_started_us is None`) gibt es keinen Tempo-Bonus. Tests, die `quiz_index` von Hand setzen, erwarten weiter genau 20 Punkte (`test_release.py`, `test_winter.py`). Die Fragefächer 0–4 treffen weiter die Zeitpunkte aus `test_clock.py`.
- rc.16: In der Leuchtliste des Babylon-Renderers bleibt `parc:beam` am Ende, `arena:star` steht davor (`parcours.test.js`).
- rc.17: Die Bahn ist ±6,5 m breit (`TRACK.width` ist die halbe Breite), die Randpfosten stehen bei ±6,85 m. Der erste Hang-Entwurf lag deshalb mit Rücken und Ecken in der Innenkurve und reichte bis an die 50-m-Marke des Wurffelds. Den Hang nur so ändern, dass `test_rc17.py` (Fußabdruck außerhalb von Bahn, Pfosten, Wurffeld und Hindernissen) und `rodel.test.js` (kein Vertex der Rodel-Geometrie auf der Bahn) grün bleiben.
- rc.17: Hangformel, Zug und Schlittenphysik stehen in `server.py` und `rodel.js` gleich (`hill_height`/`hillHeight`, `hill_slope`/`hillSlope`, `sled_velocity`/`sledVelocity`); beide Tests vergleichen dieselben Referenzwerte. Positionen bleiben bodenbezogen, die Hanghöhe nie in Serverregeln oder `p.y` einrechnen.
- rc.17: Das statische Weltbudget (`world.test.js`, unter 350.000 Ecken) nicht anheben. Neue Dorfdetails mit verdeckten Flächen sparen (`Mesh.cyl` mit `caps`, gröbere Kugeln).
- rc.17: Leuchtende Scheiben und Lämpchen müssen eine Farbe aus `GLOW_COLORS` haben, nichts anderes darf diese Farben benutzen (`village.test.js`).
- rc.17: Die Sturzphasen gehen ohne Sprung ineinander über (`avatar.test.js`, Schritte von 5 ms). Der erste Entwurf federte mit `cos` statt `sin` nach und sprang beim Aufschlag um 0,12 rad zurück.
- rc.13: Tests mit fester Punktzahl in der Fabrik oder Bäckerei setzen `room.orders` selbst, sonst bringt ein zufällig passender Wunsch oder eine passende Bestellung Bonuspunkte (`world_network.py`, `test_game.py`).
- rc.8: `browser_smoke.py` scheiterte zufällig in etwa 40 % der Läufe beim Warten auf zwei Mützen: Auf Grafik „Niedrig“ zeichnet der Renderer Wichtel ab 19 m Kameraabstand ohne Mütze, und der Gast startet zufällig auf dem Ring um den Baum bis zu ca. 25 m entfernt. Die Mützenprüfung läuft deshalb auf „Mittel“ (32 m). `SmokeTestAssumptions` in `tests/test_rc8.py` schlägt an, wenn jemand die Detailreichweite auf „Mittel“, den Startring oder den maximalen Kamerazoom so ändert, dass das nicht mehr reicht.

## 9. Versionsgeschichte

| Version | Schwerpunkt / Ergebnis |
|---|---|
| v0.1 | Grundgerüst: 3D-Dorf, Multiplayer, sechs Disziplinen, vier Zeitmodi, eigener Renderer |
| v0.1.1 | GitHub-/GHCR-/Unraid-Paket, Docker, Healthcheck, CI, Versions-/Rollback-Tags |
| v0.2.0 | Babylon.js, GPU-Geometrie, Prediction, Interpolation, Grafikstufen, FPS/Ping; CI-Runner-Fix im Anschluss |
| v0.3.0 | Modulare Charaktere, weichere Animationen, zunächst 128 auswählbare Skins und vier Emotes (Auswahl später entfernt) |
| v1.0.0-rc.1 | Zusammengefasste v0.4–v0.9-Roadmap: Winterwelt, neun Disziplinen, Host- und Pausensystem, Chaosgeschenke, Rundenpläne, Ergebnisexport, erste Skalierung |
| v1.0.0-rc.2 | Ganzzahlige Spieluhr, Pause-Rundungsfehler behoben |
| v1.0.0-rc.3 | Größere Karte, zufällige Baumkugeln, betretbare Bäckerei/Fabrik, echte Fließbänder und Kollisionen |
| v1.0.0-rc.4 | Voice, Mute-Liste, Textchat, zufällige 4.608 Skins, 12 Emotes, Waffen, Bänke, privater Krampus |
| v1.0.0-rc.5 | Bonk & Bounce: räumliche Sounds, Boxen/Stürze, Überraschungsgeschenke, Sprungbretter, Partyhupe |
| v1.0.0-rc.6 | Quality & Feel: Pointer Lock/Zoom/Kamera-Kollision, Grafikdetails, Animationen, Krampus-Sound, bessere Eisphysik, automatische Checkpoints, Gzip-Snapshots |
| v1.0.0-rc.7 | Winterzauber: Himmel, Echtzeitschatten, leuchtende Fenster/Lichter, Schneedecke, Fußspuren, 3D-Krampus mit Gebrüll, Wettkampfmusik, Quiz mit 113 Fragen und Lösungseinblendung |
| v1.0.0-rc.8 | Dorfleben: Maus repariert (Babylon-Eingabe abgekoppelt, Klick-Mausfang, Ziehen ohne Mausfang), Fernwartungs-Tasten, Boxen mit Laufzeitausgleich, Marktstände mit Leckereien, Bänke/Zäune überspringbar, goldene Glöckchen, Geschenkeregen, Dorfmusik, Atemwölkchen |
| v1.0.0-rc.9 | Teamgeist: Teams (auto/aus/2/4) mit Durchschnittswertung, Teamleiste, Ringe und Teamsieg; streunender Krampus mit Wegfindung, den man gemeinsam per Schneeball vertreibt; Schlussspurt mit doppelten Punkten; Sterne skalieren mit der Spielerzahl |
| v1.0.0-rc.10 | Look & Feel: eigene Schriften und Glas-HUD, einklappbare Steuerungshilfe, Medaillen; Tone-Mapping und „blaue Stunde“, farbiger Glow, Lichtkegel, sichtbare Lichthöfe, weiches Nordlicht; Kopfsteinpflaster, neuer Baum mit Stern, runde Wichtel mit Haaren |
| v1.0.0-rc.11 | Nordwiese: Schlittenbahn und Wurfplatz nördlich des Dorfes; Weihnachtsmann mit Schlitten, Rentieren und Rudolph (Geschenke, Flug vor dem Geschenkeregen); neue Disziplinen Rentierschlitten-Rennen und Tannenbaum-Weitwurf; elf Disziplinen |
| v1.0.0-rc.12 | Siegerehrung & Schneemann: Podest südlich des Baums, Pokale, Fanfaren, Feuerwerk und Kamerafahrt; 17 Ehrungen für besondere Leistungen; Sternebewertung der Disziplinen im Finale und im Export; Schneemann neu mit rollenden, wachsenden Kugeln, Stapeln und Deko |
| v1.0.0-rc.13 | Backstube & Werkstatt: Bäckerei mit Teigen, Ausstechern, drei Öfen mit Backzeiten (hell/goldbraun/verbrannt), Verzierungen und Bestellungen; Fabrik mit vier Spielzeugarten, kaputten Spielzeugen und Werkbank, Papierfarben und Wunschzettel; 12 bzw. 5 Arbeitsplätze statt 3 bzw. 2; arbeitende NPC-Wichtel; drei neue Ehrungen (20) |
| v1.0.0-rc.14 | Lichterbaum & Schneeballkönig: seltene Kugeln weiter draußen, drei gemeinsame Lichterstufen mit Helferbonus, Spitzenstern zum Holen und Aufsetzen; hochklappende Holzwichtel-Zielscheiben, Krone und Bonus auf den Schneeballkönig; drei neue Ehrungen (23) |
| v1.0.0-rc.15 | Eisbahn, Schatzkarte & Hürdenlauf: Schneepoller zum Abprallen, gleitende Kometen und Sternenkette auf dem Eis; Schatztruhen an 15 Orten mit Hinweisen, schrumpfendem Suchkreis und Lichtstrahl; Hürden mit sauberem Sprung oder Stolpern, Rundenzeiten und Raumrekord im Rundlauf; vier neue Ehrungen (27); UTF-8-Fix beim Lesen der Weltdaten |
| v1.0.0-rc.16 | Quizshow & Schneeburg: Tempo-Bonus für schnelle richtige Antworten, sechste Frage als Schätzfrage auf einem Zahlenstrahl mit Lösungsstern (23 Fragen, zwölf über das Dorf); vier Schneeburgen als Deckung in der Schneeballschlacht, die einstürzen und mit E wieder aufgebaut werden; drei neue Ehrungen (30) |
| v1.0.0-rc.17 | Rodelhang & Fachwerkdorf: Rodelhang im Innenfeld der Schlittenbahn und freie Schlitten an vier Ständern in Lobby und Vorbereitung (Hangzug, Gleiten, Verfolgerkamera, Ehrung Rodel-Rakete); Fachwerkhäuser mit verschneiten Schindeldächern, Eiszapfen, Fensterläden, Blumenkästen, Kränzen, Girlanden und hängenden Schildern; Wichtel mit zehn Gesichtsausdrücken, Leerlaufaktionen und Sturz in drei Phasen mit Aufstehen |
| v1.0.0-rc.18 | Lichterdorf & Party-Gaudi: Fenster leuchten nicht mehr durch Wände (Verdecker im Leucht-Mesh, Scheiben ohne Bloom), Lichtpfützen, Laternen, Rauch; begehbare Wichtelstube und Café, Marktbuden mit Satteldach, Wegweiser; Gruppentanz, Doppelsitzer, Glatteis, Schneeballkanone; Power-ups und König der Burg; Bonus-Ereignisse Goldene Minute, Schneesturm, Bescherung; kompakte Spielerzeilen (−20 %), Lasttest einer ganzen Partie |
| v1.0.0-rc.19+ | Noch nicht implementiert; Vorschläge/Prioritäten in Abschnitt 10 |

Die ursprüngliche 0.1–1.0-Roadmap ist als erste Feature-Umsetzung weitgehend abgedeckt, aber der aktuelle RC ist **keine** final freigegebene v1.0. Ein höherer Versionsname macht das Spiel nicht ausgereift.

## 10. Offene Baustellen und empfohlene nächste Entwicklung

Die folgenden Punkte sind Arbeitsaufträge/Vorschläge, **keine bereits implementierten Features**. Der Nutzer bat zuletzt darum, „alles in geil“ zu machen, Grafik/Animationen/Maussteuerung/Krampus-Ton zu verbessern und das Spiel auf Herz und Nieren zu prüfen. Er fragt ausdrücklich, ob 100 Leute daran wirklich Spaß hätten. Er möchte keine Rückfragen pro Entwicklungsschritt.

### P0 — Qualität tatsächlich nachweisen, bevor neue Funktionen massenhaft hinzukommen

- [ ] *(rc.7 teilweise: Babylon lokal ausgeführt, echte Screenshots, FPS mit 80 Wichteln gemessen, CI-Rauchtest lokal und GitHub Actions grün; Unraid nicht geprüft, Event-Loop/Speicher nicht gemessen.)* Neuesten GitHub-Stand, CI-Status und reale rc.6-Basis prüfen. Babylon installieren/ausführen, sofern neue Umgebung es erlaubt. Richtige Babylon-Screenshots und Videos statt nur Software-UI-Mocks. FPS, Frame-Time, Ping, Event-Loop-Latenz, Upload und Speicher mit wenigen sowie vielen Spielern messen.
- [ ] *(rc.8 teilweise: Ursache des kaputten Klick-Mausfangs gefunden und behoben, Ziehen ohne Mausfang, Fernwartungs-Tasten, Ausreißerfilter, echter Maustest in Chromium; ein Mensch mit echter Maus muss es noch in Chrome/Edge/Firefox gegenprüfen.)* Kamera und Steuerung mit echter Maus/Pointer Lock testen: Innenräume, Wandnähe, Zoom, Sprinten, seitliches Laufen, Schießen, Chat, Emotes, Fokuswechsel. Intuitive Standardwerte, klare erste Steuerungshilfe, keine störenden Kamerasprünge. Bei Bedarf Steuerung/Animation entkoppeln und lokale Prediction/Reconciliation nachschärfen.
- [ ] *(rc.7 teilweise: aufgenommenes Gebrüll, Musik mit eigenem Regler und Ducking; im Browser geladen und abgespielt, aber kein menschlicher Hörtest.)* Krampus-Ton tatsächlich im Browser hören/abspielen und bei unterschiedlichen Lautstärkeeinstellungen, AudioContext-Autoplay und Voice-Überlagerung prüfen. Opt-out, reduzierte Animation und keine extremen Lautstärken erhalten. Spielsound-Lautstärke, ggf. getrennte Regler für Musik/Effekte/Voice, zugängliche Einstellungen.
- [ ] Performance-Budget festlegen und messen statt 60 FPS pauschal versprechen. Ziel: auf typischen Desktop-Browsern flüssig, auch mit vielen Wichteln; Frame-Time-Spitzen und Fallback klar diagnostizieren.

### P1 — Visuell deutlicher Sprung Richtung Konzeptbild

- [ ] *(rc.10 teilweise: runde Wichtel mit Haaren, Fellsaum, Stiefeln; einheitliches HUD, Licht und Farbkorrektur, Pflaster, neuer Baum. rc.17: zehn Gesichtsausdrücke, Leerlaufaktionen, Sturz in drei Phasen mit Aufstehen. Offen: Gruppenemotes, Handgesten, Mimik beim Sprechen.)* Einheitlicher Art-Stil: eigenständige hochwertige stilisierte Wichtel, runde Silhouetten, Mützen, Gesichter, Kleidung, Animationen mit Idle-Varianten, Vorwärtsneigung, Hand-/Armbewegungen, glaubwürdige Treffer-/Sturz-/Aufstehsequenzen, Emotes mit Persönlichkeit. Zufällige serverseitige Skins behalten.
- [ ] *(rc.17 teilweise: Fachwerk auf Steinsockeln, verschneite Schindeldächer mit Eiszapfen, Giebel, Schornsteine, Fensterläden, Blumenkästen, Kränze, Girlanden und hängende Schilder an allen Kulissenhäusern; Backstube und Fabrik mit Schindeldach und Symbolen. Offen: Innenräume der Kulissenhäuser, Marktstände, Asset-Pipeline und Texturen. rc.18: Fenster mit Rahmen, Vorhängen und Deko, Licht nicht mehr durch Wände, Lichtpfützen, Laternen, Rauch; Wichtelstube und Café begehbar; Marktbuden mit Satteldach. Offen: Innenräume der übrigen vier Häuser, Asset-Pipeline und Texturen.)* Statt nur mehr einfache Quader: glaubwürdige Häuser mit verschneiten Schindeldächern, Tiefenstaffelung, Holzbalken, Fenstern, Marktständen, Schildern, Innenräumen, sauberer Materialpalette, Details und gut erkennbaren Laufwegen. Asset-Pipeline für eigene GLB/glTF-Modelle und Texturen erwägen; nur selbst erstellte oder eindeutig lizenzierte Assets. LOD, Instancing und Textur-/Meshbudgets berücksichtigen. Neue Assets nicht extern bei jedem Spielstart laden.
- [x] *(rc.7 weitgehend: Schatten, Himmel, warme Fenster, Lichthöfe, Fußspuren, Wettkampfmusik. rc.8: Atemwölkchen und Dorfmusik ergänzt.)* Schönere Beleuchtung, dezente Schatten, Schnee-/Atem-/Schrittpartikel, warme Fenster, tiefer Winterhimmel, atmosphärische Musik und Ambience (abschaltbar, rechtlich nutzbare Musik). Treffer, Punkte und Interaktionen mit visuellem und akustischem Feedback kombinieren. Keine unnötigen Postprocessing-Kosten auf niedriger Qualitätsstufe.
- [ ] *(rc.8 teilweise: funktionierende Marktstände mit Leckereien, acht versteckte goldene Glöckchen, Bänke überspringbar/begehbar, Zäune mit hohem Sprung. Offen: neue begehbare Orte, Schilder zur Orientierung. rc.17: Rodelhang als neuer Ort, Schilder an den Häusern zeigen, was drin ist. rc.18: Wichtelstube und Café als begehbare Treffpunkte, vier Wegweiser an den Kreuzungen.)* Mehr begehbare Orte und kleine Geheimnisse, funktionierende Marktstände, verständliche Schilder und Orientierung; sichtbare Geometrie, Kollision, Minimap, Spawns und Erreichbarkeit gemeinsam ändern. Niedrige Hindernisse künftig glaubwürdig überspringbar machen, ohne Wandglitches.

### P1 — Wettbewerbe mit Spieltiefe, nicht nur Sammeln

- [x] *(rc.14 weitgehend: seltene Kugeln weiter draußen, gemeinsame Lichterstufen mit Helferbonus und sichtbaren Lichterketten, Spitzenstern als Wettlauf zum Schluss. Offen: Spielgefühl mit echten Menschen, Bedarf je Stufe, mehrere Abgabeseiten bei 100 Spielern.)* Baum: unterschiedlich schwierige Sammelorte, sichtbare Dekoration, sinnvolle Anreize für seltene Kugeln, Bonusaufgaben/Serien, mehrere Abgabezugänge statt eines Staus. Bei 100 Spielern Verfügbarkeit und Wege messen. Kein Zurück zum direkt daneben stehenden Abholtisch.
- [x] *(rc.13 weitgehend: Bäckerei mit zwei Teigen, drei Formen, Backzeiten und Qualität, zwei Verzierungen, Bestellungen; Fabrik mit vier Spielzeugarten, kaputten Spielzeugen und Werkbank, Papierfarben, Wunschzettel; Schritt-für-Schritt-Hinweise; arbeitende NPC-Wichtel als Dekoration; 12 bzw. 5 Arbeitsplätze. Offen: Spielgefühl und Punkteverhältnis mit echten Menschen, Team- oder Gruppenaufträge, NPCs mit eigener Aufgabe im Spiel.)* Fabrik: wechselnde Bestellungen, unterschiedliche Spielzeugtypen, arbeitende NPC-Wichtel, mehrere parallele Arbeitsstationen, sinnvolle Produktionskette/Fehlersituationen; Team- oder Gruppenwettbewerb optional. Bäckerei: echte Rezepte, verschiedene Zutaten, Backzeiten, Qualität/Bestellungen statt einfacher Lieferung. Verständliche kurze Tutorial-Aufgaben.
- [ ] *(rc.14 teilweise: hochklappende Holzwichtel-Zielscheiben, goldene Scheiben, Schneeballkönig mit Krone und Bonus. rc.16: Deckung durch vier Schneeburgen, die einstürzen und wieder aufgebaut werden. rc.18: Power-ups (Riesenschneeball, Dreifachwurf, Schutzmütze) und König der Burg als Teamvariante. Offen: weitere Spielvarianten. rc.15 weitgehend für Eis-Arena, Schatzsuche und Rundlauf: Schneepoller, Kometen und Sternenkette; Truhen mit Hinweisen, schrumpfendem Suchkreis und Lichtstrahl; Hürden, Rundenzeiten und Raumrekord. Offen: Spielgefühl mit echten Menschen, Kettenfenster, Suchkreis und Hürdenhöhe nachjustieren.)* Schneeballschlacht: abwechslungsreiche Ziele, Deckung, Trefferfeedback, faire Power-ups, mehrere Spielvarianten. Eis-Arena: mehr spielerische Entscheidungen, Hindernisse, rutschende Bewegung. Schneemannbau: unterschiedliche Teile/Größen/Zubehör statt derselben Sammelschleife — *rc.12 weitgehend: Kugeln im Tiefschnee rollen und wachsen lassen, stapeln, gemeinsam bauen, Deko bei Herrn Frost, Riesenschneemann. Offen: Spielgefühl mit echten Menschen, Punkteverhältnis, Schneemänner umwerfen oder bewerten.* Schatzsuche: wechselnde Fundorte und Hinweise. Rundlauf: Hindernisparcours. *Schlittenrennen seit rc.11 als eigene Disziplin.* Quiz: deutlich größerer, variabler Fragenpool — *rc.7 erledigt: 113 Fragen, keine Wiederholung je Partie, gemischte Antworten, Lösungseinblendung.* *rc.16 erledigt: Tempo-Bonus und eine Schätzfrage je Runde auf dem Zahlenstrahl (23 Fragen).* Nächster Schritt: Fragekategorien, Bildfragen, mehr Schätzfragen.
- [ ] *(rc.9 teilweise: Teams mit Durchschnittswertung und Teamsieg, Sterne in Eis-Arena und Schatzsuche skalieren mit der Spielerzahl. rc.13: Bäckerei 12 statt 3 Stationen, Fabrik 5 statt 2 Arbeitsplätze, Bestellungen und Wünsche wachsen mit der Spielerzahl, Lasttest mit 100 Bots in der Bäckerei. Offen: Engpässe mit 100 echten Menschen beobachten, teambasierte Disziplinvarianten.)* Für 24/50/100 Teilnehmer skalierende Ressourcen, parallele Bereiche/Teams oder instanzierte Wettbewerbe konzipieren, ohne das gemeinsame Dorf aufzugeben. Balancing und faire Wertung bei unterschiedlichen Gruppengrößen. Alle vier Dauern und Host-Auswahl beibehalten.
- [ ] *(rc.9 teilweise: Schlussspurt mit doppelten Punkten in jeder Disziplin, Teamwertung über die ganze Partie, Krampus-Jagd in den freien Phasen. rc.18: Bonus-Ereignisse mitten in der Disziplin: Goldene Minute, Schneesturm, Bescherung.)* 30-Minuten-Partie darf nicht nur ein Vorgeschmack auf dieselben 48 Fünf-Minuten-Runden sein: variable Herausforderungen, Teamwechsel, Bonusereignisse, freie Phasen und Pausen, keine Langeweile durch acht Wiederholungen.

### P2 — Soziale Sandbox und bewusst albernes Chaos

- [ ] *(rc.8 teilweise: Geschenkeregen in Lobby/Vorbereitung. rc.11: Weihnachtsmann mit Geschenken und Flug, Schlitten im Rennen. rc.17: freie Schlitten an vier Ständern in Lobby und Vorbereitung, Rodelhang. Offen: Schlitten für zwei, Schneeballkanonen, Ausrutschen. rc.18: Doppelsitzer, Schneeballkanone, Glatteis mit Ausrutschen, Schneesturm als Bonus-Ereignis. Offen: Rentier-Ereignisse, Bananenschalen.)* Fahrbare Schlitten (ggf. gemeinsam nutzbar), Schneeballkanonen, Bananenschalen/Ausrutschen, Rentier-Ereignisse, Geschenkeregen, Schneestürme, spontane Bonusaufgaben. Neue Gegenstände mit eigenen Sounds und gutem physischem Feedback, immer servervalidiert und begrenzt. Keine wiederholten unfairen Störungen oder blockierten Wege.
- [x] *(rc.9: streunender 3D-Krampus für alle mit Wegfindung, räumlichem Gebrüll, Fang mit Umfallen, gemeinsamem Vertreiben per Schneeball und serverseitig beachteter Abschaltung. Die private Überraschung aus rc.7 bleibt. Offen: Hörtest, Feinabstimmung mit echten Spielern.)* Krampus als tatsächliches stylisiertes 3D-Monster, das durchs Dorf streunt bzw. einzelne Spieler überrascht, mit räumlichem Geräusch und sinnvoller KI/Wegfindung. Nicht alle gleichzeitig erschrecken; persönliche Abschaltung konsequent respektieren. Derzeit nur Overlay.
- [x] *(rc.12: Siegerehrung mit Podest, Pokalen, Feuerwerk und Kamerafahrt, Ehrungen für besondere Leistungen, Sternebewertung der Disziplinen. Offen: Hörtest, Ehrung mit vielen echten Spielern im Bild, Auswertung der Bewertungen nach einer echten Feier.)* Gemeinsamer Abschluss der Partie, bei dem alle zusammenkommen, statt nur einer Tabelle.
- [ ] *(rc.17 teilweise: Sturz in drei Phasen mit Nachfedern und Aufstehen über ein Knie, passend zur Umfallzeit. rc.18: Gruppentanz im Takt mit Konfetti, Bänke am Kamin der Wichtelstube.)* Ragdoll-ähnliche Animationen verbessern; volle Physik nur mit kontrolliertem Performance-/Synchronisierungsaufwand. Mehr Interaktionen, gemeinsames Sitzen, Tanzen, Gruppenemotes, kleine versteckte Gags, soziale Treffpunkte.
- [ ] Voice-Komfort verbessern (Sprechindikator, Regelung, Stummschaltungen, ggf. Proximity-Modus als Option); moderations- und barrierefreundlich. Keine Aufnahme ohne explizites Ziel und Zustimmung.

### P0/P1 — Skalierung und Release-Härtung laufen parallel

- [ ] *(rc.18 teilweise: Name und Aussehen in Spielerzeilen nur bei Änderung, −20 % pro Snapshot.)* Gzip ist nur erster Schritt. Relevanzfilter/Interest Management, inkrementelle Snapshots, Quantisierung und statische Daten nicht ständig übertragen; Profiling vorher/nachher, kontrollierte Protokollmigration und Fallback. Broadcast- und Queue-Limits, Frame-Limits, Disconnect/Reconnect und langsame Clients robust behandeln.
- [ ] Audio-Upload deutlich effizienter machen oder ausreichende Serverbandbreite sicherstellen. 100 Sprecher sind nicht gleichzeitig unterstützt, 100 Zuhörer können schon bei wenigen Sprechern viel Upload beanspruchen. Tatsächliche Zielkonfiguration messen.
- [ ] *(rc.18 teilweise: `party_load.py` spielt eine ganze Partie mit 100 Clients durch alle elf Disziplinen, mit drei Wiederverbindungen, in der CI.)* Längere Lasttests mit wechselnden Disziplinen, Jitter, Reconnects, Voice und aktiven Spielobjekten; 4-h-Soak-Test, CPU/RAM/Netzwerk und Browser-FPS erfassen. Nicht nur Verbindungen zählen. Sicherheitsprüfung (Inputgrößen, Hostrechte, Origin, Raumtrennung, Spam, XSS, Rechte von Reconnect-Tokens, Reverse Proxy). Datenschonend instrumentieren.
- [ ] Optionale Wiederherstellung laufender Partien nach Serverneustart bzw. persistente Ergebnisdaten untersuchen, ohne unnötige Betriebsabhängigkeiten. Derzeit RAM-only; bis dahin automatische Updates während der Veranstaltung deaktiviert lassen.
- [ ] Lizenz des eigenen Repositories klären (bisher keine eigene Open-Source-Lizenz festgelegt), verwendete Fremd-Assets/Lizenzen dokumentieren; keine Rechte im Namen des Nutzers festlegen.

## 11. Wie beurteilen wir Spielspaß mit 100 Teilnehmern?

Letzte qualitative Einschätzung im Chat: Mit Freunden/Kollegen könnte das derzeit für 15–30 Minuten unterhaltsam sein; eine gelungene vierstündige Weihnachtsfeier ist **nicht belegt und in der jetzigen Form eher unwahrscheinlich**. Das ist eine Design-Einschätzung, keine empirische Nutzerstudie. Ein 100-WebSocket-Test ist kein Playtest mit 100 Menschen.

Empfohlener Freigabepfad vor finaler 1.0:

| Stufe | Praxisprüfung | Was beobachten/messen? |
|---|---|---|
| 2–4 echte Browser | LAN, alle Grundaktionen, 1–2 Runden | Kamera/Fokus, Kollisionen, Audio, Chat, Reconnect, Hostrechte, Fehlerkonsole |
| 8–12 reale Menschen | 30 Minuten | Verstehen Neulinge die Steuerung? Spielen sie freiwillig weiter? Welche Mechaniken/Spiele machen Spaß? Wo sind Staus, Wartezeiten, Frust? |
| 24–50 reale Menschen | 30–60 Minuten | Stationen/Wege, Punktefairness, Gruppen, Voice-Komfort, Internet-Ping, Bandbreite, Browser-FPS, Abbrüche |
| 100 reale Menschen | 30–60 Minuten und anschließend langer Test | End-to-End-Stabilität, Ressourcen, Moderation, Zugänglichkeit, hohe Last mit echten 3D-Clients und Voice |
| Vierstunden-Freigabe | 4 Stunden echte Serverlaufzeit und aktive Runden | Kein RAM-/Queue-Wachstum, Drift, Absturz oder ungewollte Unterbrechung; abwechslungsreicher Spielablauf und sichere Pausen |

Release-Gate: grüne CI inkl. echtem Babylon-/Audio-Browser-Test, realer Homeserver-/Internet-Test, akzeptable Performance mit Zielspielern, keine kritischen Blocker, klare Anleitung, stabiler Langzeitablauf und vor allem positives freiwilliges Spielerfeedback. Final 1.0 erst nach belastbarer Prüfung statt allein aufgrund einer fertig klingenden Featureliste.

## 12. Fortlaufendes Tracking

Nach jeder nächsten Version hier einen datierten Eintrag ergänzen und Abschnitte 3, 5, 8–10 aktualisieren. `CHANGELOG.md` bleibt die detaillierte technische Historie und `TEST_RESULTS.md` das konkrete Testprotokoll. Widersprüche immer anhand des aktuellen Codes und realer Tests auflösen.

### 02.12.2026 — Handover erstellt (rc.6)

- Vorhandenes rc.6-Archiv, Repository-Dateien, technische Architektur und Testprotokolle gelesen.
- Vollständiges Archiv und Delta per SHA-256 identifiziert. ZIP-Integrität, 64 Python-Tests, 31 JS-Tests und Unraid-Template erneut lokal geprüft, alle erfolgreich.
- Kein neuer Spiel-Build, keine Codeänderung, kein Push, kein neues Docker-Image. Aktueller Remote- und Homeserver-Status nicht neu verifiziert.
- Nächste Priorität: tatsächliche Babylon-Qualität und Steuerung prüfen, visuellen Stil deutlich verbessern, vorhandene Minispiele mit echter Spieltiefe ausbauen, reale Spieler- und Langzeittests vorbereiten.

### 03.12.2026 — rc.7 Winterzauber

- **Basis:** Commit `1104438` (rc.6 + handover.md) im lokalen Klon; Arbeit auf Zweig `rc7-claude`, als PR #1 nach `main` gemergt (Merge-Commit `c3c195a`).
- **Implementiert:** Himmelskuppel und Licht-Paletten, PCF-Echtzeitschatten (Mittel/Hoch), Leucht-Mesh mit Lichthöfen für Fenster/Lichter, schattierte Schneedecke, geschichteter Schneefall, Fußspuren, 3D-Krampus mit aufgenommenem Gebrüll, zwei Wettkampf-Musikstücke mit Regler und Ducking, Quiz mit 113 Fragen ohne Wiederholung, gemischten Antworten und Lösungseinblendung.
- **Dateien:** neu `public/atmosphere.js`, `public/krampus.js`, `public/music.js`, `public/audio/*`, `tests/test_winter.py`, `tests/winter.test.js`; geändert `server.py`, `public/babylon-renderer.js`, `public/game.js`, `public/sfx.js`, `public/index.html`, `public/style.css`, `.github/workflows/docker.yml`, `VERSION`, `package.json`, Doku. Keine Datenmigration; Snapshot nur um `quizReveal` erweitert.
- **Entscheidungen:** Krampus bleibt ein privates Ereignis (keine Serveränderung, kein Streunen), damit Opt-out und Fairness unverändert gelten. Schatten nur ab Mittel, Niedrig bleibt für schwache Geräte unverändert günstig. Musik nur während Disziplinen, weil die Lobby-Generierung in dieser Sitzung nicht freigegeben war. Audio über PixelLab mit dem Konto des Nutzers erzeugt (ca. 10 Musik- und 2 Effekt-Generierungen), nur zwei Stücke und ein Effekt ausgewählt.
- **Tests:** siehe Abschnitt 8 und `TEST_RESULTS.md`.
- **GitHub-/Unraid-Status:** GitHub Actions grün (PR und `main`), Image `latest` und `sha-c3c195a…` veröffentlicht. Unraid unbekannt.
- **Offen:** Hörtest, Unraid, schwache Geräte, Lobby-Musik, Atemwölkchen, Spieltiefe der Disziplinen, reale Spielertests.
- **Lieferform:** Git-Zweig statt ZIP. Commit-Message: `feat: rc.7 winter atmosphere, 3D Krampus, music and bigger quiz`.
- **Nächste Aufgaben:** auf Unraid mit 2–4 echten Browsern spielen, dann P1-Spieltiefe (Baum, Fabrik, Bäckerei).

### 03.12.2026 — rc.8 Dorfleben

- **Basis:** `main` mit `7f55794` (rc.7 + Doku-Nachtrag zum CI-Lauf). Arbeit auf Zweig `rc8-claude`, Pull Request nach `main`. Den Merge übernimmt der Nutzer.
- **Auftrag:** Der Nutzer ging schlafen und bat, selbständig ohne Rückfragen weiterzumachen: Maussteuerung, Mausfang per Klick, Boxen, interaktivere Welt und die übrigen Punkte dieser Datei.
- **Implementiert:**
  - Babylon-Szene-Eingabe abgekoppelt: Hauptursache für den Mausfang und das Klick-Werfen, die nicht funktionierten.
  - Klick fängt die Maus, Ziehen dreht die Kamera auch ohne Mausfang, Ausreißerfilter, Fehlerhinweis nur bei echtem Fehlschlag.
  - Fernwartungs-Tasten (`input.js`).
  - Boxen mit Laufzeitausgleich, größerer Reichweite, Drehung zum Ziel und sofortiger Animation.
  - Marktstände mit Kakao, Lebkuchen und Überraschungsgeschenk.
  - Überspringbare und begehbare Bänke; Zäune mit hohem Sprung.
  - Acht goldene Glöckchen.
  - Geschenkeregen.
  - Dorfmusik und Atemwölkchen.
- **Dateien:**
  - Neu: `public/input.js`, `public/market.js`, `public/audio/village-1.mp3`, `public/audio/village-2.mp3`, `tests/test_rc8.py`, `tests/input.test.js`, `tests/market.test.js`, `tests/breath.test.js`.
  - Geändert: `server.py`, `public/game.js`, `public/babylon-renderer.js`, `public/motion.js`, `public/visuals.js`, `public/atmosphere.js`, `public/sfx.js`, `public/music.js`, `public/index.html`, `scripts/make_world.py`, `public/world-layout.json/.js` (`bells`), `tests/browser_smoke.py` (Mausblock, Mützenprüfung auf „Mittel“), `tests/winter.test.js`, `.github/workflows/docker.yml`, Doku.
  - Keine Datenmigration. Die Spielerdaten im Snapshot haben vier Felder mehr.
- **Entscheidungen:**
  - Boxen bleibt auf Lobby/Vorbereitung beschränkt, weil ein bestehender Test das Boxen in Disziplinen verbietet; ein Hinweis erklärt das.
  - Leckereien und Glöckchen wirken nur außerhalb der Disziplinen, damit die Wertung fair bleibt; der Kakao-Schub endet beim Disziplinstart.
  - Zäune erhalten einen Sprungzuschlag (1,25 m statt 1,15 m), damit nur ein hoher Sprung sie überwindet (normale Sprunghöhe ca. 1,15 m bei 20 Hz).
  - Dorfmusik bewusst leiser abgemischt (ca. −18,5 LUFS).
  - Atemwölkchen auf Niedrig aus.
  - Die Glocke ist kürzer als gewünscht, weil der bestehende Soundtest Effekte über 0,5 s verbietet.
- **Tests:** siehe Abschnitt 8 und `TEST_RESULTS.md`.
- **GitHub-/Unraid-Status:** Zweig gepusht, Pull Request offen; CI-Ergebnis siehe Pull Request. Unraid unbekannt.
- **Offen:**
  - Echte Maus in mehreren Browsern und über TeamViewer durch einen Menschen.
  - Hörtest der Dorfmusik.
  - Atemwölkchen sind dezent und nur im Profil gut sichtbar.
  - Spieltiefe der Disziplinen, streunender Krampus, Schlitten.
  - Reale Spielertests.
- **Nächste Aufgaben:** Pull Request prüfen und mergen; mit 2–4 echten Browsern Maus, Boxen, Stände und Glöckchen spielen; dann P1-Spieltiefe.

### 03.12.2026 — rc.9 Teamgeist

- **Basis:** `main` mit `1da10e0` (rc.8, PR #3, Actions-Lauf 47064377113 grün). Arbeit auf Zweig `rc9-claude`, Pull Request nach `main`. Gemergt wird nur auf ausdrückliche Ansage des Nutzers.
- **Auftrag:** „Hat funktioniert. Aber da muss noch einiges passieren um ein spaßiges Spiel für 100 Leute zu haben.“ Ohne Rückfragen weiterarbeiten.
- **Implementiert:**
  - Teams: Modus auto/aus/2/4, ausgeglichene Verteilung, Nachzügler ins kleinste Team, Durchschnittswertung je Runde, Teamleiste, Abzeichen, Ringe, Minimap-Farben, Teamzeilen im Rundenergebnis, Teamsieg im Finale und im Export, kein Punkt für Schneebälle auf das eigene Team.
  - Streunender Krampus mit Rasternavigation, Jagd, Fang (umfallen, fallen lassen, Schutz), Vertreiben per Schneeball mit Geschenkesack, Statusleiste, Minimap-Punkt, Warnhinweis, Fang-Sound und Laufanimation des vorhandenen 3D-Modells.
  - Die Krampus-Abschaltung gilt jetzt auch auf dem Server.
  - Schlussspurt mit doppelten Punkten in den letzten 30 s jeder Disziplin.
  - Sterne in Eis-Arena und Schatzsuche skalieren mit der Spielerzahl.
- **Dateien:**
  - Neu: `public/teams.js`, `tests/test_rc9.py`, `tests/teams.test.js`, `tests/team_network.py`.
  - Geändert: `server.py`, `public/game.js`, `public/babylon-renderer.js`, `public/krampus.js`, `public/sfx.js`, `public/index.html`, `public/style.css`, `tests/browser_smoke.py` (zwei Teams, Teamleiste, Ringe, Überlauf), `.github/workflows/docker.yml`, `VERSION`, `package.json`, Doku.
  - Keine Datenmigration. Die Spielerdaten im Snapshot haben ein Feld mehr, der Raum sechs neue Felder.
- **Entscheidungen:**
  - Teamwertung als Durchschnitt statt Summe, damit ungleiche Teamgrößen (Nachzügler, Abgänge) fair bleiben.
  - Automatische Teams erst ab 4 Wichteln. Bei kleinen Runden stört die Teamwertung eher, als dass sie verbindet.
  - Der Krampus streunt nur in Lobby und Vorbereitung. Während der Disziplinen würde er die Wertung verfälschen.
  - Er nimmt keine Punkte, und Sprinten entkommt ihm. Er soll Gruppenaktionen auslösen, nicht bestrafen.
  - Die nötigen Treffer wachsen mit der Spielerzahl, damit 100 Leute ihn nicht in einer Sekunde vertreiben.
  - Schlussspurt verdoppelt statt Bonuspunkte zu verteilen. So bleiben die Disziplinregeln unverändert und das Ende wird spannend.
  - Keine neuen Audiodateien. Der Fang-Sound ist synthetisch (`krampusCatch`, unter 0,5 s), das Gebrüll ist die vorhandene Aufnahme.
- **Tests:** siehe Abschnitt 8 und `TEST_RESULTS.md`.
- **GitHub-/Unraid-Status:** Zweig gepusht, Pull Request offen; CI-Ergebnis siehe Pull Request. Unraid unbekannt.
- **Offen:**
  - Ob Krampus-Häufigkeit, Tempo und Trefferzahl mit echten Menschen Spaß machen, ist nicht belegt. Die Werte stammen aus Simulationen und Bot-Läufen.
  - Hörtest von Fang-Sound und Schlussspurt-Ton.
  - Engpässe in Bäckerei und Fabrik bei 100 Spielern.
  - Teambasierte Disziplinvarianten, zum Beispiel Team-Staffel.
  - Reale Spielertests.
- **Nächste Aufgaben:** Pull Request prüfen und mergen; 8–12 echte Spieler, 30 Minuten mit Teams; Rückmeldung zu Krampus und Schlussspurt einholen; dann P1-Spieltiefe (Bäckerei, Fabrik) für große Gruppen.

### 03.12.2026 — rc.10 Look & Feel

- **Basis:** `main` mit `eb24f34` (rc.9 plus Zeitgrenzen-Korrektur, PR #5, Actions-Lauf 47087940440 grün). Arbeit auf Zweig `rc10-claude`, Pull Request nach `main`. Gemergt wird nur auf ausdrückliche Ansage des Nutzers.
- **Auftrag:** „Ich möchte vor allem, dass das Look & Feel besser wird. Es wirkt alles sehr billig.“
- **Befund vorher** (Screenshots mit Grafikkarte): sieben gleich aussehende dunkle Kästen im HUD, dauerhaft eingeblendete Tastenliste, abgeschnittene Auswahlfelder; Platz wie Badezimmerfliesen; blasse Pastell-Dämmerung; alle Lichter glühen weiß; kastige Wichtel mit kahlem Hinterkopf; Baum aus Kegeln mit weißen Ringen; Schneeflocken als Würfel.
- **Implementiert:**
  - Oberfläche: Fredoka/Nunito (OFL, lokal), Designblock in `style.css`, neuer Kopf oben links, einklappbare Steuerungshilfe, Medaillen, Namensschilder, Startkarte, Einblend-Animation.
  - Licht: Tone-Mapping, Kontrast, Sättigung, neue Paletten, farbiger und engerer Glow, Lichtkegel, Lichthöfe mit UVs, Nordlicht-Verlauf, runde Flocken.
  - Welt: Kopfsteinpflaster, neuer Baum mit Stern, Lampen an den Astspitzen, Kugelplätze über `treeRadius()`.
  - Wichtel: runde Beine, Stiefel, Fellsaum, Kragen, Haare, Augenbrauen, runder Umhang und Schürze.
- **Dateien:**
  - Neu: `tests/look.test.js`, `preview/rc9-lobby-before.jpg`, `preview/rc10-lobby.jpg`, `preview/rc10-village.jpg`.
  - Geändert: `public/index.html`, `public/style.css`, `public/game.js` (Einklappen, Medaillen), `public/babylon-renderer.js`, `public/atmosphere.js`, `public/engine.js`, `public/visuals.js`, `public/avatar.js`, `scripts/vendor.mjs`, `package.json` (zwei Schriftpakete), `tests/browser_smoke.py`, `.github/workflows/docker.yml` (Schriften im Image-Test), `VERSION`, Doku.
  - Keine Datenmigration, Server und Protokoll unverändert.
- **Entscheidungen:**
  - Schriften lokal über NPM statt Google Fonts: keine externen Dienste im Spielbetrieb, gleiche Kette wie Babylon.
  - Glasunschärfe nur auf „Hoch“: `backdrop-filter` über dem WebGL-Bild kostet auf schwachen Rechnern Bildrate.
  - Baum mit gleicher Hülle wie vorher, damit Kugelplätze, Kollision und Abgabe unverändert bleiben.
  - Wichtel mit denselben 53 Mesh-Schlüsseln und Gelenkpunkten: Animationen, Thin-Instance-Batches und die 4.608 Kombinationen bleiben gleich.
  - Keine fremden Assets: Pflaster, Baum, Stern, Wichtel und Lichttexturen sind prozedural im Code erzeugt.
- **Tests:** siehe Abschnitt 8 und `TEST_RESULTS.md`.
- **GitHub-/Unraid-Status:** Zweig gepusht, Pull Request offen; CI-Ergebnis siehe Pull Request. Unraid unbekannt.
- **Offen:**
  - Wirkung und Bildrate auf schwächeren Rechnern, Firefox/Safari.
  - Häuser und Dächer sind noch einfache Quader mit Dachprismen (nächster sichtbarer Schritt).
  - Idle-Varianten, Gesichtsausdrücke und Sturz-/Aufstehanimation der Wichtel.
- **Nächste Aufgaben:** Pull Request prüfen und mergen; auf Unraid ansehen und Rückmeldung zur Optik einholen; danach Häuser oder Spieltiefe der Disziplinen, je nach Rückmeldung.

### 03.12.2026 — rc.11 Nordwiese

- **Basis:** `main` mit `02873a3` (rc.10, PR #6, Actions-Lauf 47100617833 grün). Arbeit auf Zweig `rc11-claude`, Pull Request nach `main`. Gemergt wird nur auf ausdrückliche Ansage des Nutzers.
- **Auftrag:** „Das ist ja immer noch alles recht simpel. Cool wäre noch mehr Weihnachtlichkeit. Ein Weihnachtsmann, ein Schlitten mit Rentieren, vielleicht auch als Wettrennen, Tannenbaum-Weitwurf wäre cool.“
- **Implementiert:**
  - Nordwiese: Karte nach Norden erweitert, Torbogen, Schlittenbahn mit Randsteinen, Spurrillen, Schneewall, 16 Lichtertoren und Turbo-Feldern, Wurfplatz mit Weitenmarken und Tannenstapeln, eigene Minimap.
  - Weihnachtsmann mit großem Schlitten, fünf Rentieren und Rudolph: Geschenke per E, Flug vor jedem Geschenkeregen, Startflagge, Schiedsrichter.
  - Disziplin `sleigh`: Startaufstellung, Countdown, Schlittenphysik mit Vorhersage, Tore, Runden, Platzierung, Turbo, Verfolgerkamera, vereinfachte ferne Schlitten.
  - Disziplin `treetoss`: Tanne holen, Kraftanzeige, Wurfbogen mit Überschlag, Aufprall, Weitenschilder, Rundenrekord.
  - Fünf neue Sounds; Kompatibilitätsrenderer zeichnet Bahn, Schlitten, Weihnachtsmann und Tannen.
- **Dateien:**
  - Neu: `public/nordwiese.js`, `public/santa.js`, `tests/test_rc11.py`, `tests/nordwiese.test.js`, `tests/nordwiese_network.py`.
  - Geändert: `server.py`, `scripts/make_world.py`, `public/world-layout.json/.js`, `public/engine.js`, `public/babylon-renderer.js`, `public/game.js`, `public/motion.js`, `public/atmosphere.js`, `public/sfx.js`, `public/index.html`, `public/style.css`, `tests/test_game.py`, `tests/test_rc8.py`, `tests/motion.test.js`, `tests/winter.test.js`, `tests/clock_boundaries.py`, `.github/workflows/docker.yml`, `unraid-templates/nordpol-chaos.xml` (nur Beschreibung), `VERSION`, `package.json`, Doku.
  - Keine Datenmigration. `Player.data()` unverändert; der Raum-Snapshot hat drei neue Felder (`go`, `tosses`, `santa`), `progress` ist für die neuen Disziplinen belegt. Ältere Clients müssen neu laden.
- **Entscheidungen:**
  - Neues Gelände statt Umbau des Dorfes: Das Dorf mit Baum, Ständen und Wegen bleibt unverändert, die Bahn braucht viel freie Fläche.
  - Beide neuen Disziplinen in der klassischen 30-Minuten-Partie (Runde 2 und 5), weil der Nutzer sie ausdrücklich wollte. Schneemann und Eis-Arena rücken dafür in den zufälligen Teil; ab 60 Minuten kommen weiterhin alle Disziplinen vor, nichts wurde entfernt. `test_game.py` erwartet deshalb als zweite Runde `GAMES[1]` statt fest `cookies`.
  - Schlitten kollidieren nicht miteinander: Bei bis zu 100 Schlitten auf 6,5 m Breite gäbe es sonst Dauerstau am Start. Die Startaufstellung ist gemischt, damit niemand dauerhaft vorne steht.
  - Weitwurf zählt die Summe aller Würfe statt nur der Bestweite: Jeder Wurf lohnt sich bis zum Ende, und es bleibt Bewegung zwischen Stapel und Linie. Drei Stapel verteilen den Andrang.
  - Countdown frisst Zeit des Wettbewerbs (3 s von 250 s), statt die Rundenuhr zu verlängern; so bleiben alle Spieldauern exakt.
  - Ferne Schlitten vereinfacht (ab Platz 41 nach Abstand), damit 100 Schlitten nicht die Bildrate kosten.
  - Alle Modelle prozedural, alle Sounds synthetisch; keine neuen Fremd-Assets.
- **Tests:** siehe Abschnitt 8 und `TEST_RESULTS.md`. Angepasst, nicht abgeschwächt: `test_game.py` (Rundenplan), `test_rc8.py` (Geschenke an Ständen), `motion.test.js` und `winter.test.js` (neue Grenzen), `clock_boundaries.py` (neue Zeitkonstanten).
- **GitHub-/Unraid-Status:** Zweig gepusht, Pull Request offen; CI-Ergebnis siehe Pull Request. Unraid unbekannt. *Nachtrag 04.12.2026:* Pull Request #7 gemergt (`c991cfb`), Actions-Lauf 47162877458 grün, `latest` = rc.11.
- **Offen:**
  - Spielgefühl mit echten Menschen: Lenkung, Tempo, Länge von 8 Runden, Kraftkurve, Punkteverhältnis zu den anderen Disziplinen.
  - 100 Schlitten auf schwächeren Rechnern.
  - Schlitten in der freien Phase fahren, Schlittenkollisionen, Hindernisse auf der Bahn.
  - Häuser und Dächer, Idle-Varianten und Gesichtsausdrücke (aus rc.10).
- **Nächste Aufgaben:** Pull Request prüfen und mergen; mit echten Spielern Rennen und Weitwurf testen und nachjustieren; danach Häuser oder Spieltiefe der älteren Disziplinen, je nach Rückmeldung.

### 04.12.2026 — rc.12 Siegerehrung & Schneemann

- **Basis:** `main` mit `c991cfb` (rc.11, PR #7, Actions-Lauf 47162877458 grün). Arbeit auf Zweig `rc12-claude`, Pull Request nach `main`. Gemergt wird nur auf ausdrückliche Ansage des Nutzers.
- **Auftrag:** „Okay, das läuft alles super. Wie können wir das noch verbessern?“ Aus den Vorschlägen gewählt: „Siegerehrung + Schneemann“ (Siegerehrung mit dem Weihnachtsmann, Schneemann mit Rollen, Stapeln und Schmücken; eine kleine Bewertungsfunktion im Finale gehörte zum Vorschlag).
- **Implementiert:**
  - Siegerehrung: dauerhaftes Podest südlich des Baums, Aufstellung von Gewinnern und Publikum, Ablauf in 26 s mit Banner, Fanfaren, Konfetti, Pokalen, Teamsieg und Ehrungen, Feuerwerk (56 Raketen, deterministisch), Kamerafahrt, Weihnachtsmann jubelt, Überspringen und Gastgeber-Knopf im Banner.
  - Ehrungen: 17 Kategorien aus serverseitigen Statistiken, in der Gesamtwertung und im Export.
  - Sternebewertung: 1–5 Sterne je gespielter Disziplin im Finale, Durchschnitt und Stimmen in der Gesamtwertung und im Export.
  - Schneemann: Kugeln im Tiefschnee anfangen und rollen (wachsen mit der Strecke, bremsen), Fuß abstellen, stapeln, gemeinsam bauen, Punkte für den fertigen Schneemann, Riesenschneemann, Deko bei „Herr Frost“, Hinweise, HUD-Fortschritt, Minimap.
  - Drei neue Sounds; Kompatibilitätsrenderer zeigt Podest, Pokale, Schneemänner und Feuerwerk.
- **Dateien:**
  - Neu: `public/festive.js`, `tests/test_rc12.py`, `tests/festive.test.js`, `tests/festive_network.py`.
  - Geändert: `server.py`, `scripts/make_world.py`, `public/world-layout.json/.js`, `public/engine.js`, `public/babylon-renderer.js`, `public/game.js`, `public/motion.js`, `public/santa.js`, `public/sfx.js`, `public/index.html`, `public/style.css`, `tests/test_game.py`, `tests/test_rc8.py`, `tests/market.test.js`, `tests/clock_boundaries.py`, `.github/workflows/docker.yml`, `unraid-templates/nordpol-chaos.xml` (nur Beschreibung), `VERSION`, `package.json`, Doku.
  - Keine Datenmigration. `Player.data()` unverändert; der Raum-Snapshot hat zwei neue Felder (`snowmen`, `ceremony`), neuer Befehl `rate`. Ältere Clients müssen neu laden.
- **Entscheidungen:**
  - Podest dauerhaft statt nur im Finale: So gibt es keine plötzlich erscheinende Kollision unter laufenden Wichteln, und man kann auch in den freien Phasen darauf herumspringen. Platz südlich des Baums, weil dort genug freie Fläche für 100 Zuschauer liegt.
  - Ehrung 26 s mit Überspringen: lang genug für drei Plätze, Team und Ehrungen, aber jeder kann sofort zur Tabelle. Der Gastgeber behält „Neue Partie vorbereiten“ im Banner, damit niemand warten muss.
  - Feuerwerk aus der Zeit berechnet statt vom Server geschickt: Alle sehen dasselbe, ohne zusätzlichen Netzverkehr.
  - Gewinner frieren während der Ehrung ein: Sonst laufen sie vom Podest, bevor die Kamera sie zeigt. Jubeln und Emotes gehen weiter.
  - Schneemann-Punkte erst für den fertigen Schneemann und nach eigener Kugelgröße: belohnt Bauen statt Pendeln und macht gemeinsames Bauen fair. Wachstum über die Fläche (`r²`), damit große Kugeln immer länger dauern. Riesen und Deko als kleine Zusatzziele.
  - Tiefschnee nur abseits von Platz, Wegen, Eis und Häusern: Die geräumten Wege zeigen, wo man nicht rollen kann. Server und Bild nutzen dieselbe Wegeliste aus `world-layout`.
  - Bewertung bewusst klein: nur im Finale, nur gespielte Disziplinen, letzte Stimme zählt, keine Namen im Export.
  - Alle Modelle prozedural, alle Sounds synthetisch; keine neuen Fremd-Assets.
- **Tests:** siehe Abschnitt 8 und `TEST_RESULTS.md`. Angepasst, nicht abgeschwächt: `test_game.py` (neue Schneemann-Regeln statt 10-Punkte-Lieferung), `test_rc8.py` und `market.test.js` (Podest als überspringbares Hindernis), `clock_boundaries.py` (neue Zeitkonstanten). `browser_smoke.py` unverändert; sein Fehlschlag führte zur Korrektur des Gastgeber-Knopfs.
- **GitHub-/Unraid-Status:** Zweig gepusht, Pull Request offen; CI-Ergebnis siehe Pull Request. Unraid unbekannt.
- **Offen:**
  - Spielgefühl des Schneemanns mit echten Menschen: Wachstum, Tempoabzug, Punkte im Vergleich zu anderen Disziplinen.
  - Siegerehrung mit vielen echten Spielern im Bild (geprüft bis 12), Hörtest von Fanfare und Feuerwerk.
  - Firefox und Safari, 100 echte Spieler.
  - Aus rc.11: Schlitten in der freien Phase, Häuser und Dächer, Idle-Varianten.
- **Nächste Aufgaben:** Pull Request prüfen und mergen; eine echte Partie bis zur Siegerehrung spielen und die Sternebewertungen im Export ansehen; danach Spieltiefe für Bäckerei und Fabrik oder Häuser, je nach Bewertung und Rückmeldung.
- **Nachtrag:** Der Nutzer hat PR #8 selbst gemergt (`de05320`), der Actions-Lauf 47378181719 auf `main` war grün, und rc.12 läuft auf dem Unraid-Server („Läuft super“).

### 04.12.2026 — rc.13 Backstube & Werkstatt

- **Basis:** `main` mit `de05320` (rc.12, PR #8, Actions-Lauf 47378181719 grün). Arbeit auf Zweig `rc13-claude`, Pull Request nach `main`. Gemergt wird nur auf ausdrückliche Ansage des Nutzers.
- **Auftrag:** „Ich hab schon gemerged und auf dem Server geupdatet. Läuft super. Mach bitte mit den nächsten Patches weiter.“ Ohne Rückfrage gewählt: der nächste offene P1-Punkt aus Abschnitt 10, Spieltiefe für Bäckerei und Fabrik samt Engpässen bei vielen Spielern.
- **Implementiert:**
  - Bäckerei: zwei Teige, drei Ausstecher, drei Öfen, in denen Bleche allein backen (hell, goldbraun, verbrannt), höchstens zwei Bleche je Bäcker, zwei Verzierungen, zwei Abgaben. Dazu Bestellungen, die mit der Spielerzahl wachsen. Schritt-Hinweise führen durch das Rezept der ältesten Bestellung, ein Ton meldet „goldbraun“, das HUD zeigt Bestellungen und eigene Bleche.
  - Fabrik: vier Spielzeugarten mit eigenen Modellen, 15 % kaputt (Werkbank zwischen den Bändern), drei Packtische mit Papierfarbe, Lieferung nach Papierfarbe, Wunschzettel.
  - NPC-Wichtel an den Bändern legen auf und fangen ab (nur im Client, aus den Fließband-Zeilen abgeleitet).
  - Neue Einrichtung und getragene Gegenstände (Teigkugel, Blech mit passenden Plätzchen, Spielzeug, Geschenk), Ofenfeuer mit Glow, Rauch bei verbrannten Blechen, rauchende kaputte Spielzeuge; Kompatibilitätsrenderer zeigt alles.
  - Drei neue Sounds, drei neue Ehrungen (jetzt 20).
- **Dateien:**
  - Neu: `public/workshop.js`, `tests/test_rc13.py`, `tests/workshop.test.js`, `tests/workshop_network.py`.
  - Geändert: `server.py`, `scripts/make_world.py`, `public/world-layout.json/.js`, `public/engine.js`, `public/babylon-renderer.js`, `public/game.js`, `public/sfx.js`, `public/index.html`, `tests/test_game.py`, `tests/test_world_expansion.py`, `tests/world_network.py`, `tests/world_load.py`, `tests/clock_boundaries.py`, `tests/ui_isolated.py`, `.github/workflows/docker.yml`, `unraid-templates/nordpol-chaos.xml` (nur Beschreibung), `VERSION`, `package.json`, Doku.
  - Keine Datenmigration. `Player.data()` unverändert; neues Snapshot-Feld `orders`, Fließband-Zeilen mit zwei Feldern mehr, neue Gegenstands-Zeichenketten. Ältere Clients müssen neu laden.
- **Entscheidungen:**
  - Bleche backen ohne Aufsicht: Der Ofen ist nicht mehr blockiert, während jemand wartet, und Bäcker können parallel den nächsten Teig vorbereiten. Das Risiko „verbrannt“ ersetzt das stumpfe Warten.
  - Höchstens zwei Bleche je Bäcker statt einer Grenze je Ofen: Niemand kann alle Öfen belegen, und viele Bäcker passen trotzdem hinein.
  - Verbrannt gibt noch 3 Punkte, erfüllt aber nie eine Bestellung: Fehler kosten, bestrafen aber nicht mit null.
  - Bestellungen nie doppelt, die älteste zählt zuerst: vorhersehbar, und die Hinweise können zielgerichtet führen. Anzahl `3 + online // 12` (höchstens 8), damit große Gruppen genug Ziele haben.
  - Papierfarbe vom Packtisch statt von der Spielzeugfarbe: Spieler entscheiden selbst (Wunschzettel), und drei Tische verteilen die Wege.
  - Kaputte Spielzeuge mit kleinem Bonus (+5): ein Fehlerfall, der Abwechslung bringt, ohne sich wie Strafe anzufühlen.
  - Fabrikwichtel nur im Client: kein Netzverkehr, keine Kollision, kein Einfluss auf Punkte.
  - Gegenstände bleiben Zeichenketten in `Player.item`: kein neues Spielerfeld, kleine Snapshots.
  - Alle Modelle prozedural, alle Sounds synthetisch; keine neuen Fremd-Assets.
- **Tests:** siehe Abschnitt 8 und `TEST_RESULTS.md`.
  - Angepasst, nicht abgeschwächt: `test_game.py`, `test_world_expansion.py` und `world_network.py` prüfen die neuen Abläufe statt der alten; `clock_boundaries.py` kennt die neuen Zeiten; `ui_isolated.py` nutzt das neue Spielzeugformat. `world_load.py` hat eine Bäckerei-Phase dazubekommen.
  - `browser_smoke.py` ist unverändert; sein Fehlschlag führte zur Korrektur des Fabrik-Panels.
- **GitHub-/Unraid-Status:** Zweig gepusht, Pull Request offen; CI-Ergebnis siehe Pull Request. Unraid unbekannt.
- **Offen:**
  - Spielgefühl mit echten Menschen: Backzeiten, Bestellbonus, Anteil kaputter Spielzeuge, Punkteverhältnis zu den anderen Disziplinen.
  - 100 echte Wichtel in Bäckerei und Fabrik (im Bild bis 12 geprüft, im Lasttest 100 Bots), Hörtest der neuen Sounds.
  - Firefox und Safari.
  - `ui_isolated.py` ist seit rc.8 veraltet (lädt `input.js` nicht) und nicht in der CI.
  - Aus rc.11/rc.12: Schlitten in der freien Phase, Häuser und Dächer, Idle-Varianten.
- **Nächste Aufgaben:** Pull Request prüfen und mergen; eine echte Partie mit Backstube und Werkstatt spielen und die Sternebewertungen beider Disziplinen ansehen; danach Häuser oder Spieltiefe für Baum und Schneeballschlacht.
- **Nachtrag:** Der Nutzer hat PR #9 selbst gemergt (`880ebeb`), der Actions-Lauf 47392271987 auf `main` war grün, und rc.13 läuft auf dem Unraid-Server („Läuft super“).

### 04.12.2026 — rc.14 Lichterbaum & Schneeballkönig

- **Basis:** `main` mit `880ebeb` (rc.13, PR #9, Actions-Lauf 47392271987 grün). Arbeit auf Zweig `rc14-claude`, Pull Request nach `main`. Gemergt wird nur auf ausdrückliche Ansage des Nutzers.
- **Auftrag:** „Ich hab schon gemerged und auf dem Server geupdatet. Läuft super. Mach bitte mit den nächsten Patches weiter.“ Ohne Rückfrage gewählt: der nächste offene P1-Punkt aus Abschnitt 10, Spieltiefe für Baum schmücken und Schneeballschlacht.
- **Implementiert:**
  - Baum: Kugeln nach Farbe weiter draußen (Rot ab 17, Blau ab 25, Gold ab 40 m). Drei gemeinsame Lichterstufen (6 + 2 Kugeln je Wichtel), jede mit Lichterkette am Baum und +15 für alle Helfer der Runde. Danach der Spitzenstern weit draußen: holen, tragen, aufsetzen (+50, Lichterkranz). Die Spitze bleibt bis dahin leer.
  - Schneeballschlacht: Holzwichtel-Zielscheiben rund um den Platz (4 bis 16, +5, golden +15, 9 s Standzeit, Hochklappen und Wegklappen). Dazu der Schneeballkönig mit Krone (ab 30 Punkten, Treffer +15 extra).
  - Tafeln im Aufgabenfeld (jetzt auch in der Schneeballschlacht), Hinweise, Minimap. Drei neue Sounds, drei neue Ehrungen (23). Kompatibilitätsrenderer zeigt alles.
- **Dateien:**
  - Neu: `public/plaza.js`, `tests/test_rc14.py`, `tests/plaza.test.js`, `tests/plaza_network.py`.
  - Geändert: `server.py`, `scripts/make_world.py`, `public/world-layout.json/.js`, `public/engine.js` (Spitzenstern raus aus dem Dorfmodell), `public/babylon-renderer.js`, `public/game.js`, `public/sfx.js`, `public/index.html`, `tests/world_load.py`, `tests/clock_boundaries.py`, `.github/workflows/docker.yml`, `unraid-templates/nordpol-chaos.xml` (nur Beschreibung), `VERSION`, `package.json`, Doku.
  - Keine Datenmigration. `Player.data()` unverändert; neue Snapshot-Felder `treeFest`, `targets`, `snowKing`, neuer Gegenstand `topstar`. Ältere Clients müssen neu laden.
- **Entscheidungen:**
  - Gemeinsame Stufen statt Einzelwertung: Der Baum wird ein Ziel für alle, und wer mitmacht, wird belohnt. Der Bedarf wächst mit der Spielerzahl, damit Stufe 3 auch mit 100 Wichteln etwas Arbeit ist.
  - Bonus nur für Helfer der Runde: Wer nichts bringt, profitiert nicht. Der Bonus läuft über `gain()`, damit der Endspurt ihn verdoppelt wie alle Punkte.
  - Spitzenstern als Wettlauf am Ende: ein klarer Höhepunkt mit Ansage, der auch Nachzügler in der Wertung nach vorne bringen kann. Er fällt zu Boden statt zu verschwinden, damit Umboxen ihn zum Streitobjekt macht.
  - Stern raus aus dem Dorfmodell: Nur so kann die Spitze beim Schmücken leer sein. In allen anderen Phasen sieht der Baum aus wie bisher.
  - Zielscheiben mit Standzeit und neuem Ort: Bewegung statt Camping, und auch wer niemanden trifft, sammelt Punkte. Golden selten und weiter verteilt.
  - Schneeballkönig erst ab 30 Punkten und nur mit echtem Vorsprung: kein Flackern der Krone. Ein Kopfgeld auf den Führenden hält die Runde offen.
  - Alle Modelle prozedural, alle Sounds synthetisch; keine neuen Fremd-Assets.
- **Tests:** siehe Abschnitt 8 und `TEST_RESULTS.md`. `world_load.py` hat eine Schneeballschlacht-Phase dazubekommen, `clock_boundaries.py` kennt die Standzeiten. Kein bestehender Test wurde abgeschwächt.
- **GitHub-/Unraid-Status:** Zweig gepusht, Pull Request offen; CI-Ergebnis siehe Pull Request. Unraid unbekannt.
- **Offen:**
  - Spielgefühl mit echten Menschen: Ist Stufe 3 in gut 4 Minuten erreichbar? Wie verhalten sich Stufenbonus, Sternpunkte, Zielscheiben- und Königspunkte zu den anderen Disziplinen?
  - 100 echte Wichtel in der Schneeballschlacht (im Bild bis 9, im Lasttest 100 Bots), Hörtest der neuen Sounds.
  - Firefox und Safari.
  - Aus früheren Ständen: `ui_isolated.py` veraltet, Schlitten in der freien Phase, Häuser und Dächer, Idle-Varianten.
- **Nächste Aufgaben:** Pull Request prüfen und mergen; eine echte Partie mit Baum und Schneeballschlacht spielen und die Sternebewertungen ansehen; danach Häuser oder Spieltiefe für Eis-Arena, Schatzsuche oder Rundlauf.
- **Nachtrag:** Der Nutzer hat PR #10 selbst gemergt (`8e1fbc7`), der Actions-Lauf 47403362288 auf `main` war grün, und rc.14 läuft auf dem Unraid-Server („Läuft super“).

### 04.12.2026 — rc.15 Eisbahn, Schatzkarte & Hürdenlauf

- **Basis:** `main` mit `8e1fbc7` (rc.14, PR #10, Actions-Lauf 47403362288 grün). Arbeit auf Zweig `rc15-claude`, Pull Request nach `main`. Gemergt wird nur auf ausdrückliche Ansage des Nutzers.
- **Auftrag:** „Ich hab schon gemerged und auf dem Server geupdatet. Läuft super. Mach bitte mit den nächsten Patches weiter.“ Ohne Rückfrage gewählt: die nächsten offenen P1-Punkte aus Abschnitt 10, Spieltiefe für Eis-Arena, Schatzsuche und Rundlauf.
- **Implementiert:**
  - Eis-Arena: fünf Schneepoller, an denen rutschende Wichtel abprallen. 1 bis 4 leuchtende Kometen gleiten über das Eis (+20 mit E). Sternenkette: Jeder Fang binnen 4 s nach dem letzten bringt +2 je Glied, bis +8.
  - Schatzsuche: 1 bis 5 Schatztruhen an 15 Orten im Dorf, jeder mit eigenem Hinweis. Gestrichelter Suchkreis auf der Minimap, der in 45 s von 16 auf 6 m schrumpft, danach ein Lichtstrahl. Im Kreis „kalt“ bis „heiß“. +40 und eine Meldung für alle.
  - Rundlauf: acht Hürden, eine je Teilstrecke. Sauber drüber +3, zu tief 0,6 s stolpern, die Hürde liegt 2,5 s. Rundenzeiten ab der ersten vollen Runde, eigene Bestzeit und Raumrekord mit Meldung.
  - Tafeln im Aufgabenfeld (jetzt auch auf dem Eis), Hinweise, Minimap. Fünf neue Sounds (38), vier neue Ehrungen (27). Kompatibilitätsrenderer zeigt alles.
  - Behoben: `server.py` las `world-layout.json` mit der Systemkodierung. Unter Windows wurden Umlaute falsch gelesen; im Docker-Image (`LANG=C.UTF-8`) fiel das nicht auf.
- **Dateien:**
  - Neu: `public/parcours.js`, `tests/test_rc15.py`, `tests/parcours.test.js`, `tests/parcours_network.py`.
  - Geändert: `server.py`, `scripts/make_world.py`, `public/world-layout.json/.js`, `public/babylon-renderer.js`, `public/game.js`, `public/sfx.js`, `public/index.html`, `tests/test_rc14.py` (27 Ehrungen), `tests/world_load.py`, `tests/clock_boundaries.py`, `.github/workflows/docker.yml`, `unraid-templates/nordpol-chaos.xml` (nur Beschreibung), `VERSION`, `package.json`, Doku.
  - Keine Datenmigration. `Player.data()` unverändert; neue Snapshot-Felder `comets`, `chests`, `hurdles`, `runRecord`, erweitertes `progress` für Eis und Rundlauf. Ältere Clients müssen neu laden.
- **Entscheidungen:**
  - Kometen statt mehr Sterne: Ein bewegtes Ziel verlangt Rutschen mit Plan und früh bremsen, das nutzt die Eisphysik endlich aus. Die Poller geben Bande und Hindernis zugleich.
  - Kette mit kurzem Fenster: belohnt Tempo und Risiko auf dem Eis, ohne dass einzelne Fänge wertlos werden. Gedeckelt bei +8, damit ein Lauf die Runde nicht allein entscheidet.
  - Truhen mit Hinweis und schrumpfendem Kreis: Die Schatzsuche wird zum Rätsel, das alle gleichzeitig lösen; die Meldung verrät nach jedem Fund den gelösten Hinweis. Der Lichtstrahl nach 45 s verhindert, dass eine Truhe ewig liegen bleibt.
  - Hürden mit Stolpern statt Punktabzug: Fehler kosten Zeit, nicht Punkte. Eine umgestoßene Hürde bleibt kurz liegen und ist dann für alle frei. Das macht dichte Gruppen lustig statt frustrierend.
  - Rundenzeit erst ab der ersten vollen Runde: Der Start liegt nicht an einem Checkpoint, so ist jede gemessene Runde gleich lang und fair.
  - Alle Zahlen in `world-layout.json` über `make_world.py`, alle Modelle prozedural, alle Sounds synthetisch; keine neuen Fremd-Assets.
- **Tests:** siehe Abschnitt 8 und `TEST_RESULTS.md`. `world_load.py` hat Phasen für Eisbahn, Schatzsuche und Hürdenlauf dazubekommen, `clock_boundaries.py` kennt die neuen Fristen. `test_rc14.py` erwartet 27 statt 23 Ehrungen, sonst wurde kein Test geändert oder abgeschwächt.
- **GitHub-/Unraid-Status:** Zweig gepusht, Pull Request offen; CI-Ergebnis siehe Pull Request. Unraid unbekannt.
- **Offen:**
  - Spielgefühl mit echten Menschen: Kettenfenster (4 s), Kometenpunkte, Größe und Tempo des Suchkreises, Hürdenhöhe und Stolperzeit.
  - 100 echte Wichtel auf dem Eis und im Hürdenlauf (im Lasttest 100 Bots), Hörtest der neuen Sounds.
  - Firefox und Safari.
  - Aus früheren Ständen: `ui_isolated.py` veraltet, Schlitten in der freien Phase, Häuser und Dächer, Idle-Varianten, Deckung und Power-ups in der Schneeballschlacht, Quiz-Kategorien.
- **Nächste Aufgaben:** Pull Request prüfen und mergen; eine echte Partie mit Eis, Schatzsuche und Rundlauf spielen und die Sternebewertungen ansehen; danach Häuser und Dächer oder Quiz und Schneemann-Feinschliff.
- **Nachtrag:** Der Nutzer hat PR #11 selbst gemergt (`7134247`), der Actions-Lauf 47426804747 auf `main` war grün, und rc.15 läuft auf dem Unraid-Server („Läuft super“).

### 04.12.2026 — rc.16 Quizshow & Schneeburg

- **Basis:** `main` mit `7134247` (rc.15, PR #11, Actions-Lauf 47426804747 grün). Arbeit auf Zweig `rc16-claude`, Pull Request nach `main`. Gemergt wird nur auf ausdrückliche Ansage des Nutzers.
- **Auftrag:** „Ich hab schon gemerged und auf dem Server geupdatet. Läuft super. Mach bitte mit den nächsten Patches weiter.“ Ohne Rückfrage gewählt: die Punkte aus Abschnitt 10, die dort als nächster Schritt standen, also Tempo-Bonus und Schätzfragen im Quiz und Deckung in der Schneeballschlacht.
- **Implementiert:**
  - Quiz: sechs Fragen je Runde. Tempo-Bonus bis +10 für schnelle richtige Antworten (sinkt in rund 33 s auf 0). Sechste Frage als Schätzfrage: Tipp auf einem 24 m langen Zahlenstrahl hinter A, B und C mit E festlegen. Nach dem Abpfiff bis 25 Punkte je nach Abstand, Volltreffer +10, doppelt. Pfahl mit Stern an der Lösung, Glocke, Meldung mit dem nächsten Tipp.
  - 23 Schätzfragen, davon zwölf über das Dorf mit Antworten aus dem Code. Keine Wiederholung je Partie, bis alle dran waren.
  - Schneeballschlacht: vier Schneeburgen aus je fünf Blöcken. Tiefe Bälle bleiben stecken, vier Treffer bis zum Einsturz, E baut wieder auf (eingestürzt +3), sonst nach 15 s von selbst. Man läuft nicht durch die Mauern.
  - Tafeln, Hinweise, Minimap. Zwei neue Sounds (40), drei neue Ehrungen (30). Kompatibilitätsrenderer zeigt alles.
- **Dateien:**
  - Neu: `public/arena.js`, `tests/test_rc16.py`, `tests/arena.test.js`, `tests/arena_network.py`.
  - Geändert: `server.py`, `scripts/make_world.py`, `public/world-layout.json/.js`, `public/babylon-renderer.js`, `public/game.js`, `public/sfx.js`, `public/index.html`, `tests/test_rc14.py` (30 Ehrungen), `tests/world_load.py`, `tests/clock_boundaries.py`, `tests/test_world_expansion.py`, `tests/sfx_browser.py` und `tests/ui_isolated.py` (nur UTF-8 beim Lesen), `.github/workflows/docker.yml`, `unraid-templates/nordpol-chaos.xml` (nur Beschreibung), `VERSION`, `package.json`, Doku.
  - Keine Datenmigration. `Player.data()` unverändert. Quizfrage mit `age`/`window`, Schätzfrage und ihre Auflösung in `quiz`/`quizReveal`, neues Snapshot-Feld `forts`. Ältere Clients müssen neu laden.
- **Entscheidungen:**
  - Tempo-Bonus statt Punktabzug: Wer schnell ist, gewinnt dazu, wer überlegt, verliert nichts. Gedeckelt bei +10, damit Wissen weiter mehr zählt als Tempo. Die fünf Fragen bekommen dafür je 42 statt 50 s.
  - Schätzfrage auf einem Strahl im Dorf statt Eingabefeld: Alle laufen gleichzeitig los, man sieht, wo die anderen stehen, und kann sich an ihnen orientieren oder bewusst abweichen. Gewertet wird erst nach dem Abpfiff, damit niemand die Lösung aus den Punkten der anderen abliest.
  - Punkte nach Abstand relativ zur Skala: So sind Fragen mit kleinen und großen Zahlen gleich fair. Doppelt, weil es nur eine Schätzfrage je Runde gibt und sie die Runde noch drehen soll.
  - Dorf-Fragen aus dem Code berechnen: Wenn sich das Dorf ändert, stimmt die Antwort trotzdem.
  - Schneeburgen statt Power-ups als erste Erweiterung: Deckung verändert jede Sekunde der Schlacht (Positionen, Wurfwinkel, Angriff aus der Nähe), Power-ups wären ein weiteres Sammelobjekt. Einstürzen und Aufbauen geben Angreifern und Verteidigern etwas zu tun. Blocktreffer bringen keine Punkte, damit niemand nur auf Mauern wirft.
  - Burgen in den vier Diagonalen bei rund 18 m, im Ring der Zielscheiben. `test_rc16.py` prüft Abstand zu Gebäuden, Requisiten, Stationen und Zahlenstrahl. Die Mauern stehen nur in der Schneeballschlacht, andere Disziplinen sind nicht betroffen.
  - Alle Zahlen in `world-layout.json` über `make_world.py`, alle Modelle prozedural, alle Sounds synthetisch; keine neuen Fremd-Assets.
- **Tests:** siehe Abschnitt 8 und `TEST_RESULTS.md`. `world_load.py` hat eine Schätzfrage-Phase und beschädigte Burgen in der Schneeballschlacht dazubekommen, `clock_boundaries.py` kennt die Wiederaufbauzeit. `test_rc14.py` erwartet 30 statt 27 Ehrungen. Drei Tests lesen Dateien jetzt als UTF-8, die Prüfungen sind gleich geblieben. Sonst wurde kein Test geändert oder abgeschwächt.
- **GitHub-/Unraid-Status:** Zweig gepusht, Pull Request offen; CI-Ergebnis siehe Pull Request. Unraid unbekannt. Nachtrag: Der Nutzer hat PR #12 selbst gemergt (`d7e1ba4`), Actions-Lauf 47436134610 auf `main` grün, Image `latest` = rc.16.
- **Offen:**
  - Spielgefühl mit echten Menschen: Höhe und Dauer des Tempo-Bonus, Toleranz und Punkte der Schätzfrage, Trefferzahl und Wiederaufbauzeit der Blöcke.
  - 100 echte Wichtel auf dem Strahl und um die Burgen (im Lasttest 100 Bots), Hörtest der neuen Sounds.
  - Firefox und Safari.
  - Aus früheren Ständen: `ui_isolated.py` veraltet, Schlitten in der freien Phase, Häuser und Dächer, Idle-Varianten, Power-ups in der Schneeballschlacht, Quiz-Kategorien und Bildfragen.
- **Nächste Aufgaben:** Pull Request prüfen und mergen; eine echte Partie mit Quiz und Schneeballschlacht spielen und die Sternebewertungen ansehen; danach Häuser und Dächer, Schneemann-Feinschliff oder Power-ups.

### 04.12.2026 — rc.17 Rodelhang & Fachwerkdorf

- **Basis:** `0a671d3` (rc.16, Zweig `rc16-claude`), inzwischen als PR #12 auf `main` gemergt (`d7e1ba4`, Actions-Lauf 47436134610 grün). Arbeit auf Zweig `rc17-claude`, Pull Request nach `main`. Gemergt wird nur auf ausdrückliche Ansage des Nutzers.
- **Auftrag:** „Ich krieg das ja alleine gemerged. Ich gehe mal davon aus, dass alles gut ist. Ich hab leider nicht so viel Zeit um am PC zu checken. Könntest du die nächsten Patches in ein großes Update packen?“ Ausdrücklich genannt: Schlittenfahren in der freien Zeit mit kleinem Rodelhang, das Dorf schöner (Fachwerk, verschneite Schindeldächer, Schilder, Kränze) und lebendigere Wichtel (Gesichtsausdrücke, Bewegungen im Stehen, richtige Sturz- und Aufstehanimation).
- **Implementiert:**
  - Rodelhang im Innenfeld der Schlittenbahn (3,6 m hoch, 16 m Abfahrt) mit Plateau, Startbogen, Laternen, Stangen und Kufenspuren. Vier Schlittenständer, E nimmt einen Schlitten und stellt ihn zurück. Freies Fahren in Lobby und Vorbereitung mit Gleiten, Hangzug (rund 50 km/h, mit Sprint etwa 55), Verfolgerkamera, Pulverschnee und Hinweis mit km/h. Bergauf nur zu Fuß. Ehrung „Rodel-Rakete“ (31), Sound `sled` (41).
  - Dorf: Fachwerkhäuser auf Steinsockeln mit Fensterläden, Blumenkästen, Plankentür, Kranz und Girlande, verschneite Schindeldächer mit Eiszapfen und Firstwehen, Giebel mit Dachfenster, Schornsteine und hängende Schilder mit Symbolen. Backstube und Fabrik mit Schindeldach, Symbolen am Namensschild und Kränzen am Tor.
  - Wichtel: zehn Gesichtsausdrücke nach Zustand, Atmen und Umsehen im Stehen, sechs Leerlaufaktionen nach drei Sekunden, Sturz in drei Phasen (kippen, liegen mit Nachfedern, über ein Knie aufstehen).
- **Dateien:**
  - Neu: `public/rodel.js`, `public/village.js`, `tests/test_rc17.py`, `tests/rodel.test.js`, `tests/village.test.js`, `tests/rodel_network.py`.
  - Geändert: `server.py`, `scripts/make_world.py`, `public/world-layout.json/.js`, `public/engine.js` (Häuser aus `village.js`, `Mesh.cyl` mit `caps`, Rodelhang in der Welt), `public/avatar.js`, `public/game.js`, `public/motion.js`, `public/babylon-renderer.js`, `public/atmosphere.js`, `public/sfx.js`, `public/index.html`, `tests/avatar.test.js`, `tests/test_rc14.py` und `tests/test_rc16.py` (31 Ehrungen), `tests/world_load.py`, `tests/clock_boundaries.py` (nur Kommentar), `.github/workflows/docker.yml`, `unraid-templates/nordpol-chaos.xml` (nur Beschreibung), `VERSION`, `package.json`, Doku.
  - Keine Datenmigration. `Player.data()` unverändert, neues Snapshot-Feld `sleds`. Ältere Clients müssen neu laden.
- **Entscheidungen:**
  - Alles in einem Update, wie gewünscht. Die drei Teile berühren kaum dieselben Regeln: Schlitten nur in den freien Phasen, Dorf und Wichtel nur im Client.
  - Hang im Innenfeld der Schlittenbahn: Im Dorf ist kein Platz, und auf der Nordwiese passt er zum Rennen. Er liegt zwischen Wurffeld und Ostkurve, nichts davon auf Bahn oder Wurffeld.
  - Positionen bodenbezogen lassen statt echter Höhen: Sonst hätten alle Serverregeln (Sprung, Sitzen, Treffer, Hindernisse) eine Geländehöhe gebraucht. So zeichnen nur Renderer und Kamera den Hang, und nur der Schlitten spürt ihn.
  - Schlittenphysik wie im Rennen (Eingabe mit Haftung), dazu der Hangzug. Bergauf zu Fuß ist gewollt: Hochstapfen und Runtersausen ist der Spaß.
  - E am Ständer hat Vorrang vor Geschenken, damit es dort nicht vom Zufall abhängt. Absteigen geht überall.
  - Fachwerk und Schindeln als prozedurale Geometrie in der statischen Welt, keine Texturen oder fremden Modelle. Das Ecken-Budget blieb, dafür fallen verdeckte Flächen weg.
  - Gesicht als eigenes geteiltes Teil statt eines Kopfes je Ausdruck: 10 statt 60 neue Meshes, eine Instanz je Wichtel mehr.
  - Sturzdauer aus der ersten gesehenen Restzeit: So passt die Animation auch zu längeren Stürzen (Krampus), ohne neues Protokollfeld.
- **Tests:** siehe Abschnitt 8 und `TEST_RESULTS.md`. Neu: `test_rc17.py` (25), `rodel.test.js` (8), `village.test.js` (7), 5 Wichtel-Tests in `avatar.test.js` und `rodel_network.py` (in der CI). `world_load.py` mit 100 Bots auf Schlitten am Hang. `test_rc14.py`/`test_rc16.py` erwarten 31 Ehrungen, `avatar.test.js` 63 geteilte Meshes und 9/10 Teile je Wichtel mit genau einem Gesicht. Sonst wurde kein Test geändert oder abgeschwächt.
- **Durch die neuen Tests gefunden:** Der erste Hang-Entwurf lag mit Rücken und Ecken in der Innenkurve der Bahn und reichte bis an die 50-m-Marke des Wurffelds (die Bahn ist ±6,5 m breit, nicht ±3,25). Der Sturz sprang beim Aufschlag um 0,12 rad zurück. Beides vor dem Commit behoben.
- **GitHub-/Unraid-Status:** Zweig gepusht, Pull Request offen; CI-Ergebnis siehe Pull Request. Unraid unbekannt.
- **Offen:**
  - Spielgefühl mit echten Menschen: Hanggröße, Zug, Haftung und Tempo der Schlitten, ob 4 Ständer reichen (Schlitten sind nicht begrenzt), ob die Leerlaufaktionen zu oft kommen.
  - Hörtest des neuen Sounds, Firefox und Safari, schwächere Grafikkarten mit dem dichteren Dorf.
  - Aus früheren Ständen: `ui_isolated.py` veraltet, Power-ups in der Schneeballschlacht, Quiz-Kategorien und Bildfragen, Innenräume der Kulissenhäuser.
- **Nächste Aufgaben:** Pull Request prüfen und mergen; in einer echten Partie rodeln und das Dorf ansehen; danach Schneemann-Feinschliff, Power-ups oder Innenräume.

### 05.12.2026 — rc.18 Lichterdorf & Party-Gaudi

- **Basis:** `3b76044` (rc.17 auf `main`, Lauf 47463297791 grün). Arbeit auf Zweig `rc18-claude`, Pull Request nach `main`.
- **Auftrag:** „Ich hätte das gerne grafisch anders. Die leuchtenden Fenster bei den Häusern leuchten durch mehrere Wände durch. Kann man das alles nicht schöner machen? Deine anderen Vorschläge sind auch gut. Kannst du so viel wie möglich in ein großes Update mitnehmen und automatisch mergen, sofern alle Tests durchlaufen? Du kannst gerne 10 Stunden durcharbeiten ohne Rückfragen.“ Die „anderen Vorschläge“ waren fünf Pakete: begehbare Räume und schönere Buden, Party-Gaudi, Schneeballschlacht 2.0, Bonus-Ereignisse, Technik.
- **Implementiert:** siehe `CHANGELOG.md`. Kurz:
  - Fensterkorrektur mit Verdeckern, Lichtpfützen, Laternen und Rauch.
  - Wichtelstube und Café, Buden, Wegweiser.
  - Gruppentanz, Doppelsitzer, Glatteis, Kanone.
  - Power-ups, Burg, Korrektur der Zielscheiben.
  - Goldene Minute, Schneesturm, Bescherung.
  - Kompakte Spielerzeilen, Startqualität, `party_load.py`.
- **Dateien:**
  - Neu: `public/rooms.js`, `public/gaudi.js`, `public/snowfight.js`, `public/bonus.js`, `tests/test_rc18.py`, `tests/rc18.test.js`, `tests/gaudi.test.js`, `tests/snowfight.test.js`, `tests/bonus.test.js`, `tests/party_load.py`.
  - Geändert: `server.py`, `scripts/make_world.py`, `public/world-layout.json/.js`, `public/engine.js`, `public/village.js`, `public/market.js`, `public/motion.js`, `public/rodel.js`, `public/atmosphere.js`, `public/babylon-renderer.js`, `public/game.js`, `public/wire.js`, `public/sfx.js`, `public/visuals.js`, `public/style.css`, `public/index.html`.
  - Angepasste Tests (neue Referenzwerte, siehe Abschnitt 8): `tests/festive.test.js`, `tests/market.test.js`, `tests/test_rc12.py`, `tests/test_rc8.py`, `tests/village.test.js`, `tests/world.test.js`. Dazu `tests/load_test.py` (Zwischenspeicher für Spielerzeilen, Prüfung der vollen Liste).
  - Außerdem: `.github/workflows/docker.yml`, `unraid-templates/nordpol-chaos.xml` (nur Beschreibung), `VERSION`, `package.json`, Doku.
  - Keine Datenmigration. Neue Snapshot-Felder, kürzere Spielerzeilen: Ältere Clients müssen neu laden.
- **Entscheidungen:**
  - Verdecker statt eigener Render-Durchgang für die Glow-Ebene: Schwarze Flächen im selben Mesh bestehen den Tiefentest wie die Wände, kosten kaum etwas und brauchen keine zweite Szene.
  - Räume nur in den beiden Lodges am Dorfplatz: Dort ist Platz für eine Tür, und sie liegen mitten im Geschehen. Die übrigen vier Häuser bleiben Kulisse.
  - Bonus-Ereignisse höchstens eines pro Disziplin und immer vor dem Schlussspurt, damit sich nichts stapelt. Kein Ereignis im Quiz, keine Goldene Minute im Schlittenrennen, weil dort die Platzierung zählt.
  - Geschenke der Bescherung landen entlang der vorhandenen Flugbahn des Weihnachtsmanns aus rc.11. Der Server rechnet mit denselben Zahlen (`layout.bonus.flight`), `bonus.test.js` prüft die Übereinstimmung mit `santa.js`.
  - Kompakte Spielerzeilen mit `0` statt `null` (1 statt 4 Byte) und voller Liste alle 3 s, damit verlorene Nachrichten sich von selbst heilen.
  - Zielscheiben: Jede klappt weiter pünktlich zu ihrer Frist weg (`test_rc14.py`). Ist schon die Hälfte weg, taucht stattdessen die nächste wartende sofort auf.
- **Tests:** siehe Abschnitt 8 und `TEST_RESULTS.md`.
- **Startzeit des Gastes in der CI:** rc.17 lag bei 26,1 von 30 s.
  - Lokal ist die zweite Seite mit Software-Grafik der Hauptgrund. Die Startqualität im Renderer brachte nur Rauschen.
  - Die Grenze bleibt 30 s. Liegt der Image-Test darüber, wird nicht gemergt.
- **GitHub-/Unraid-Status:** PR #15 grün und von Claude gemergt (`5977fbb`). Im Image-Test startete der Gast nach 19,2 s.
  - Der Lauf 47514445192 auf `main` brach ab: `test_rc11.TreeToss.test_landing_scores_once_through_gain` hängt vom Uhrwert ab.
    - Der Test fragte bei `t + 20.8` ab, der Server rechnet `(t + 20) + 0.8`.
    - Lokal schlug er bei 2 von 15.000 Uhrwerten fehl.
  - Korrektur auf Zweig `rc18-fix-toss-clock`: Der Test fragt die Landezeit des Servers ab. Ein neuer Test fährt die beiden gefundenen Uhrwerte ab.
  - Der erste Lauf dieses PRs brach im Browser-Test ab: Die Spielerliste der eigenen Auswahl wartete nur 5 s (Playwright-Voreinstellung) auf die Serverantwort.
    - Fünf Gastgeber-Steuerungen warten jetzt wie alle anderen Serverantworten 20 s (`ROUNDTRIP`), abgesichert in `test_ci.py`.
    - Mit Software-Grafik zeichnet rc.18 rund 30 % langsamer als rc.17. Kandidaten zum Sparen auf „niedrig“: Lichtpfützen, Raumdeko.
  - Der Nutzer hat PR #16 gemergt (`0cd49f5`). Der Lauf 47519960943 auf `main` brach im Image-Test beim Winken des Gastgebers ab.
    - Ursache: Der Krampus (erstmals 70–130 s nach Raumstart) fing den Gastgeber. Umgeworfen ist Winken gesperrt, der eine Tastendruck ging verloren.
    - Mit Dauer-Krampus lokal nachgestellt: 1 von 3 Läufen scheiterte mit genau diesem Fehler.
    - Korrektur auf Zweig `rc18-fix-smoke-waits`: Beide Testspieler schalten den Krampus mit ihrem eigenen Schalter ab (`chaosScareOff`). Der Test prüft, dass der Schalter angehakt ist und der Krampus den Gastgeber nie jagt.
    - Dazu warten die übrigen Eingabe-Prüfungen bis zu 20 s statt fest 5 s.
  - Der Nutzer hat PR #17 gemergt (`8186db4`). Der Lauf 47525284685 auf `main` brach im Image-Test beim Öffnen der Gast-Seite ab: `Page.goto` wartete 30 s auf „load“.
    - Ursache: „load“ kommt erst nach dem Renderer, weil `game.js` die Szene beim Laden des Moduls baut. Das Öffnen war damit eine zweite, von außen gemessene 30-s-Grenze.
    - Korrektur auf Zweig `rc18-fix-page-open`: `open_page()` wartet bis zu 120 s wie die Renderer-Erkennung. Die Grenze bleibt 30 s in der Seite, abgesichert in `test_ci.py`.
  - Unraid unbekannt.
- **Offen:**
  - Spielgefühl mit echten Menschen: Bonus-Ereignisse, Power-ups, Burg, Kanone, Glatteis.
  - Hörtest der zehn neuen Sounds. Schwächere Grafikkarten mit Rauch und Lichtpfützen. Firefox und Safari.
  - Aus früheren Ständen: `ui_isolated.py` veraltet, Quiz-Kategorien und Bildfragen, Innenräume der übrigen Häuser.
- **Nächste Aufgaben:** Nach dem Merge Unraid aktualisieren und eine echte Partie spielen. Danach Innenräume, Asset-Pipeline, Handgesten oder Interest Management.

### Vorlage für den nächsten Eintrag

```text
Datum / Version / Basis-Commit oder Archiv:
Implementiert:
Geänderte Dateien / Datenmigration:
Entscheidungen und Begründung:
Regressionstests / tatsächliche Befehle und Ergebnisse:
Lasttests (Dauer, Anzahl echter oder simulierter Clients, Messwerte):
Echte Browser-/Grafik-/Audioprüfung:
GitHub-/Unraid-Status (bestätigt oder unbekannt):
Offene Fehler, Einschränkungen, nicht geprüfte Annahmen:
Update-ZIP / vollständiges ZIP / SHA-256 / Vorgängerstand:
Nächste priorisierte Aufgaben:
```
