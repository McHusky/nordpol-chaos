# Nordpol Chaos

**Version 1.0.0-rc.18** – Release-Kandidat der Weihnachtsolympiade, selbst hostbares 3D-Multiplayer-Browsergame. Eigenständiges Design mit prozeduralen Modellen, ohne Original-Assets des Steam-Spiels.

Ein verschneites Dorf mit Nordwiese und Weihnachtsmann, 4.608 zufällige Wichtel-Kombinationen, elf Disziplinen, freies Chaos und eine Gesamtwertung mit Siegerehrung auf dem Podest. Einladungslink statt Installation oder Accounts. Desktop-Browser, Tastatur und Maus. Bis zu 100 Plätze pro Raum; 100 simulierte WebSocket-Verbindungen wurden getestet, nicht 100 echte 3D-Browser über das Internet.

## Schnellstart auf Unraid

**Image:** `ghcr.io/mchusky/nordpol-chaos:latest` · Linux/amd64 · Port `8080/tcp`.

- Bestehende Installation: Dateien auf GitHub übernehmen, Actions abwarten, Unraid **Check for Updates** / **Update**. Kein neues Template und keine neue Portfreigabe erforderlich.
- Neue Installation: [Unraid-Setup](UNRAID_SETUP_DE.md), [XML-Template](unraid-templates/nordpol-chaos.xml).
- [Update auf rc.18](UPDATE_1.0_DE.md) · [Testprotokoll](TEST_RESULTS.md) · [Changelog](CHANGELOG.md)

Wichtig: Ein Neustart beendet laufende Partien. Automatische Container-Updates während der Veranstaltung deaktivieren. Dieses Paket erstellt keinen GitHub-Commit oder externen Build selbst.

## Spielablauf

Der Gastgeber erstellt einen Raum und teilt den Link. Gäste geben nur ihren Namen ein. Der Server weist beim Beitritt eine zufällige Kombination aus 16 Mantelfarben, 8 Kopfbedeckungen, 6 Hauttönen und 6 Kleidungsstilen zu. Innerhalb eines Raums sind die Kombinationen eindeutig; Reconnect und neue Partien im selben Raum behalten das Outfit. Vor dem Start kann man das Dorf erkunden, Geschenke aufnehmen, ablegen und werfen, sich mit Schneebällen bewerfen und Emotes benutzen.

| Dauer | Runden | Aktive Spielzeit |
|---|---:|---:|
| 30 Minuten | 6 | 30 min |
| 1 Stunde | 12 | 60 min |
| 2 Stunden | 24 | 120 min |
| 4 Stunden | 48 | 240 min |

Pro Runde: 30 s Vorbereitung, 250 s Wettbewerb, 20 s Auswertung. Lobbyzeit und vom Gastgeber ausgelöste Pausen zählen nicht mit. Die Serveruhr ist maßgeblich; die gewählte Spielzeit ist die aktive Spieldauer. Keine Eliminierung. In jeder Runde erhalten Teilnehmer mit positiven Disziplinpunkten nach Platzierung 100–1000 Gesamtpunkte. Gleichstände erhalten gleiche Punkte. Gesamtwertung nach allen Runden, bei Gleichstand geteilter Sieg.

### Rundenplan

- **Klassisch + Abwechslung:** Die ersten sechs Runden sind Baum schmücken, Rentierschlitten-Rennen, Geschenkefabrik, Schneeballschlacht, Tannenbaum-Weitwurf und Plätzchen backen (seit rc.11). Bei längerer Partie folgen die übrigen fünf in zufälliger Reihenfolge und anschließend gemischte Elfer-Zyklen ohne direkte Wiederholung am Zykluswechsel.
- **Zufallsauswahl:** zufällige Reihenfolge aus allen elf Disziplinen; 30 Minuten enthalten sechs davon. Ab einer Stunde kommen alle elf vor.
- **Eigene Auswahl:** Gastgeber aktiviert mindestens eine Disziplin. Die Auswahl wird in der Reihenfolge der Checkliste wiederholt, bis die Partiezeit erreicht ist. Gut für gezielte Einzeltests.

In längeren Partien kommen zusätzlich Turbo (25 % höhere Bewegungsgeschwindigkeit) und Mondschwerkraft (höhere, längere Sprünge) vor. Tag, Dämmerung und Nacht wechseln nach Runden. Lichtstimmungen und Nordlichter benötigen Babylon.js.

## Erweiterte Welt (rc.3)

Die begehbare Karte umfasst 136 × 106 Spieleinheiten (ca. 2,5-mal die alte Fläche), seit rc.11 mit der Nordwiese 136 × 171. Bäckerei und Geschenkefabrik sind begehbare Innenräume. Andere Häuser sind weiterhin Kulisse und nicht betretbar. Wände, Möbel, Fließbänder, Bäume und Zäune haben gemeinsame Kollisionsdaten auf Client und Server; niedrige Hindernisse blockieren auch beim Springen. In der Fabrik bewegen sich die Spielzeuge serverseitig auf zwei Fließbändern. Die vier NPC-Wichtel an den Bändern legen Spielzeug auf und fangen es am Ende auf (seit rc.13); sie sind Dekoration, keine KI-Mitspieler, und blockieren niemanden. Die Babylon-Dächer werden beim Betreten ausgeblendet; der Kompatibilitätsrenderer nutzt offene Dächer. Die Modelle sind weiterhin prozeduraler Low-Poly-Stil.

## Disziplinen

| Spiel | Ablauf | Disziplinpunkte |
|---|---|---|
| Baum schmücken | 40–120 zufällig verteilte Kugeln sammeln und einzeln zum Baum tragen. Seltene Kugeln liegen weiter draußen (Rot ab 17 m, Blau ab 25 m, Gold ab 40 m); eingesammelte Kugeln erscheinen anderswo erneut. Gemeinsam drei Lichterstufen freischalten, danach den Spitzenstern holen und aufsetzen. | Rot 10, Blau 20, Gold 35; je Lichterstufe +15 für alle Helfer; Spitzenstern 50 |
| Plätzchen backen | Butter- oder Lebkuchenteig holen, Stern, Herz oder Tanne ausstechen (0,6 s), Blech in einen der drei Öfen schieben (höchstens zwei eigene Bleche). Ab 4 s hell, ab 6,5 s goldbraun, ab 11 s verbrannt: rechtzeitig herausnehmen. Mit Zuckerguss oder Streuseln verzieren (0,6 s) und abgeben. Offene Bestellungen bringen Extrapunkte (seit rc.13). | Goldbraun 15, hell 8, verbrannt 3, verziert +5; erfüllte Bestellung +20 (hell +10) |
| Geschenkefabrik | Spielzeug (Teddy, Eisenbahn, Roboter, Rakete) vom bewegten Fließband greifen. Kaputtes Spielzeug erst an der Werkbank reparieren (1,5 s). Am roten, grünen oder blauen Packtisch verpacken (1,5 s) und in die Zone der Papierfarbe bringen. Wünsche vom Wunschzettel bringen Extrapunkte (seit rc.13). | 25 je Lieferung, Reparatur +5, erfüllter Wunsch +15 |
| Schneeballschlacht | Andere Wichtel und hochklappende Holzwichtel-Zielscheiben treffen. Wer vorne liegt, trägt die Krone des Schneeballkönigs. Vier Schneeburgen geben Deckung: Bälle unterhalb der Blockhöhe bleiben stecken, nach vier Treffern stürzt ein Block ein. E daneben baut ihn wieder auf (seit rc.16). Power-ups im Schnee: Riesenschneeball, Dreifachwurf, Schutzmütze; mit Teams „König der Burg“ vor dem Baum (seit rc.18). | 10 je Treffer, König 25; Zielscheibe 5, golden 15; eingestürzten Block aufbauen 3; Riesenschneeball +5; Burg 3 je Sekunde |
| Schneemann bauen | Im Tiefschnee abseits von Platz, Wegen und Eis mit E eine Kugel anfangen (am Schneehaufen eine größere) und rollen, damit sie wächst; große Kugeln machen langsamer. Ab Ø 1,40 m als Fuß abstellen, darauf zwei kleinere Kugeln setzen (je mindestens 20 cm kleiner). Bei Herrn Frost Deko holen: Nase, Hut, Schal. Mehrere Wichtel können an einem Schneemann bauen (seit rc.12). | Erst für den fertigen Schneemann: 40 × Radius³ je eigener Kugel + 15, Riesenschneemann (Fuß ab Ø 1,90 m) +10, Deko 5 je Teil |
| Eis-Arena | Goldene Sterne sammeln und gleitende Kometen fangen (E). Fänge binnen 4 s bilden eine Kette mit Extrapunkten. Auf dem Eis rutscht man, an fünf Schneepollern prallt man ab (seit rc.15). | Stern 5, Komet 20; je Kettenglied +2, bis +8 |
| Nordpol-Rundlauf | Acht Checkpoints in Reihenfolge durchlaufen, sie zählen automatisch. Auf jeder Teilstrecke steht eine Hürde: mit der Leertaste sauber drüberspringen, sonst stolpert man kurz und die Hürde kippt um. Ab der ersten vollen Runde werden Rundenzeiten gemessen, die schnellste ist Raumrekord (seit rc.15). | 5 je Checkpoint, 20 zusätzlich je Runde, sauberer Sprung +3 |
| Sternenschatzsuche | Sterne im ganzen Dorf finden und mit E einsammeln. Dazu Schatztruhen: Hinweis lesen, im schrumpfenden Kreis auf der Minimap suchen, nach 45 s zeigt ein Lichtstrahl die Truhe (seit rc.15). | 10 je Stern, 40 je Schatztruhe |
| Rentierschlitten-Rennen | Auf der Nordwiese aus der Startaufstellung nach Countdown 8 Runden fahren (W Gas, A/D lenken, Shift schneller). Die 16 Tore zählen nur der Reihe nach. Tiefschnee neben der Bahn bremst, goldene Turbo-Felder beschleunigen. | 5 je Tor, 20 zusätzlich je Runde, Zielbonus 60/50/40/30/25/20, danach 15 |
| Tannenbaum-Weitwurf | Tanne am Stapel holen (E), F oder Maustaste halten und bei voller Kraft loslassen; mit Anlauf etwas weiter. Gemessen ab der roten Linie, Übertreten und Würfe ins Aus zählen nicht. | 1 je Meter, jeder gültige Wurf zählt |
| Weihnachtsquiz | Auf Antwortfeld A, B oder C gehen und E drücken. Fünf Fragen je Runde aus einem Pool von 113, innerhalb einer Partie ohne Wiederholung, Antworten in gemischter Reihenfolge. Nach jeder Frage wird die Lösung eingeblendet. Schnelle richtige Antworten bringen einen Tempo-Bonus. Als sechste Frage folgt eine Schätzfrage: auf den Zahlenstrahl hinter den Antwortfeldern stellen und mit E den Tipp festlegen (seit rc.16). | 20 je richtiger Antwort, Tempo-Bonus bis +10; Schätzfrage bis 25, Volltreffer +10, zählt doppelt |

Alle Punktentscheidungen und Objektinteraktionen werden serverseitig geprüft. Die Eis-Arena ist ein Sammelspiel auf einer rutschigen Eisfläche mit Abprallen an den Pollern, keine vollständige Eislaufphysik. Der Rundlauf ist ein Laufparcours im Dorf; das Schlittenrennen findet auf der Nordwiese statt. Die Spiele sind bewusst unkomplizierte, gemeinsame Wettbewerbe, keine separaten Level. Ab rc.9 zählt jede Runde zusätzlich für ein Team (siehe unten). In den letzten 30 Sekunden jeder Disziplin gibt es doppelte Punkte.

## Steuerung

| Aktion | Taste |
|---|---|
| Laufen | WASD / Pfeiltasten |
| Sprinten | Shift |
| Springen | Leertaste (über und auf Bänke; mit Lebkuchen auch über Zäune) |
| Interagieren / aufheben / abgeben | E (auch Marktstände, goldene Glöckchen und Schlittenständer) |
| Werfen | F oder Mausklick (Tannenbaum-Weitwurf: gedrückt halten, dann loslassen) |
| Boxen (Lobby und Vorbereitung) | Q |
| Schubsen | Rechtsklick |
| Überraschungsgeschenk öffnen | H (mit Geschenk in der Hand) |
| Partyhupe | J |
| Gegenstand ablegen | R |
| Kamera drehen | Klick ins Bild oder V: Mausfang; Esc/V: Freigabe; ohne Mausfang mit gedrückter linker oder mittlerer Maustaste ziehen |
| Kamera zoomen | Mausrad |
| Emotes | B (Menü) oder 1–9 (Schnellwahl) |
| Spielzeug aufnehmen / verwerfen | G / X |
| Auf Bank setzen / aufstehen | C (auch Bewegung oder Sprung steht auf) |
| Spielerliste | P |
| Sprachchat (nach Freigabe) | T gedrückt halten |
| Raumchat | Enter |

In Lobby und Vorbereitung gibt es synchronisierte, frei liegende Geschenke sowie die Geschenkekiste. Aufheben mit E, werfen mit F, ablegen mit R. Geschenke können nach dem Wurf wieder aufgesammelt werden, sofern Platz und Position gültig sind. Während Disziplinen bleiben Aufgabenobjekte an die Regeln gebunden. Die Ton-Taste schaltet Wind, Musik, Spielsignale und Waffensounds unabhängig vom Sprachchat an/aus; die Musiklautstärke hat einen eigenen Regler (🎵). Beim erstmaligen Raumbeitritt wird der Ton nach Möglichkeit per Benutzerinteraktion aktiviert; die persönliche Einstellung wird gespeichert. Grafikqualität (Niedrig/Mittel/Hoch), FPS und Ping sind im Spiel sichtbar. Die Steuerungshilfe unten links klappt nach 75 Sekunden ein; „Steuerung zeigen“ holt sie zurück, die Wahl wird gespeichert.

## Lichterdorf & Party-Gaudi (rc.18)

- **Licht:** Fenster leuchten nicht mehr durch Wände. Ihr Licht fällt weich auf Wand und Schnee. Neue Fenster mit Vorhängen und verschneitem Sims, Laternen mit Eisengestell, Sprossenfenster an Backstube und Fabrik, Rauch aus den Schornsteinen.
- **Begehbare Räume:** die Wichtelstube mit Kamin, Bänken und Lebkuchentisch und das Café Zuckerstern mit Theke (Kakao), Lampen und Tischen. Das Dach blendet drinnen aus.
- **Marktbuden und Wegweiser:** Holzbuden mit verschneitem Satteldach, Lichterkette und Schild auf dem First. Vier Wegweiser mit lesbarer Schrift.
- **Party-Gaudi** in Lobby und Vorbereitung:
  - Gruppentanz: Dasselbe Emote in der Nähe tanzt im Takt mit, ab drei Wichteln gibt es Konfetti.
  - Doppelsitzer: [ E ] hinter einem rodelnden Wichtel aufspringen.
  - Glatteis auf den Wegen: Wer rennt, kann ausrutschen.
  - Schneeballkanone auf dem Dorfplatz: [ E ] feuert sieben Bälle.
- **Schneeballschlacht 2.0:** Power-ups im Schnee:
  - Riesenschneeball: 2 Würfe, schiebt stärker, +5.
  - Dreifachwurf: 5 Würfe.
  - Schutzmütze: fängt 2 Treffer ab.
  - Mit Teams „König der Burg“: Das Team mit den meisten Wichteln im Ring bekommt 3 Punkte pro Sekunde und Wichtel.
- **Bonus-Ereignisse** in 70 % der Disziplinen, nie im Quiz:
  - Goldene Minute: 60 s doppelte Punkte.
  - Schneesturm: Wind treibt die Bälle ab.
  - Bescherung: Der Weihnachtsmann wirft 8 bis 16 Geschenke ab, +4 bzw. golden +10.
- **Technik:** Snapshots sind rund 20 % kleiner, weil Name und Aussehen nur bei Änderungen mitgehen. Ein neuer Lasttest spielt eine ganze Partie mit 100 Clients durch alle elf Disziplinen.

## Rodelhang & Fachwerkdorf (rc.17)

- **Rodelhang:** Im Innenfeld der Schlittenbahn, östlich vom Wurffeld, steht ein 3,6 m hoher Hang mit 16 m Abfahrt, Startbogen, Laternen und Stangen.
- **Freie Schlitten:** In Lobby und Vorbereitung an einem der vier Schlittenständer E drücken (oben am Hang, unten daneben, am Nordende der Dorfstraße, auf dem Dorfplatz). WASD lenkt, Shift macht schneller, E stellt den Schlitten zurück. Am Hang zieht die Neigung nach unten (rund 50 km/h, mit Sprint etwa 55), bergauf geht es zu Fuß. Ein Wettbewerb, Umboxen oder Hinsetzen beendet die Fahrt.
- **Fachwerkdorf:** Die Häuser haben Fachwerk auf Steinsockeln, Fensterläden, Blumenkästen, Türkränze und Girlanden. Darüber verschneite Schindeldächer mit Eiszapfen und hängende Schilder, die zeigen, was drin ist. Backstube und Fabrik haben Schindeldächer, Symbole am Namensschild und Kränze am Tor.
- **Lebendigere Wichtel:** zehn Gesichtsausdrücke, die dem Geschehen folgen, und Bewegungen im Stehen (atmen, umsehen, strecken, Hände reiben, tippen, kratzen, gähnen). Wer umgeboxt wird, fällt mit rudernden Armen nach hinten, bleibt kurz liegen und stemmt sich über ein Knie wieder hoch.
- **Ehrung:** „Rodel-Rakete“ für die höchste Schlittengeschwindigkeit, zusammen jetzt 31.

## Quizshow & Schneeburg (rc.16)

- **Sechs Quizfragen:** fünf mit A, B und C, danach eine Schätzfrage.
- **Tempo-Bonus:** Eine richtige Antwort bringt 20 Punkte und bis +10 für Schnelligkeit. Der Bonus sinkt etwa alle 3,3 s um einen Punkt und endet nach rund 33 s.
- **Schätzfrage:** Auf dem 24 m langen Zahlenstrahl hinter den Antwortfeldern an die Stelle des eigenen Tipps stellen und E drücken. Nach dem Abpfiff bis 25 Punkte je nach Abstand, Volltreffer +10, alles doppelt. Ein goldener Pfahl mit Stern zeigt die Lösung. 23 Fragen, zwölf davon über das Nordpol-Dorf selbst.
- **Schneeburgen:** Vier Burgen aus je fünf Schneeblöcken (1,05 m hoch). Tiefe Bälle bleiben stecken, nach vier Treffern stürzt ein Block ein und steht nach 15 s wieder. E neben einem beschädigten Block baut ihn auf, ein eingestürzter bringt +3. Man läuft nicht durch die Mauern.
- **Ehrungen:** drei neue Kategorien (Burgbaumeister, Blitzmerker, Schätzkönig), zusammen jetzt 30.

## Eisbahn, Schatzkarte & Hürdenlauf (rc.15)

- **Kometen:** Auf der Eisbahn gleiten leuchtende Kometen umher (einer, dazu einer je 10 Wichtel, höchstens 4). Wer nah genug ist, fängt sie mit E: +20.
- **Sternenkette:** Jeder Fang binnen 4 s nach dem letzten bringt +2 je Glied, bis +8.
- **Schneepoller:** Fünf Poller auf dem Eis, an denen rutschende Wichtel abprallen.
- **Schatztruhen:** An 15 Orten im Dorf, jeder mit einem eigenen Hinweis. Der Suchkreis auf der Minimap schrumpft in 45 s von 16 auf 6 m, danach zeigt ein Lichtstrahl die Truhe. Im Kreis verrät der Hinweis „kalt“ bis „heiß“. Öffnen bringt +40.
- **Hürden:** Acht Hürden im Rundlauf. Sauber drüber +3, zu tief: 0,6 s stolpern, die Hürde kippt um und steht nach 2,5 s wieder.
- **Rundenzeiten:** Eigene Bestzeit und Raumrekord mit Meldung.
- **Ehrungen:** vier neue Kategorien (Kometenfänger, Schatzjäger, Schnellste Laufrunde, Hürdenkönig), zusammen jetzt 27.

## Lichterbaum & Schneeballkönig (rc.14)

- **Lichterstufen:** Alle Kugeln am Baum zählen gemeinsam. Jede der drei Stufen hängt eine neue Lichterkette an den Baum und bringt allen Helfern der Runde +15.
- **Spitzenstern:** Die Spitze bleibt beim Schmücken leer. Nach Stufe 3 liegt der Stern irgendwo weit draußen. Wer ihn zum Baum bringt und aufsetzt, bekommt +50.
- **Weitere Wege:** Blaue Kugeln liegen ab 25 m, goldene ab 40 m vom Baum.
- **Zielscheiben:** Holzwichtel klappen rund um den Platz hoch (+5, golden +15), stehen 9 s und tauchen nach einem Treffer anderswo wieder auf.
- **Schneeballkönig:** Der Beste mit mindestens 30 Punkten trägt eine Krone. Ein Treffer auf ihn bringt 25 statt 10 Punkte.
- **Ehrungen:** drei neue Kategorien (Spitzenstern-Bringer, Zielscheiben-Ass, Königsjäger), zusammen jetzt 23.

## Backstube & Werkstatt (rc.13)

- **Backstube:** zwölf Stationen statt drei. Teig holen, ausstechen, backen lassen, verzieren, abgeben. Die Öfen backen ohne Aufsicht weiter, das HUD zeigt die eigenen Bleche mit Restzeit, und ein Ton meldet „goldbraun“. Wer zu lange wartet, bekommt verbrannte Plätzchen (Rauch aus dem Ofen).
- **Bestellungen:** 3 bis 8 offene Bestellungen, je nach Spielerzahl, nie zwei gleiche. Teig, Form und Verzierung müssen genau stimmen. Die Hinweise führen Schritt für Schritt durch das Rezept der ältesten offenen Bestellung.
- **Werkstatt:** vier Spielzeugarten, kaputtes Spielzeug (raucht, wackelt) für die zwei Werkbänke, drei Packtische mit eigener Papierfarbe und ein Wunschzettel mit Extrapunkten.
- **NPC-Wichtel** an den Fließbändern legen Spielzeug auf und fangen ab, was durchläuft.
- **Ehrungen:** drei neue Kategorien (Meisterbäckerei, Wunscherfüller, Reparatur-Genie), zusammen jetzt 20.

## Siegerehrung und Schneemann (rc.12)

- **Siegerehrung:** Nach der letzten Runde (oder wenn der Gastgeber beendet) versammeln sich alle am Weihnachtsbaum. Die Plätze 1–3 stehen auf dem Podest südlich des Baums, alle anderen davor, die Besten vorne. In 26 Sekunden werden Platz 3, 2 und 1 mit Fanfare und Pokal geehrt, danach Teamsieg und besondere Leistungen; ab dem Sieg gibt es Feuerwerk. Eine Kamerafahrt begleitet das, Maus bewegen oder laufen gibt die Kamera frei. „Gesamtwertung zeigen“ überspringt die Ehrung; der Gastgeber kann über „Neue Partie vorbereiten“ sofort neu starten.
- **Ehrungen:** Der Server zählt mit, wer am weitesten geworfen, am schnellsten gefahren, am meisten getroffen, gebacken, verpackt, gebaut oder getrötet hat (17 Kategorien). Die Besten stehen im Finale mit Symbol in der Gesamtwertung und im Export.
- **Sternebewertung:** Im Finale kann jeder jede gespielte Disziplin mit 1–5 Sternen bewerten. Durchschnitt und Stimmen sind für alle sichtbar und stehen im Ergebnisexport.
- **Schneemann bauen** neu: Kugeln rollen, stapeln und schmücken statt Schnee tragen (siehe Tabelle oben).

## Nordwiese und Weihnachtsmann (rc.11)

- **Nordwiese:** Hinter dem Dorf führt ein Torbogen auf eine große verschneite Wiese mit ovaler Schlittenbahn (268 m, 16 Lichtertore, Turbo-Felder, Schneewall) und einem Wurfplatz mit Weitenmarken im Innenfeld. Die Minimap zeigt dort eine eigene Karte.
- **Weihnachtsmann:** steht mit Schlitten, fünf Rentieren und Rudolph am Eingang der Wiese. In Lobby und Vorbereitung gibt er mit E ein Geschenk (alle 45 s pro Wichtel). Kurz vor jedem Geschenkeregen fliegt er mit dem Schlitten über den Dorfplatz. Beim Rennen schwenkt er die Startflagge, beim Weitwurf ist er Schiedsrichter.
- **Rentierschlitten-Rennen** und **Tannenbaum-Weitwurf** als neue Disziplinen (siehe Tabelle oben), mit Countdown, Platzierung, Kraftanzeige und Weitenschildern.

## Look & Feel (rc.10)

![Das Dorf zur blauen Stunde](preview/rc10-village.jpg)

- **Oberfläche:** eigene runde Schriften (Fredoka, Nunito; SIL Open Font License, lokal ausgeliefert), Glas-Panels mit einheitlichem Stil, goldene Hauptknöpfe, Tastenkappen, Medaillen in der Gesamtwertung, Namensschilder als Pillen. Die Steuerungshilfe klappt nach der ersten Minute ein. Das Gastgeber-Panel schneidet keine Optionen mehr ab.
- **Licht:** Farbkorrektur mit neutralem Tone-Mapping, kräftige „blaue Stunde“ statt Pastell, farbig leuchtende Lichterketten, warme Lichtkegel unter Laternen und am Baum, Lichthöfe (vorher unsichtbar), weiches Nordlicht.
- **Welt:** Kopfsteinpflaster auf dem Dorfplatz, neuer Weihnachtsbaum mit Schneespitzen, Goldband, bunten Kugeln und facettiertem Stern, runde Schneeflocken.
- **Wichtel:** runde Hosen und Stiefel, Fellsaum und Kragen, Haare und Augenbrauen, runder Umhang und Schürze. Weiterhin zufällig vom Server vergeben.
- Spielregeln, Netzwerkprotokoll und Deployment sind unverändert.

## Teamgeist (rc.9)

- **Teams:** Der Gastgeber stellt in der Lobby unter **Teams** ein: Automatisch (Standard), Aus, 2 oder 4 Teams.
  - Automatisch heißt: ab 4 Wichteln zwei Teams, ab 12 Wichteln vier Teams.
  - Die Teams heißen Rote Zipfel, Grüne Tannen, Blaue Eiszapfen und Goldene Sterne. Beim Start werden alle gemischt und gleichmäßig verteilt; wer später kommt, landet im kleinsten Team.
  - Jede Runde bekommt jedes Team den Durchschnitt der Rundenpunkte seiner Mitglieder. Große Teams haben also keinen Vorteil.
  - Die Einzelwertung bleibt wie bisher; am Ende gibt es einen Einzelsieger und einen Teamsieger.
  - Teamfarben zeigen sich als Ring unter den Füßen, als Abzeichen am Namen, auf der Minimap und in der Teamleiste über der Gesamtwertung.
  - In der Schneeballschlacht bringen Treffer auf das eigene Team keine Punkte.
- **Streunender Krampus:** In Lobby und Vorbereitung kommt alle paar Minuten der Krampus aus dem Wald und jagt den nächsten Wichtel.
  - Entkommen: Mit Shift sprinten, in die Bäckerei oder Fabrik flüchten oder sich auf eine Bank setzen.
  - Wer erwischt wird, fällt kurz um und lässt fallen, was er trägt. Punkte kostet das nicht.
  - Gemeinsam vertreiben: Mit Schneebällen (F) bewerfen. Je mehr Wichtel im Raum, desto mehr Treffer braucht es. Vertrieben verliert er seinen Geschenkesack.
  - Nach 50 Sekunden oder beim Start einer Disziplin zieht er ab.
  - Wer in der Spielerliste „Krampus-Überraschungen deaktivieren“ anhakt, wird nicht gejagt und nicht privat erschreckt. Der Krampus ist dann unsichtbar und stumm; nur die Statuszeile meldet ihn.
- **Schlussspurt:** In den letzten 30 Sekunden jeder Disziplin zählen alle Punkte doppelt. Ein Banner kündigt das an.
- **Mehr Sterne für mehr Leute:** Eis-Arena und Sternenschatzsuche verteilen bei vielen Spielern mehr Sterne.

## Dorfleben (rc.8)

- **Maus repariert:** Babylon hatte die Mausereignisse geschluckt, deshalb funktionierten Klick zum Mausfang, Klick zum Werfen und Ziehen nicht zuverlässig. Jetzt: Klick ins Bild fängt die Maus, Ziehen mit gedrückter Taste dreht die Kamera auch ohne Mausfang (Fernwartung, gesperrter Mausfang). Einzelne Ausreißer der Mausbewegung werden gefiltert.
- **Fernsteuerung:** Tasten, die Fernwartungsprogramme wie TeamViewer als Sofort-Tipps senden, gelten beim Laufen als gehalten. Das Laufen ruckelt nicht mehr.
- **Boxen:** Treffer zählen dort, wo man den Gegner gesehen hat (Laufzeitausgleich), etwas größere Reichweite, man dreht sich zum Getroffenen. Der eigene Schlag ist sofort sichtbar. Während einer Disziplin erklärt ein Hinweis, warum Q nichts tut.
- **Marktstände:** E am Kakao-Stand macht 12 s schneller, am Lebkuchen-Stand 12 s sprungstärker, am Geschenke-Stand gibt es ein Überraschungsgeschenk. Nur in Lobby und Vorbereitung, 25 s Wartezeit, vom Server geprüft. Waren auf den Theken und Schilder über den Ständen.
- **Springen:** Über Bänke springen und darauf stehen; Zäune nur mit hohem Sprung (Lebkuchen, niedrige Schwerkraft). Wände, Fließbänder und Stände bleiben fest.
- **Goldene Glöckchen:** acht versteckte Glöckchen im Dorf, eines hoch über einer Bank. E läutet sie; wer alle findet, wird angekündigt und trägt ein 🔔 vor dem Namen.
- **Geschenkeregen:** Alle paar Minuten fallen in Lobby und Vorbereitung bis zu zehn Geschenke auf den Dorfplatz.
- **Atmosphäre:** ruhige Dorfmusik in Lobby und Vorbereitung (leiser als die Wettkampfmusik), Atemwölkchen vor den Gesichtern der Wichtel (Grafik Mittel und Hoch).

## Winterzauber (rc.7)

- **Licht und Himmel:** Echtzeitschatten (Mittel und Hoch) von Häusern, Baum, Wichteln und Requisiten. Farbverlauf-Himmel mit Sonnenschein je Tageszeit, Dunst über dem Horizont und neu abgestimmte Tag-, Dämmerungs- und Nachtstimmungen. Fenster, Laternen, Baumstern und Lichterketten leuchten in Dämmerung und Nacht von selbst, mit Lichthöfen und Glow.
- **Schnee:** sanft schattierte Schneedecke mit Verwehungen außerhalb des Zauns, dichterer Schneefall in Schichten mit Windversatz und Fußspuren, die Wichtel im Schnee hinterlassen. Spielfläche und Kollision bleiben unverändert flach.
- **Krampus in 3D:** Mit Babylon steigt bei der privaten Überraschung ein prozedural modellierter Krampus (Fell, Hörner, glühende Augen, Rute, Kette, Glocken) direkt vor der eigenen Kamera aus dem Schnee, brüllt und läuft davon. Dazu ein aufgenommenes Gebrüll, kurzer Kamerawackler (nicht bei reduzierter Bewegung) und eine rote Randblende. Nur die betroffene Person sieht ihn; Opt-out und Tonpräferenz gelten weiter. Kein Einfluss auf Punkte oder Steuerung.
- **Musik:** zwei Wettkampf-Musikstücke, die sich während der Disziplinen abwechseln und überblenden. Eigener Lautstärkeregler (🎵) im Startmenü und im HUD; die Ton-Taste schaltet auch die Musik. In Lobby und Pausen läuft nur die Winter-Ambience.
- **Quiz:** 113 Fragen statt 12, keine Wiederholung innerhalb einer Partie, gemischte Antwortreihenfolge und Lösungseinblendung mit „Richtig/Leider falsch“ nach jeder Frage.

## Quality & Feel (rc.6)

- Direkte Maussteuerung mit Pointer Lock, einstellbarer Sensitivität und optional invertierter Y-Achse; erster Klick erfasst die Maus und schießt nicht. Kameraabstand per Mausrad, automatische Wandvermeidung und sanfte Rückkehr.
- Winterdetails, Schneekanten, Fensterläden, Mond und Sterne, leuchtende Festbeleuchtung, optionale Glow-Effekte (Hoch), weiche Charaktergeometrie und Bodenkontaktschatten. Entfernte Wichtel werden vereinfacht dargestellt. Mehr Schneestaub und Trefferpartikel, verfeinerte Lauf-/Sprint-, Schlag- und Rückstoßposen. Prozedurale Modelle bleiben Grundlage.
- Krampus mit einem eigenen synthetischen Knurr-/Rassel-Effekt und kurzer animierter Einblendung. Ton und persönliche Abschaltung bleiben respektiert; keine Schrecksounds in ausgeblendeten Tabs.
- Direktes Trefferfeedback, Punktanzeige und Rundenbanner; Checkpoints beim Durchlaufen statt nur E, Eis mit spürbarer Trägheit im Eis-Wettbewerb.
- Gzip-Snapshots über ausgehandeltes WebSocket-Subprotokoll. Einmal pro Raum komprimiert, unkomprimierter JSON-Fallback für ältere Clients. Voice und Steuerpakete bleiben getrennt. Im 20-s-Lokaltest mit 99 komprimierten und einem alten Client 69,2 % weniger Snapshot-Nutzdaten als unkomprimiert; kein WAN-Benchmark.

## Bonk & Bounce (rc.5)

- **Waffensounds:** 15 original im Browser synthetisierte Soundeffekte für Schneebälle, Minigun, Geschenkewerfer, Blaster, Treffer, Geschenkexplosionen und weitere Aktionen. Die Position eines serverseitig bestätigten Ereignisses steuert Lautstärke und Stereo-Pan; ab 36 Spieleinheiten verstummen entfernte Effekte. Keine Audioaufnahmen, Asset-Downloads oder neuen Ports. Der Server verteilt kurze Ereignisse statt Audiodaten. Die Wiedergabe ist auf 24 gleichzeitige Effektgruppen begrenzt und doppelte Events werden ignoriert. Die Ton-Taste betrifft nicht den Sprachchat.
- **Boxen (Q):** in Lobby und freier Vorbereitung. Ein Wichtel in Reichweite (2,35 Einheiten), in Schlagrichtung und ohne Wand dazwischen wird kurz umgeworfen. Nur ein Ziel je Schlag. 0,85 s Schlag-Cooldown, ca. 1 s Knockdown, 2 s Schutz ab Treffer gegen weitere Boxschläge. Bänke sind sichere Sitzplätze für das Boxen. Trefferanimation mit rotierenden Sternen und Rückstoß. Keine Gesundheit, keine Punkte, keine Eliminierung. Rechte Maustaste schubst weiterhin.
- **Überraschungsgeschenk (H):** ein mit E aufgenommenes freies Geschenk wird einmalig verbraucht. Zufällig Konfetti, ein hoher Federsprung oder ein zufälliges voll geladenes Spielzeug. Nur in Lobby/Vorbereitung.
- **Partyhupe (J):** dreitöniges Hupen und Konfetti, für andere in der Nähe hörbar. Drei Sekunden Cooldown; auch auf der Bank nutzbar.
- **Vier Sprungbretter:** auffällige rote/türkise Plattformen, orange Markierungen auf der Minimap. Beim Betreten springt der Wichtel in die Luft. Auslösen beim Betreten, nicht dauerhaft bei Stillstehen. Nur in Lobby/Vorbereitung, keine Wettbewerbsvorteile. Alle vier Positionen sind vom Dorfplatz aus erreichbar.
- Neue Knockdown-Zustände und Soundereignisse sind serverautoritativ. Alte Spielzeitmodi, Wettbewerbe, Voice-Relay und Unraid-Konfiguration bleiben erhalten.

## Social & Chaos (rc.4)

- **Textchat:** raumweit; alle Teilnehmer dieses Raums können mitlesen. Maximal 240 Zeichen, fünf Nachrichten je zehn Sekunden pro Person. Der Client zeigt Text ohne HTML-Ausführung. Verlauf der letzten 60 Nachrichten für Reconnect/Beitritt; begrenzter RAM-Verlauf, keine Chat-Dateien.
- **Spielerliste (P):** aktuell verbundene Wichtel, Sprechindikator, einzelne Teilnehmer und alle anderen lokal stummschalten. Stummschaltungen gelten pro Zuhörer und werden auch am Relay gefiltert. Textchat und Spielsounds bleiben davon unberührt.
- **Voice:** im Spielermenü erst Sprachchat beitreten (Zuhören auch ohne Mikrofon), dann Mikrofon freigeben. T halten zum Sprechen; beim Loslassen, Fokusverlust oder Trennen stoppt die Übertragung. Keine automatische Mikrofonfreigabe. Headset empfohlen. Das Mikrofon lässt sich vollständig abschalten. Sprache funktioniert auch während der Spielpause.
- **Zufällige Skins:** sechs Kleidungssilhouetten/Accessoire-Stile (klassisch, Schal, Bäckerschürze, Rentierweste, Schneemannkostüm, königlicher Umhang) plus neue Mützen und Farbvarianten. Insgesamt 4.608 Kombinationen, nicht 4.608 unabhängige Modelle.
- **Sitzplätze:** zehn Bänke mit je zwei serverseitig reservierten Plätzen: sechs draußen, seit rc.18 außerdem zwei im Café und zwei am Kamin der Wichtelstube. Von der Vorderseite mit C hinsetzen, im Sitzen Emotes benutzen. C, Bewegung oder Sprung zum Aufstehen. In der freien Spielphase; bei Wettbewerbsbeginn stehen alle automatisch auf.
- **Zwölf Emotes:** Winken, Tanzen, Jubeln, Verbeugen, Klatschen, Lachen, Dab, Muskeln zeigen, Frieren, Facepalm, Herz, Pirouette.
- **Krampus:** nach anfänglicher Wartezeit wählt der Server alle 50–110 s zufällig einen verbundenen Spieler, mit mindestens vier Minuten Abstand pro Spieler. Nur diese Person erhält die Überraschung: seit rc.7 im Babylon-Renderer ein 3D-Krampus mit aufgenommenem Gebrüll, im Kompatibilitätsrenderer weiterhin die Monster-Einblendung mit synthetischem Knurr-/Rassel-Sound. Kein Einfluss auf Punkte und Steuerung, keine Blitzlichter, Abschaltung in der Spielerliste, reduzierte Animation bei entsprechender Systemeinstellung. Seit rc.9 streunt zusätzlich ein für alle sichtbarer Krampus durch das Dorf (siehe Teamgeist).

### Spielzeugwaffen

| Spielzeug | Munition | Effekt |
|---|---:|---|
| Schneeball-Minigun | 48 | F halten oder bei Maussteuerung linke Taste halten, ca. 7–8 Schneebälle pro Sekunde |
| Geschenkewerfer | 6 | Geschenke statt Schneebällen, beim Auftreffen Konfetti und normale Trefferreaktion |
| Dreifach-Blaster | 18 Salven | Drei Schneebälle pro Salve |

Die Spielzeuge erscheinen zufällig im Dorf, mit violettem Punkt auf der Minimap; in Reichweite G drücken. Nach Aufheben erscheint ein Ersatz andernorts. Munition, Projektilgrenzen, Abstände und Wandkollisionen werden serverseitig geprüft. X verwirft das ausgerüstete Spielzeug. Nur in Lobby, Vorbereitung und Schneeballschlacht einsetzbar; in anderen Wettbewerben bleiben Aufgabenobjekte erhalten. Keine Verletzungen, nur spielerische Impulse und Wettbewerbswertung.

### Voice auf Unraid / HTTPS

**Wichtig: Browser geben Mikrofone auf einer normalen HTTP-LAN-Adresse wie `http://192.168.x.x:8080` nicht frei.** Verwende eine HTTPS-Domain mit vertrauenswürdigem Zertifikat (oder localhost nur auf demselben Rechner). Ein vorhandener Reverse Proxy (Caddy, Nginx Proxy Manager oder vergleichbar) kann auf den unveränderten Container-Port 8080 weiterleiten. WebSocket-Upgrades für `/ws` und `/voice` sowie den öffentlichen Host-Header erhalten; keine zusätzliche Portfreigabe oder TURN-/SFU-Instanz nötig. Bei selbstsigniertem oder internem Zertifikat muss die CA auf den Geräten vertrauenswürdig eingerichtet sein. Nicht die Browser-Sicherheit deaktivieren. HTTPS auch für Zuhörer empfohlen, da TLS den Transport schützt.

Das Audio wird als 16-kHz-Mono, 8-Bit logarithmisch komprimiert, in 40-ms-Paketen über einen separaten WebSocket weitergeleitet. Keine Aufzeichnung oder Speicherung von Audiodateien, keine externen Sprachdienste. Es handelt sich nicht um Ende-zu-Ende-Verschlüsselung; der eigene Server verarbeitet die Pakete. Keine WebRTC-Mesh-Verbindungen. Die Übertragung ist nicht als professioneller VoIP-Ersatz ausgelegt.

`VOICE_MAX_TALKERS` (Standard 8, 1–16) begrenzt die gleichzeitig aktiven Sender pro Raum; alle 100 können sprechen, wenn ein Sprechplatz frei ist, und gleichzeitig zuhören. Bei vollem Limit bekommt ein weiterer Sprecher einen Hinweis. Bei 100 Zuhörern und acht Sprechern beträgt die theoretische Audio-Ausgangslast ca. 102 Mbit/s zuzüglich WebSocket-/TLS-/IP-Overhead und Spielverkehr; bei zwei Sprechern ca. 25 Mbit/s. Für einen kleineren Testserver zunächst zwei bis vier gleichzeitige Sprecher einstellen. Paketpuffer sind begrenzt; langsame Empfänger können Audioaussetzer hören. Audioqualität/Internetlatenz/Sprachkomfort auf Zielgeräten müssen praktisch getestet werden.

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

`http://SERVER-IP:8080` im LAN. Konfiguration in `.env` optional: `PORT=8080`, `BIND_ADDRESS=0.0.0.0`, `MAX_ROOMS=1`, `VOICE_MAX_TALKERS=8`. Der Container-Port bleibt 8080. Für einen privaten Test genügt ein kleiner x86-64-Server; für 100 echte Gäste CPU, RAM und vor allem Upload testen. Der lokale WebSocket-Test ist kein garantierter Hardwarebedarf.

Öffentlicher Betrieb: Domain per DNS auf VPS zeigen lassen, `GAME_DOMAIN=deine.subdomain.example`, `BIND_ADDRESS=127.0.0.1` in `.env`, TCP 80/443 freigeben, dann `docker compose --profile https up -d --build`. Caddy übernimmt HTTPS und WebSocket-Upgrade. Bei einem anderen Reverse Proxy den öffentlichen Host-Header und WebSocket-Upgrade erhalten (Same-Origin-Prüfung), interne Ports nicht direkt öffentlich exponieren. Für die RC-Version zunächst LAN, VPN oder geschützte Testgruppe empfehlen; keine vollständige Sicherheitsprüfung oder DDoS-Abwehr enthalten.

## Entwicklung und Qualität

Python 3.13 + aiohttp, Babylon.js aus lokal beim Docker-Build vendorter NPM-Bibliothek, TypeScript-freies ES-Modul-JavaScript, WebSocket, serverautoritativ. Keine externen Grafik- oder Audiodienste beim Spielen; Musik und Krampus-Gebrüll liegen als MP3 im Paket (`public/audio/`, Herkunft in `public/audio/README.md`). Im Fehlerfall kompatibler WebGL- oder Software-Renderer, letzterer ist erheblich langsamer und hat nicht alle visuellen Effekte. GPU-Beschleunigung im Browser empfohlen.

```sh
python -m pip install -r requirements.txt
npm install --ignore-scripts --no-audit --no-fund --package-lock=false
npm run vendor
python server.py
```

Tests (im Projektordner):

```sh
python -m unittest discover -s tests -v
python tests/clock_boundaries.py
npm test
python tests/release_network.py
python tests/team_network.py
python tests/world_network.py
python tests/nordwiese_network.py
python tests/festive_network.py
python tests/workshop_network.py
python tests/plaza_network.py
python tests/parcours_network.py
python tests/arena_network.py
python tests/rodel_network.py
python tests/world_load.py
python tests/social_network.py
python tests/voice_load.py
python scripts/validate_template.py
# laufender Server, neue leere Instanz:
python tests/load_test.py --url http://127.0.0.1:8080 --seconds 30
# optional echter Browser (Docker-Build inkl. Babylon.js erforderlich):
python -m pip install playwright==1.57.0
python -m playwright install --with-deps chromium
python tests/browser_smoke.py --url http://127.0.0.1:8080
# Frische Serverinstanz; echter Browser mit synthetischem Mikrofon:
python tests/voice_browser.py --url http://127.0.0.1:8080
```

GitHub Actions nutzt explizit Ubuntu 24.04 und die Node-24-Actions, prüft Regeln, JavaScript, Netzwerkprotokoll, Template, testet das exakte Docker-Image mit 100 WebSocket-Clients und führt einen echten Zwei-Browser-Babylon-Test sowie einen separaten Browser-Mikrofon-/Mute-Test mit synthetischem Chromium-Audio aus. Erst danach wird veröffentlicht. `main` -> `latest`; Release-Tags passend zu `VERSION` -> gleichnamiges Image-Tag; zusätzlich `sha-<commit>`. Kein fertiges GHCR-Image oder tatsächlicher GitHub-Push ist Teil des ZIP-Pakets.

## Grenzen vor 1.0 final

- Release-Kandidat, keine belegte Produktionsreife. Echte 100-Browser-Internettests, vierstündiger Echtzeit-Soak-Test, ein menschlicher Hörtest der Musik und Tests auf dem Ziel-Unraid stehen noch aus. Der Babylon-Renderer von rc.7 wurde lokal mit Grafikkarte und im CI-Rauchtest geprüft.
- Keine persistenten laufenden Partien; Container-Neustart beendet die Partie. Ergebnisexport nur aus der noch bestehenden Spielsitzung.
- Grafik und Animationen sind einfache prozedurale Low-Poly-Modelle; keine vollständigen Ragdolls, Schlittenphysik, Mobile-Steuerung, Matchmaking oder gekauften Assets. Das frühere Konzeptbild ist ein Zielbild, kein Screenshot.
- Keine fertige Open-Source-Lizenz festgelegt. Babylon.js-Lizenzhinweise befinden sich in `third-party/`. Die Schriften Fredoka und Nunito stehen unter der SIL Open Font License 1.1; `npm run vendor` legt die Lizenztexte neben die Schriftdateien (`public/vendor/fonts/*-OFL.txt`).
