# 1.0.0-rc.18 - Lichterdorf & Party-Gaudi

Rückmeldung zu rc.17: „Ich hätte das gerne grafisch anders. Die leuchtenden Fenster bei den Häusern leuchten durch mehrere Wände durch. Kann man das alles nicht schöner machen? Deine anderen Vorschläge sind auch gut. Kannst du so viel wie möglich in ein großes Update mitnehmen und automatisch mergen, sofern alle Tests durchlaufen?“ rc.18 bündelt deshalb die Grafikkorrektur mit allen fünf vorgeschlagenen Paketen: begehbare Räume und schönere Buden, Party-Gaudi, Schneeballschlacht 2.0, Bonus-Ereignisse und Technik (Start, Snapshots, Lasttest).

- **Fenster leuchten nicht mehr durch Wände:**
  - Bisher stand das Licht der Fenster im Bloom-Durchgang ohne Wände davor. Darum schien es durch ganze Häuser. Jetzt stehen schwarze Verdecker in den Wänden im selben Leucht-Mesh vor den Lichtern. Verdeckte Lichter bestehen den Tiefentest nicht mehr.
  - Dasselbe gilt für die Lichterketten der Werkstätten, den Baum und die Marktbuden.
  - Die Scheiben selbst haben keinen Bloom mehr: Sprossen, Vorhänge, Schwibbogen und Sterne bleiben scharf.
  - Das Fensterlicht fällt weich auf Wand und Schnee, nur in Dämmerung und Nacht.
  - Neue Fenster mit Rahmen, verschneitem Sims, von innen beleuchteten Vorhängen und Deko. Die doppelte alte Fensterdeko ist entfernt.
  - Die Schneekappen der Berge flimmern nicht mehr.
- **Mehr Licht im Dorf:**
  - Laternen mit Eisengestell, Sprossen und Pyramidendach, ein kleiner warmer Kern statt eines leuchtenden Würfels.
  - Backstube und Fabrik haben echte Sprossenfenster. Ihr Licht fällt auf Fassade und Schnee.
  - Lichtpfützen werden in engen Gassen kleiner und enden vor der Nachbarwand.
  - Aus allen Schornsteinen steigt Rauch (Grafik mittel und hoch).
- **Begehbare Wichtelstube und Café Zuckerstern:** Die beiden Lodges am Dorfplatz haben eine Türöffnung.
  - Die Wichtelstube hat einen Kamin mit Feuerschein, Bänke zum Feuer, Regale und einen Lebkuchentisch.
  - Das Café hat Fliesenboden, eine Theke mit Kakao, Hängelampen und Tische.
  - Theke und Lebkuchentisch geben Leckereien wie die Marktstände.
  - Das Dach blendet aus, sobald man drinnen ist.
- **Marktbuden und Wegweiser:**
  - Die sechs Marktstände sind Holzbuden mit Seitenwänden, Theke und verschneitem Satteldach. Dazu kommen eine Zackenblende mit Lichterkette und ein Schild auf dem First (Tasse, Lebkuchen oder Geschenk).
  - Vier Wegweiser an den Kreuzungen zeigen zu Wichtelstube, Café, Backstube, Werkstatt, Dorfplatz, Eisbahn, Weihnachtsmarkt, Nordwiese und Rodelhang. Die Schrift ist auf beiden Seiten lesbar.
- **Party-Gaudi (Lobby und Vorbereitung):**
  - **Gruppentanz:** Wer in der Nähe dasselbe Emote startet, tanzt im Takt mit. Ab drei Wichteln gibt es Konfetti, einen Akkord und eine Meldung.
  - **Doppelsitzer:** [ E ] neben einem rodelnden Wichtel springt hinten auf. [ E ] oder Springen lässt wieder abspringen. Der Fahrer rutscht nach vorn.
  - **Glatteis:** Auf den Wegen liegen fünf Eisflächen, rutschig wie die Eisbahn. Wer darüber rennt, kann ausrutschen und kurz hinfallen.
  - **Schneeballkanone** auf dem Dorfplatz: [ E ] feuert sieben Schneebälle als Fächer dorthin, wohin man schaut. Nachladen dauert 6 s. Das Rohr schwenkt mit und federt zurück.
- **Schneeballschlacht 2.0:**
  - **Power-ups im Schnee** (bis zu drei, alle 6 s ein neues, 14 s liegen sie, 20 s hält eines):
    - **Riesenschneeball** (2 Würfe): größer, schiebt mehr als doppelt so stark, +5 Bonus, schlägt 2 statt 1 aus einer Schneeburg.
    - **Dreifachwurf** (5 Würfe): drei Bälle als Fächer.
    - **Schutzmütze:** fängt zwei Treffer ab. Sie schwebt sichtbar über dem Kopf.
  - **König der Burg** (nur mit Teams): Auf dem Platz vor dem Baum steht ein Ring aus Schneeziegeln mit Fahnenmast. Das Team mit den meisten Wichteln im Ring hält die Burg. Jedes Mitglied darin bekommt +3 pro Sekunde. Die Fahne zeigt die Teamfarbe, bei Gleichstand ist sie weiß.
  - **Korrektur:** Die Zielscheiben klappen nie mehr alle gleichzeitig weg. Bisher war der Platz alle 9 s kurz leer.
    - Sie starten versetzt, und höchstens die Hälfte ist gleichzeitig weg.
    - Klappt eine weitere weg, taucht die nächste wartende sofort wieder auf.
- **Bonus-Ereignisse:** In 70 % der Disziplinen gibt es eines, mitten in der Runde und immer vor dem Schlussspurt. Im Quiz gibt es keines. Ein Banner unter der Rundenanzeige zeigt die Restzeit, eine Pause hält alle Zeiten an.
  - **Goldene Minute** (60 s): Alle Punkte zählen doppelt, mit dem Schlussspurt zusammen nie vierfach. Dazu ein goldener Bildschirmrand, eine goldene Rundenanzeige und ein Glockenspiel. Nicht im Schlittenrennen, weil dort die Platzierung zählt.
  - **Schneesturm** (25 s): Wind treibt die Schneebälle ab. Der Schnee fällt dichter und schräg, der Nebel rückt näher.
  - **Bescherung:** Der Weihnachtsmann fliegt mit dem Rentierschlitten über den Dorfplatz und wirft 8 bis 16 Geschenke ab. Ein Geschenk bringt +4, ein goldenes +10. Sie zählen für die Ehrung „Liebling des Weihnachtsmanns“. Ein goldener Ring markiert sie am Boden und auf der Minikarte.
  - Zehn neue synthetische Sounds für die Gaudi, die Power-ups und die Ereignisse, zusammen jetzt 51. Die Ansagen für Goldene Minute und Sturm hört man im ganzen Dorf.
- **Technik:**
  - **Kleinere Snapshots:** Name, Farbe, Mütze, Haut und Outfit eines Wichtels gehen nur noch mit, wenn sie sich ändern. Außerdem nach jedem Beitritt und als volle Liste alle 3 s. Sonst steht dort eine 0, und der Browser setzt die letzten Werte ein. Im Lasttest mit 100 Clients sind es 14,4 statt 18,1 kB pro Snapshot (−20 %).
  - **Start:** Die gespeicherte Grafikqualität geht direkt an den Renderer. Ein Start auf „niedrig“ legt die Zeichenfläche nicht mehr erst für „mittel“ an und baut keine Schattenkarte mehr, die gleich wieder verworfen wird. Die CI-Startzeit des Gastes bestimmt aber vor allem die zweite Seite, die daneben mit Software-Grafik rendert (siehe Testprotokoll).
  - **Neuer Lasttest `tests/party_load.py`:** 100 Clients spielen eine ganze Partie mit 9-s-Runden. Der Server wechselt dabei selbst durch alle elf Disziplinen, mit drei Wiederverbindungen unterwegs. Er läuft in der CI.
  - Die CI prüft die Syntax der neuen Module `rooms.js`, `gaudi.js`, `snowfight.js` und `bonus.js`. Das Zeitlimit des Test-Jobs steigt von 10 auf 15 Minuten.
  - Neue Snapshot-Felder: `powerups`, `castle`, `bonus`, `bonusGifts` und `cannon`.
  - Die statische Weltgeometrie bleibt unter dem Budget von 350.000 Ecken (jetzt 346.689).
  - Unraid-Template: Der Beschreibungstext nennt die neuen Inhalte. Die Einstellungen sind unverändert.
- **Tests:**
  - Neu: `tests/test_rc18.py` (27 Tests), `tests/rc18.test.js` (16), `tests/gaudi.test.js` (7), `tests/snowfight.test.js` (6) und `tests/bonus.test.js` (4).
  - Neu: `tests/party_load.py` (in der CI).
  - `load_test.py` prüft die volle Spielerliste nach jedem Beitritt und alle 3 s. Clients setzen Name und Aussehen aus dem Zwischenspeicher ein.
  - Bestehende Tests sind unverändert streng.
- Keine neuen Abhängigkeiten, keine Dateien von Dritten. Alle Modelle sind prozedural, alle Sounds synthetisch, die Schrift ist das bereits mitgelieferte Fredoka.
- **Korrektur nach dem Merge (Zweig `rc18-fix-toss-clock`):** Der Veröffentlichungslauf auf `main` (Actions-Lauf 47514445192) brach schon im Test-Job ab. Das rc.18-Image wurde deshalb nicht veröffentlicht, `latest` blieb rc.17.
  - **Ursache:** ein alter Test aus rc.11 (`test_rc11.TreeToss.test_landing_scores_once_through_gain`), nicht das Spiel.
    - Der Test fragte die Landung des zweiten Tannenbaums bei `t + 20.8` ab. Der Server rechnet `(t + 20) + 0.8`.
    - Bei manchen Uhrwerten liegt die erste Zahl um 2·10⁻¹³ s vor der zweiten. Dann zählt die Landung im Test nicht.
    - Lokal trat das bei 2 von 15.000 zufälligen Uhrwerten auf. Im Spiel verschiebt das die Landung höchstens um einen Tick (50 ms).
  - Der Test fragt jetzt genau die Landezeit des Servers ab und prüft zusätzlich, dass vorher nichts zählt.
  - Ein neuer Test fährt beide gefundenen Uhrwerte ab. Mit der alten Abfrage schlägt er fehl.
  - **Browser-Test:** Im ersten Lauf des Korrektur-PRs (47516551712) brach der Image-Test ab. Die Spielerliste der eigenen Auswahl war nach 5 s noch nicht sichtbar.
    - Grund: Die Liste erscheint erst nach der Antwort des Servers. Die Software-Grafik der CI hielt die Seite länger fest. Lokal erscheint sie nach 0,4 s.
    - Fünf Gastgeber-Steuerungen hingen noch an der Playwright-Voreinstellung von 5 s: eigene Auswahl, Raumsperre, Spieldauer, Teams und Spielerliste. Sie warten jetzt wie alle anderen Serverantworten im Test bis zu 20 s (`ROUNDTRIP`). Die Prüfungen selbst sind unverändert.
    - Der Test gibt die gemessene Wartezeit der Liste aus. `test_ci.py` sichert die gemeinsame Wartezeit ab.
  - **Zweiter Lauf auf `main` (47519960943, nach PR #16):** Der Test-Job war grün. Der Image-Test brach beim Winken des Gastgebers ab (`Host emote or cosmetics not synchronized`). Das Image wurde wieder nicht veröffentlicht.
    - **Ursache:** der Krampus, nicht das Netz. Er kommt 70–130 s nach dem Öffnen des Raums und wirft den Wichtel um, den er fängt. Umgeworfen kann man weder winken noch hauen, der eine Tastendruck des Tests geht dann verloren.
    - Das ist seit rc.9 so. Die langsameren rc.18-Läufe in der CI erreichen diese Stelle aber jetzt in diesem Zeitfenster.
    - **Nachgestellt** mit einem Server, auf dem der Krampus sofort kommt und bleibt: Der bisherige Test scheiterte in 1 von 3 Läufen mit genau diesem Fehler, obwohl er schon 20 s wartete.
    - **Korrektur im Test:** Gastgeber und Gast schalten den Krampus mit ihrem eigenen Schalter ab, bevor sie beitreten (gespeicherte Einstellung `chaosScareOff`, wie bei wiederkehrenden Spielern).
      - Neu geprüft: Der Schalter ist in der Spielerliste angehakt, und der Krampus jagt den Gastgeber nie.
      - Den Krampus selbst prüfen weiter die Unit-Tests (`test_rc9.py`: Fang, Schutz, Abschaltung; `test_social.py`: Schreck).
    - Außerdem warten Winken, Hupe, Hauen, Maus-Drehung, Klick und Seitwärtslaufen jetzt bis zu 20 s auf das Ergebnis statt fest höchstens 5 s. Die Prüfungen selbst sind unverändert.
    - `test_ci.py` sichert beides ab (jetzt 7 Tests).
  - **Dritter Lauf auf `main` (47525284685, nach PR #17):** Der Test-Job war grün. Im Image-Test ließ sich die Seite des Gastes nicht in 30 s öffnen (`Page.goto: Timeout 30000ms exceeded`). Das Image wurde wieder nicht veröffentlicht.
    - **Ursache:** Das Ereignis „load“ kommt erst nach dem Renderer, weil `game.js` die Szene schon beim Laden des Moduls baut. Lokal gemessen: Renderer des Gastes nach 7,1 s, „load“ nach 9,8 s.
    - Das Öffnen der Seite wartete mit Playwrights Voreinstellung von 30 s. Das war eine zweite Startgrenze, gemessen von außen statt in der Seite. Dieselbe Art Fehler hat rc.17 schon für die Renderer-Erkennung behoben.
    - **Korrektur im Test:** Das Öffnen wartet jetzt so lange wie die Renderer-Erkennung (bis zu 120 s). Bei einer Zeitüberschreitung schreibt der Test dieselben Startdiagnosen ins Protokoll.
    - Die Startgrenze bleibt 30 s, gemessen in der Seite. Der Test gibt jetzt auch aus, wann „load“ kam.
    - `test_ci.py` prüft, dass es nur diese eine Stelle zum Öffnen gibt und sie so lange wartet (jetzt 8 Tests).
  - Am Spiel selbst ändert sich nichts.

# 1.0.0-rc.17 - Rodelhang & Fachwerkdorf

Rückmeldung zu rc.16: „Ich krieg das ja alleine gemerged. Ich gehe mal davon aus, dass alles gut ist. Ich hab leider nicht so viel Zeit um am PC zu checken. Könntest du die nächsten Patches in ein großes Update packen?“ Gewünscht waren drei offene Punkte aus dem Gespräch: Schlittenfahren in der freien Zeit mit einem kleinen Rodelhang, ein schöneres Dorf (Fachwerk, verschneite Schindeldächer, Schilder, Kränze) und lebendigere Wichtel (Gesichtsausdrücke, Bewegungen im Stehen, eine richtige Sturz- und Aufstehanimation).

- **Rodelhang und freie Schlitten (Lobby und Vorbereitung):**
  - Im Innenfeld der Schlittenbahn, östlich vom Wurffeld, steht ein verschneiter Rodelhang. Er ist 3,6 m hoch, die Abfahrt nach Westen ist 16 m lang.
  - Oben liegt ein flaches Plateau mit Startbogen, bunten Wimpeln und zwei Laternen. An der Abfahrt stehen rot-weiße Stangen, in der festgefahrenen Bahn laufen zwei Kufenspuren.
  - **Vier Schlittenständer:** oben auf dem Plateau, unten neben dem Hang mit Holzschild, am Nordende der Dorfstraße und auf dem Dorfplatz. E am Ständer nimmt einen Schlitten, E auf dem Schlitten stellt ihn zurück.
  - **Fahren:** WASD lenkt, Shift macht schneller: 7,5 bzw. 9,5 m/s auf Schnee, auf geräumten Wegen langsamer. Lässt man los, gleitet der Schlitten noch ein Stück.
  - **Am Hang:** Die Neigung zieht nach unten. Ohne Sprint erreicht man unten rund 50 km/h, mit Sprint etwa 55 km/h. Bergauf kommt man nur zu Fuß, das sagt auch der Hinweis.
  - Der Hinweis zeigt auf dem Schlitten die Geschwindigkeit in km/h.
  - Die Kamera folgt beim Rodeln wie im Schlittenrennen von hinten. Ab etwa 15 km/h stiebt Pulverschnee.
  - Der Wichtel sitzt im Holzschlitten, und der Schlitten neigt sich mit dem Hang.
  - Die Fahrt endet, wenn ein Wettbewerb beginnt, wenn man umgeboxt wird oder wenn man sich setzt. Auf dem Schlitten kann man sich nicht auf eine Bank setzen.
  - Neue Ehrung „Rodel-Rakete“ für die höchste Schlittengeschwindigkeit (in den Vorbereitungsphasen einer Partie). Jetzt gibt es 31 Ehrungen.
  - Ein neuer synthetischer Sound beim Auf- und Absteigen. Jetzt sind es 41 Effekte.
- **Schöneres Dorf:**
  - **Fachwerkhäuser:** Die sechs Häuser stehen jetzt auf einem Steinsockel und haben dunkles Fachwerk mit hellen Putzfeldern.
    - Beleuchtete Fenster gibt es an allen Seiten, vorne mit Fensterläden und Blumenkästen voller Tannengrün und Schnee.
    - Giebel mit rundem Dachfenster.
    - Eine Plankentür mit Messinggriff, darüber ein Türkranz und eine Girlande mit Lichtern.
  - **Verschneite Schindeldächer:** versetzte Schindelreihen, darauf eine wellige Schneedecke. Schneewehen auf dem First, Ortgangbretter und Eiszapfen an der Traufe, gemauerte Schornsteine.
  - **Schilder:** Hängende Holzschilder an schmiedeeisernen Auslegern zeigen, was im Haus ist:
    - Plätzchen am Markthaus West, Geschenk am Markthaus Ost
    - Tasse an der Hütte Südwest, Glocke an der Hütte Südost
    - Tanne an der Waldhütte, Stern an der Hütte im Nordosten
  - **Backstube und Geschenkefabrik:** Schindeldach mit Schnee und Eiszapfen, verputzte Giebel und Schornstein. Am Namensschild hängen Symbole (Plätzchen, Herz und Stern bzw. Geschenk, Teddy und Zahnrad), neben dem Tor Kränze.
  - Kollision unverändert. Unterhalb der Kopfhöhe ragt nichts weiter aus der Wand, als Wichtel ohnehin Abstand halten.
- **Lebendigere Wichtel:**
  - **Gesichter:** zehn Ausdrücke: neutral, blinzelnd, fröhlich, überrascht, benommen, konzentriert, frierend, traurig, zwinkernd und gähnend. Sie folgen dem Geschehen:
    - fröhlich bei Punkten, beim Jubeln und auf schneller Fahrt
    - überrascht im hohen Sprung und bei Höchstgeschwindigkeit
    - konzentriert beim Sprinten und Boxen
    - benommen nach dem Umboxen
    - frierend beim Zittern
    - Jeder Wichtel blinzelt in seinem eigenen Takt.
  - **Im Stehen:** Die Wichtel atmen, verlagern das Gewicht und schauen sich um.
    - Nach drei Sekunden Stillstand kommen kleine Aktionen: umsehen, strecken, Hände reiben, mit dem Fuß tippen, am Kopf kratzen, gähnen. Jeder Wichtel hat seine eigene Reihenfolge.
    - Mit vollen Händen schaut er sich nur um.
  - **Sturz und Aufstehen:** Ein umgeboxter Wichtel kippt mit rudernden Armen nach hinten, schlägt auf und federt kurz nach. Dann bleibt er einen Moment liegen und stemmt sich über ein Knie wieder hoch. Die Animation passt sich der tatsächlichen Umfallzeit an.
- **Technik:**
  - Neue Module:
    - `public/rodel.js`: Höhenprofil, Schlittenphysik und Hinweise, gespiegelt zu `server.py`, dazu Modelle und Zeichnung.
    - `public/village.js`: Fachwerk, Schindeldächer, Schilder und Kränze.
  - Positionen bleiben bodenbezogen. Die Hanghöhe kommt nur beim Zeichnen, in der Kamera und bei der Hangneigung der Schlitten dazu. Sprünge, Treffer, Bänke und alle anderen Serverregeln bleiben unverändert.
  - Die Zahlen stehen in `world-layout.json` unter `sledding` und werden von `scripts/make_world.py` erzeugt. Vier neue Tannen rahmen den Hang.
  - Snapshot: neues Feld `sleds` mit den IDs der Wichtel auf einem Schlitten (nur in Lobby und Vorbereitung). `Player.data()` ist unverändert.
  - Die statische Weltgeometrie bleibt unter dem bisherigen Budget von 350.000 Ecken (jetzt rund 331.000). Damit die neuen Häuser hineinpassen, werden verdeckte Deckel von Zylindern, Tannen und Pfosten nicht mehr erzeugt.
  - Unraid-Template: Der Beschreibungstext nennt den Rodelhang. Die Einstellungen sind unverändert.
- **Tests:**
  - Neu: `tests/test_rc17.py` (25 Tests), `tests/rodel.test.js` (8), `tests/village.test.js` (7) und 5 neue Wichtel-Tests in `tests/avatar.test.js`.
  - Neu: `tests/rodel_network.py` mit echten WebSockets (in der CI).
  - `world_load.py` prüft zusätzlich 100 Wichtel auf Schlitten am Rodelhang.
  - `test_rc14.py` und `test_rc16.py` erwarten 31 Ehrungen, `avatar.test.js` 63 statt 53 geteilte Modellteile.
- **Korrektur nach dem Merge (Zweig `rc17-fix-startup`):** Der Veröffentlichungslauf auf `main` (Actions-Lauf 47444105131) brach im Browser-Test ab. Das rc.17-Image wurde deshalb nicht veröffentlicht, `latest` blieb rc.16.
  - **Ursache:** Der Test gab der Seite 30 s, bis er den Renderer sah, und fragte dabei nur einmal pro Bild nach. Mit Software-WebGL in der CI können die ersten Bilder sehr lange dauern. Laut den Zeitstempeln im Protokoll war die Seite selbst nach höchstens etwa zwei Sekunden geladen.
  - `tests/browser_smoke.py` misst den Start jetzt in der Seite selbst. Die Grenze bleibt 30 s, für Gastgeber und Gast.
    - Um die Zeit abzulesen, wartet der Test bis zu 120 s. Alle Wartestellen fragen per Timer statt pro Bild ab; Bedingungen und Zeitgrenzen sind unverändert.
    - Bei einem Fehlstart schreibt der Test Ladezustand, Zeiten, Fehler und Konsolenwarnungen ins Protokoll und legt ein Bildschirmfoto ab.
  - Der Image-Test (Docker-Build, Lasttest, Browser- und Sprachtest) läuft jetzt schon im Pull Request. Veröffentlicht wird weiterhin nur auf `main` und bei Versions-Tags.
  - Neu: `tests/test_ci.py` (4 Tests). Er prüft, dass Pull Requests nie veröffentlichen, die Startgrenze bei 30 s bleibt und alle Wartestellen per Timer abfragen.
  - Am Spiel selbst ändert sich nichts.

# 1.0.0-rc.16 - Quizshow & Schneeburg

Rückmeldung zu rc.15: „Ich hab schon gemerged und auf dem Server geupdatet. Läuft super. Mach bitte mit den nächsten Patches weiter.“ Im Übergabedokument standen für das Quiz ein Tempo-Bonus und Schätzfragen als nächster Schritt, für die Schneeballschlacht Deckung.

- **Weihnachtsquiz (neue Regeln):**
  - **Sechs Fragen je Runde:** fünf Fragen mit A, B und C wie bisher (jetzt je etwa 42 s), danach eine Schätzfrage.
  - **Tempo-Bonus:** Eine richtige Antwort bringt weiter 20 Punkte, dazu bis +10 für Schnelligkeit. Der Bonus beginnt bei +10, sinkt etwa alle 3,3 s um einen Punkt und ist nach 80 % der Fragezeit (rund 33 s) vorbei. Die Tafel zeigt den aktuellen Bonus.
  - **Schätzfrage:** Hinter den Antwortfeldern liegt ein 24 m langer Zahlenstrahl mit Skala. Wer sich an die Stelle seines Tipps stellt und E drückt, legt den Tipp fest, einmal je Runde.
    - Nach dem Abpfiff zählt der Abstand zur Lösung, gemessen an der ganzen Skala: bis 25 Punkte, ab einem Viertel der Skala daneben 0. Volltreffer (höchstens 2 % daneben) +10. Die Schätzfrage zählt doppelt, also bis 70 Punkte.
    - Ein goldener Pfahl mit leuchtendem Stern zeigt die Lösung auf dem Strahl, eine Glocke läutet, die Meldung nennt die Lösung und den nächsten Tipp. Jeder sieht seinen eigenen Tipp als Fähnchen und das eigene Ergebnis.
    - 23 Schätzfragen: elf über Weihnachten und den Winter (zum Beispiel Minuten am Heiligabend oder Geschenke im Lied „The Twelve Days of Christmas“) und zwölf über das Nordpol-Dorf selbst (zum Beispiel Glöckchen, Schneeblöcke, Wichtel-Kombinationen). Die Dorf-Antworten werden aus dem Spiel berechnet und stimmen deshalb immer. Innerhalb einer Partie keine Wiederholung, bis alle dran waren.
- **Schneeballschlacht (neue Regeln):**
  - **Schneeburgen:** Vier Burgen aus je fünf Schneeblöcken stehen schräg um den Platz, rund 18 m vom Baum. Ihre gebogene Mauer zeigt zum Baum. Die Blöcke sind 1,05 m hoch und halten auf: Ein Schneeball, der tiefer fliegt als der Block hoch ist, bleibt darin stecken. Wer dicht dahinter steht, ist vor Würfen aus der Ferne geschützt. Wer direkt an der Mauer steht, wirft darüber.
  - **Einstürzen:** Jeder Treffer macht einen Block niedriger, nach vier Treffern stürzt er zu einem Schneehaufen ein. Treffer auf Blöcke bringen keine Punkte. Über einen Haufen fliegen Bälle hinweg.
  - **Aufbauen:** E neben einem beschädigten Block (bis 1,8 m) baut ihn wieder voll auf. Ein eingestürzter bringt dabei +3. Von selbst steht ein Haufen nach 15 s wieder.
  - Man läuft nicht durch die Mauern, auch nicht durch die Fugen zwischen zwei Blöcken. Wer hoch genug springt, kommt über einen niedrigen Block. Zielscheiben stehen nie direkt an einer Burg.
- **Grafik:**
  - Schneeblöcke aus versetzt gemauerten Schneeziegeln mit weicher Schneehaube, je nach Schaden niedriger und mit losen Brocken davor. Eingestürzte Blöcke als Schneehaufen.
  - Zahlenstrahl als dunkler Holzsteg mit weißen Strichen, goldenen Vierteln und Pfosten, dazu eine Beschriftung mit fünf Werten. Fähnchen für den eigenen Tipp, Pfahl mit Stern und Schild „Lösung“.
  - Die Minimap zeigt Zahlenstrahl und Schneeburgen. Der Kompatibilitätsrenderer ohne WebGL zeigt alles ebenfalls.
- **Sounds:** zwei neue synthetische Effekte (einstürzender Block, eingerasteter Tipp), beide unter 0,5 s. Jetzt sind es 40 Effekte. Treffer auf Blöcke und das Aufbauen nutzen vorhandene Schneesounds.
- **Ehrungen:** drei neue Kategorien, jetzt 30: Burgbaumeister (eingestürzte Blöcke aufgebaut), Blitzmerker (Tempo-Punkte) und Schätzkönig (Volltreffer).
- **Behoben:** Drei Tests lasen Dateien mit der Systemkodierung und scheiterten deshalb unter Windows ohne UTF-8-Modus (`test_world_expansion.py`, `sfx_browser.py`, `ui_isolated.py`). Sie lesen jetzt immer UTF-8. Die Prüfungen sind unverändert.
- **Technik:**
  - Neues Modul `public/arena.js` mit Regeln, Texten, Hinweisen, Modellen und Zeichnung für Quizshow und Schneeburgen.
  - Die Zahlen kommen wie in `server.py` aus `world-layout.json` (`quizshow`, `snowforts`) und werden von `scripts/make_world.py` erzeugt. Die Schätzfragen stehen in `server.py` (`ESTIMATES`).
  - Snapshot: Die Quizfrage hat zusätzlich `age` und `window` (Sekunden) für den Tempo-Bonus. Die Schätzfrage kommt als `{'index': 5, 'answers': [], 'estimate': [von, bis, Schritt, Einheit]}`, ihre Auflösung in `quizReveal` als `{'index': 5, 'estimate', 'answer', 'best'}`. Neues Feld `forts` mit beschädigten Blöcken `[Index, Treffer übrig, Sekunden seit dem Einsturz oder −1]`. `progress` im Quiz enthält beim Tipp `[…, 5, Tipp]`. `Player.data()` ist unverändert.
  - Die Schätzfrage wird immer vor der Rundenwertung aufgelöst, auch wenn die Ergebnisphase übersprungen oder die Partie beendet wird.
  - Unraid-Template: Der Beschreibungstext nennt Schneeburgen und das Quiz mit Tempo-Bonus und Schätzfrage, die Einstellungen sind unverändert.
- **Tests:**
  - Neu: `tests/test_rc16.py` (42 Tests), `tests/arena.test.js` (9 Tests) und `tests/arena_network.py` mit echten WebSockets (in der CI).
  - `world_load.py` prüft zusätzlich die Schätzfrage mit 100 Wichteln auf dem Zahlenstrahl und die Schneeballschlacht mit beschädigten Burgen.
  - `clock_boundaries.py` kennt die Wiederaufbauzeit der Blöcke.
  - `test_rc14.py` erwartet jetzt 30 statt 27 Ehrungen.

# 1.0.0-rc.15 - Eisbahn, Schatzkarte & Hürdenlauf

Rückmeldung zu rc.14: „Läuft super. Mach bitte mit den nächsten Patches weiter.“ Als Nächstes standen im Übergabedokument drei Disziplinen, die bisher nur aus Sternesammeln oder Laufen bestanden: die Eisbahn, die Schatzsuche und der Rundlauf.

- **Sterne auf dem Eis (neue Regeln):**
  - **Schneepoller:** Fünf Poller stehen auf der Eisbahn, ein großer in der Mitte und vier im Kreis darum. Wer rutschend dagegen gleitet, prallt ab und behält 90 % des Schwungs. Ein harter Aufprall macht ein weiches „Boing“. Sterne liegen nicht mehr direkt an den Pollern.
  - **Kometen:** Leuchtende Kometen mit Funkenschweif gleiten mit 4,5 m/s über das Eis und prallen an Rand und Pollern ab, ohne langsamer zu werden. Es ist einer unterwegs, dazu einer je 10 Wichtel, höchstens 4.
    - Wer bis auf 2,4 m herankommt, fängt ihn mit E: +20, Konfetti und ein Glitzerton. 3 s später gleitet ein neuer Komet vom Rand herein.
  - **Sternenkette:** Jeder Fang (Stern oder Komet) innerhalb von 4 s nach dem letzten verlängert die Kette und bringt +2 je Glied, bis +8 ab dem fünften Glied. Sterne bringen so 5, 7, 9, 11 und 13 Punkte, Kometen 20 bis 28. Im Endspurt zählt alles wie immer doppelt.
  - Das HUD zeigt jetzt auch auf dem Eis eine Tafel mit Kette, Extrapunkten und Restzeit. Der Hinweis führt zum nächsten Kometen oder Stern, die Minimap zeigt Poller und Kometen.
- **Sternenschatzsuche (neue Regeln):**
  - **Schatztruhen:** Neben den Sternen (weiterhin +10) liegen Schatztruhen an 15 Orten im Dorf versteckt, je Ort mit einem Rätselhinweis, zum Beispiel „Hinter der Backstube, wo es nach Zimt duftet“. Es ist eine Truhe versteckt, dazu eine je 8 Wichtel, höchstens 5, nie zwei am selben Ort.
  - **Suchkreis:** Auf der Minimap markiert ein gestrichelter goldener Kreis das Suchgebiet. Er schrumpft in 45 s von 16 auf 6 m. Danach zeigt ein Lichtstrahl mit aufsteigenden Funken genau auf die Truhe.
  - Im Kreis sagt der Hinweis „kalt“, „lauwarm“, „warm“ oder „heiß“, je nachdem, wie nah die Truhe ist.
  - Truhe öffnen mit E: +40, Konfetti, ein Truhen-Sound und eine Meldung mit dem gelösten Rätsel. 2 s später ist eine neue Truhe an einem anderen Ort versteckt. Eine Pause hält die Suchzeit an.
- **Nordpol-Rundlauf (neue Regeln):**
  - **Hürden:** Auf jeder der acht Teilstrecken steht eine rot-weiße Hürde. Wer beim Überqueren mit der Leertaste mindestens 30 cm hoch springt, bekommt +3 und ein leises „Wusch“.
    - Wer zu tief ist, stolpert 0,6 s, die Hürde kippt mit Holzklappern um und liegt 2,5 s am Boden. Solange sie liegt, kann man einfach darüber weiterlaufen.
    - Jede Hürde zählt pro Runde einmal und nur in Laufrichtung auf der Teilstrecke, die man gerade läuft.
  - **Rundenzeiten:** Ab der ersten vollen Runde läuft die Uhr. Jede weitere Runde wird gemessen, das HUD zeigt die laufende Zeit und die eigene Bestzeit.
  - **Raumrekord:** Die schnellste Runde im Raum wird mit Namen angezeigt. Ein neuer Rekord gibt eine Meldung und einen Glitzerton. Checkpoint- und Rundenpunkte sind unverändert.
- **Grafik:**
  - Schneepoller mit roten Bändern und Eiskristall, leuchtende Kometen mit Funkenschweif.
  - Holztruhen mit Goldbeschlägen und ein goldener Lichtstrahl mit aufsteigenden Funken.
  - Rot-weiße Hürden, die beim Stolpern umkippen und sich wieder aufrichten.
  - Der Kompatibilitätsrenderer ohne WebGL zeigt Poller, Kometen, Truhen, Lichtstrahl und Hürden ebenfalls.
- **Sounds:** fünf neue synthetische Effekte (Komet, Poller, Truhe, umgekippte Hürde, sauberer Sprung), alle unter 0,5 s. Jetzt sind es 38 Effekte.
- **Ehrungen:** vier neue Kategorien, jetzt 27: Kometenfänger, Schatzjäger, Schnellste Laufrunde, Hürdenkönig.
- **Behoben:** Der Server las `world-layout.json` mit der Standardkodierung des Systems. Unter Windows wurden Umlaute dadurch falsch gelesen. Er liest die Datei jetzt immer als UTF-8.
- **Technik:**
  - Neues Modul `public/parcours.js`: Regeln, Texte, Hinweise, Modelle und Animationen für Eisbahn, Schatzsuche und Hürden.
  - Die Zahlen kommen wie in `server.py` aus `world-layout.json` (`icerink`, `treasure`, `hurdles`) und werden von `scripts/make_world.py` erzeugt.
  - Neue Snapshot-Felder: `comets`, `chests` (mit Alter), `hurdles` (liegende Hürden mit Alter) und `runRecord`. `progress` enthält im Rundlauf zusätzlich Rundenzeit und Bestzeit, auf dem Eis die laufende Kette. `Player.data()` ist unverändert.
  - Unraid-Template: Der Beschreibungstext nennt Eisbahn, Schatzsuche und Hürdenlauf, die Einstellungen sind unverändert.
- **Tests:**
  - Neu: `tests/test_rc15.py` (43 Tests), `tests/parcours.test.js` (9 Tests) und `tests/parcours_network.py` mit echten WebSockets (in der CI).
  - `world_load.py` prüft zusätzlich Eisbahn, Schatzsuche und Hürdenlauf mit je 100 Wichteln.
  - `clock_boundaries.py` kennt Kettenfenster, Kometen-Pause, Lichtstrahl, Stolpern und Hürdenzeit.
  - `test_rc14.py` erwartet jetzt 27 statt 23 Ehrungen.

# 1.0.0-rc.14 - Lichterbaum & Schneeballkönig

Rückmeldung zu rc.13: „Läuft super. Mach bitte mit den nächsten Patches weiter.“ Nach Backstube und Werkstatt bekommen die beiden ältesten Disziplinen mehr Spieltiefe: Baum schmücken wird ein gemeinsames Ziel mit Wettlauf zum Schluss, die Schneeballschlacht bekommt Ziele und einen Gejagten.

- **Baum schmücken (neue Regeln):**
  - Seltene Kugeln liegen weiter draußen: Rot ab 17 m, Blau ab 25 m, Gold ab 40 m vom Baum (alle bis 63 m). Vorher lagen alle Farben zwischen 17 und 63 m. Punkte (10/20/35) und Häufigkeit der Farben sind unverändert.
  - **Lichterstufen:** Alle Kugeln zählen gemeinsam. Pro Stufe braucht es 6 Kugeln plus 2 je Wichtel im Raum (zu zweit 10, mit 10 Wichteln 26). Jede Stufe hängt eine neue Lichterkette mit großen Birnen und goldener Perlenschnur an den Baum, von unten nach oben.
  - Wer in dieser Runde mindestens eine Kugel gebracht hat, bekommt pro Stufe +15. Im Endspurt zählt der Bonus wie alle Punkte doppelt. Dazu gibt es Konfetti, einen Glitzerton und eine Meldung.
  - **Spitzenstern:** Die Baumspitze bleibt beim Schmücken leer. Nach der dritten Stufe taucht 40 bis 63 m entfernt der Spitzenstern auf (Fanfare, Meldung, Stern auf der Minimap).
    - Wer ihn mit E aufhebt, trägt ihn zum Baum. Dort setzt E ihn auf die Spitze: +50, Fanfare und ein Kranz aus goldenen Lichtern.
    - Lässt der Träger ihn fallen (R), wird er umgeboxt oder verlässt das Spiel, liegt der Stern dort, wo er zuletzt war.
    - Ein nicht gesetzter Stern verschwindet mit dem Rundenende. In allen anderen Phasen steht der Stern wie bisher auf der Spitze.
  - Das HUD zeigt Stufe, fehlende Kugeln, Legende und wo der Stern gerade ist. Die Hinweise führen zum Stern und mit ihm zum Baum.
- **Schneeballschlacht (neue Regeln):**
  - **Zielscheiben:** Bemalte Holzwichtel mit Zielscheibe klappen rund um den Platz hoch (8 bis 26 m vom Baum, mindestens 3 m auseinander, der Baum im Rücken der Werfer). Es sind 4, dazu eine je 4 Wichtel, höchstens 16.
    - Treffer: +5, goldener Holzwichtel (15 %) +15. Nur Bälle unter 1,75 m Höhe zählen.
    - Nach einem Treffer klappt die Scheibe um und taucht nach 1,5 s anderswo auf. Ohne Treffer steht sie 9 s, dann klappt sie weg und erscheint woanders.
    - Eine Pause hält die Standzeit an.
  - **Schneeballkönig:** Wer online ist und die meisten Disziplinpunkte hat (mindestens 30), trägt eine goldene Krone. Bei Gleichstand behält der König sie, wer offline geht, gibt sie ab.
    - Ein Treffer auf den König bringt +15 extra, also 25 statt 10. Teammitglieder bekommen weiterhin keine Punkte füreinander.
  - Treffer auf andere Wichtel bringen wie bisher 10 Punkte.
  - Das HUD zeigt jetzt auch in der Schneeballschlacht eine Tafel: Zielscheiben, Punkte und den König. Der Hinweis zeigt die nächste Zielscheibe, die Minimap Scheiben und Krone.
- **Grafik:**
  - Lichterketten mit großen, funkelnden Birnen in vier Farben und goldenen Perlen, je Stufe ein Band.
  - Spitzenstern am Boden mit aufsteigenden Funken, in der Hand des Trägers und auf der Spitze mit Lichterkranz.
  - Holzwichtel-Zielscheibe (grün oder golden mit kleinem Stern) mit Hochklappen, kurzem Nachwippen und Wegklappen. Goldene Krone über dem Kopf des Königs.
  - Der Kompatibilitätsrenderer ohne WebGL zeigt Lichterketten, Stern, Zielscheiben und Krone ebenfalls.
- **Sounds:** drei neue synthetische Effekte (Holz-Treffer, Lichterstufe, Krone), alle unter 0,5 s.
- **Ehrungen:** drei neue Kategorien, jetzt 23: Spitzenstern-Bringer, Zielscheiben-Ass, Königsjäger.
- **Technik:**
  - Neues Modul `public/plaza.js`: Texte, Hinweise, Modelle und Animationen für Baum und Schneeballschlacht. Die Zahlen kommen wie in `server.py` aus `world-layout.json` (`treefest`, `snowfight`).
  - Neue Snapshot-Felder: `treeFest` (Stufe, Bedarf, Helfer, Stern), `targets` (nur stehende Scheiben mit Alter) und `snowKing`. `Player.data()` ist unverändert.
  - Neuer Gegenstand `topstar`.
  - Der Stern auf der Baumspitze ist nicht mehr Teil des Dorfmodells. Er wird jetzt von `plaza.js` gezeichnet, damit die Spitze beim Schmücken leer bleiben kann.
  - Unraid-Template: Der Beschreibungstext nennt Lichterbaum und Schneeballkönig, die Einstellungen sind unverändert.
- **Tests:**
  - Neu: `tests/test_rc14.py` (40 Tests), `tests/plaza.test.js` (10 Tests) und `tests/plaza_network.py` mit echten WebSockets (in der CI).
  - `world_load.py` prüft zusätzlich die Schneeballschlacht mit 100 Wichteln und 16 Zielscheiben sowie den Baum mit allen Lichterstufen und dem Stern auf dem Feld.
  - `clock_boundaries.py` kennt die Standzeiten der Zielscheiben.

# 1.0.0-rc.13 - Backstube & Werkstatt

Rückmeldung zu rc.12: „Läuft super. Mach bitte mit den nächsten Patches weiter.“ Als Nächstes stand im Übergabedokument: Bäckerei und Fabrik bekommen echte Spieltiefe, mehr Stationen gegen Gedränge bei vielen Wichteln und arbeitende NPC-Wichtel.

- **Plätzchen backen (neue Regeln):**
  - Vorher: Zutaten holen, 2 Sekunden am einzigen Ofen stehen, abgeben, 15 Punkte.
  - Jetzt der Ablauf: Butter- oder Lebkuchenteig holen. An einem von drei Ausstechern Stern, Herz oder Tanne ausstechen (0,6 s). Dann das Blech in einen von drei Öfen schieben. Das Blech backt von selbst weiter, man muss nicht danebenstehen.
  - Backzeiten: ab 4 s hell, ab 6,5 s goldbraun, ab 11 s verbrannt. Zu früh herausgenommen gibt helle Plätzchen, zu spät verbrannte.
  - Jeder Bäcker hat höchstens zwei Bleche gleichzeitig im Ofen und kann nur seine eigenen herausnehmen.
  - Verzieren mit Zuckerguss oder Streuseln dauert 0,6 s. Verbrannte Plätzchen lassen sich nicht verzieren.
  - Punkte an zwei Abgaben: goldbraun 15, hell 8, verbrannt 3, verziert +5.
  - **Bestellungen:**
    - Es sind immer Bestellungen offen: 3 Stück, mit 12 Wichteln 4, dann eine mehr je weitere 12 Wichtel, höchstens 8. Zwei gleiche gibt es nie gleichzeitig.
    - Eine Bestellung erfüllt, wer Teig, Form und Verzierung genau trifft. Das bringt +20 (goldbraun) oder +10 (hell). Verbrannte Plätzchen erfüllen keine Bestellung.
    - Die älteste passende Bestellung zählt zuerst, danach kommt sofort eine neue. Höchstens 40 Punkte pro Blech.
  - **Hinweise und HUD:**
    - Die Hinweise führen Schritt für Schritt zur nächsten Station, passend zur ältesten offenen Bestellung.
    - Ein kurzer Ton erklingt, sobald ein eigenes Blech goldbraun ist.
    - Das HUD zeigt die offenen Bestellungen (✓ heißt: passt zu dem, was du trägst) und die eigenen Bleche mit Restzeit.
- **Geschenkefabrik (neue Regeln):**
  - Vorher: Spielzeug in drei Farben, zwei Packtische, Lieferung in die Zone mit der Farbe des Spielzeugs.
  - Spielzeug: vier Arten mit eigenen Modellen (Teddy, Eisenbahn, Roboter, Rakete).
  - Kaputtes Spielzeug: 15 % sind kaputt (lose Feder, Rauch, das Spielzeug wackelt). Es muss zuerst an eine der zwei Werkbänke zwischen den Bändern (1,5 s, +5).
  - Verpacken: drei Packtische mit rotem, grünem und blauem Papier (1,5 s). Der Tisch bestimmt die Papierfarbe, geliefert wird in die Zone dieser Farbe (25 Punkte).
  - **Wunschzettel:** Offene Wünsche wie „Roboter in Blau“ bringen +15. Ihre Anzahl wächst mit der Spielerzahl wie bei den Bestellungen.
- **Mehr Stationen für viele Wichtel:**
  - Bäckerei: vorher 3 Stationen, jetzt 12 (2 Teige, 3 Ausstecher, 3 Öfen, 2 Verzierungen, 2 Abgaben).
  - Fabrik: vorher 2 Packtische, jetzt 3 Packtische und 2 Werkbänke.
  - Keine zwei Stationen teilen sich die Reichweite.
- **Arbeitende NPC-Wichtel:** Die vier Fabrikwichtel winken nicht mehr nur. An jedem Band legt einer das nächste Spielzeug auf, ein anderer fängt am Ende auf, was niemand genommen hat. Sie bleiben Dekoration: Sie blockieren niemanden und verteilen keine Punkte.
- **Grafik:**
  - Neue Einrichtung in der Bäckerei: Zutatenregal mit Teigschüsseln und Mehlsäcken, Ausstechtisch mit Formen und Nudelholz, Verziertisch mit Zuckerguss, Streuseln und bunten Tuben.
  - Drei Öfen mit Feuerschein, der heller leuchtet, je mehr Bleche drin sind. Bei verbrannten Blechen steigt Rauch auf.
  - In der Fabrik: Werkbank mit Werkzeug und Lampe, Packtische mit Papierrollen in Rot, Grün und Blau.
  - Gegenstände in der Hand: Teigkugel, Blech mit den passenden Plätzchen (Farbe nach Bräunung, mit Zuckerguss oder Streuseln), Spielzeug oder Geschenk in Papierfarbe.
  - Kaputtes Spielzeug raucht und sprüht Funken.
  - Der Kompatibilitätsrenderer ohne WebGL zeigt Spielzeug, Stationen und Hinweise ebenfalls.
- **Sounds:** drei neue synthetische Effekte (Blech-Klappern, Bestellglocke, Reparatur), alle unter 0,5 s.
- **Ehrungen:** drei neue Kategorien, jetzt 20: Meisterbäckerei (Bestellungen), Wunscherfüller (Wünsche), Reparatur-Genie (Reparaturen).
- **Technik:**
  - Neues Modul `public/workshop.js`: Gegenstände, Namen, Backzeiten, Punkte, Hinweise, HUD-Texte, Modelle und die Fabrikwichtel. Die Zahlen kommen wie in `server.py` aus `world-layout.json`.
  - Weltdaten (`scripts/make_world.py`): neue Einrichtung und Stationen, alle Zahlen unter `bakery` und `factory`.
  - Gegenstände sind weiterhin Zeichenketten: `dough-<teig>[-<form>]`, `cookie-<teig>-<form>-<bräunung>[-<verzierung>]`, `toy-<art>[-broken]`, `gift-<papier>-<art>`.
  - Fließband-Zeilen im Snapshot haben zwei neue Felder (Art, kaputt). Neu ist das Snapshot-Feld `orders`, `progress` zeigt in der Bäckerei die eigenen Bleche. `Player.data()` ist unverändert.
  - Eine Pause friert die Öfen ein.
  - Unraid-Template: Der Beschreibungstext nennt Backstube und Werkstatt, die Einstellungen sind unverändert.
- **Tests:**
  - Neu: `tests/test_rc13.py` (27 Tests), `tests/workshop.test.js` (15 Tests) und `tests/workshop_network.py`. Der Netzwerktest läuft mit echten WebSockets und gehört zur CI.
  - `world_load.py` prüft zusätzlich eine volle Bäckerei: 100 Wichtel, 200 Bleche, 8 Bestellungen.
  - Angepasst, nicht abgeschwächt:
    - `test_game.py`, `test_world_expansion.py` und `world_network.py` prüfen jetzt die neuen Abläufe statt der alten.
    - `clock_boundaries.py` kennt die Backzeiten.
    - `ui_isolated.py` nutzt das neue Spielzeugformat.

# 1.0.0-rc.12 - Siegerehrung & Schneemann

Rückmeldung zu rc.11: „Okay, das läuft alles super. Wie können wir das noch verbessern?“ Gewählt wurde „Siegerehrung + Schneemann“: ein richtiges Finale mit Podest und eine Schneemann-Disziplin mit Spieltiefe statt der alten Sammelschleife. Dazu kommt eine kleine Sternebewertung der Disziplinen im Finale.

- **Siegerehrung (neu):**
  - Am Ende jeder Partie (Zeit abgelaufen oder „Beenden“ durch den Gastgeber) versammeln sich alle Wichtel am Weihnachtsbaum. Südlich des Baums steht dafür dauerhaft ein dreistufiges Podest mit Ziffern und rotem Teppich; man kann wie auf Bänke daraufspringen.
  - Die Plätze 1–3 stehen auf ihren Stufen und schauen zum Publikum. Gleichstand teilt sich einen Platz (Wettkampf-Rangfolge: zweimal Platz 1, dann Platz 3); höchstens zwei Wichtel pro Stufe, genannt werden alle. Wer offline ist, wird genannt, steht aber nicht oben. Ohne Punkte gibt es kein Podest.
  - Alle anderen stellen sich in Reihen vor dem Podest auf, die Bestplatzierten vorne in der Mitte. Freie Plätze werden geprüft, auch für 100 Wichtel.
  - Ablauf in 26 Sekunden: 7 s Platz 3, 10,5 s Platz 2, 14 s Sieg (jeweils Fanfare, Konfetti und Pokal in Bronze, Silber oder Gold in der Hand), 18 s Teamsieg, 21 s Ehrungen, 26 s „Danke fürs Mitspielen!“. Ein Banner oben zeigt den jeweiligen Schritt.
  - Ab dem Sieg gibt es knapp eine halbe Minute Feuerwerk über dem Baum: 56 Raketen in fünf Farben, für alle gleich (aus der Zeit berechnet), mit räumlichem Knall.
  - Eine Kamerafahrt zeigt erst das Publikum, dann jeden Platz aus der Nähe und schwenkt zum Schluss hinauf zum Feuerwerk. Maus bewegen oder laufen gibt die Kamera frei.
  - Die Gewinner bleiben während der Ehrung auf ihrer Stufe stehen und können jubeln (Emote 3), das Publikum kann klatschen und jubeln.
  - „Gesamtwertung zeigen“ überspringt die Ehrung. Der Gastgeber hat im Banner zusätzlich „Neue Partie vorbereiten“ und kann wie bisher sofort neu starten.
- **Ehrungen (neu):** Der Server zählt während der Partie mit: weitester Wurf, schnellste Schlittenrunde, Schneeball-Treffer, Baumkugeln, Plätzchen, Geschenke, fertige Schneemänner, höchster Schneemann, Sterne, richtige Quizantworten, Rundlauf-Kontrollpunkte, Treffer am Krampus, Box-Treffer, Glöckchen, Hupen, Emotes und Geschenke vom Weihnachtsmann. Im Finale stehen die Besten jeder Kategorie mit Symbol in der Gesamtwertung (bis zu vier Namen bei Gleichstand), die ersten drei werden in der Siegerehrung angesagt. Eine Pause zählt nicht in die Schlittenrunde.
- **Sternebewertung (neu, klein):** In der Gesamtwertung kann jeder jede gespielte Disziplin mit 1–5 Sternen bewerten. Die letzte Stimme zählt; Durchschnitt und Anzahl der Stimmen stehen daneben. Der Ergebnisexport (JSON) enthält Podest, Ehrungen und Bewertungen. So sieht der Gastgeber nach der Feier, welche Spiele ankamen.
- **Neue Regeln für „Schneemann bauen“:**
  - Vorher: Schnee holen und zum Schneemann tragen, 10 Punkte je Lieferung. Jetzt baut jeder echte Schneemänner.
  - Im Tiefschnee mit E eine Schneekugel anfangen (Ø 60 cm), am Schneehaufen gibt es eine größere (Ø 90 cm). Wer sie durch den Tiefschnee rollt, lässt sie wachsen (die Fläche wächst mit der Strecke), bis Ø 2,20 m. Große Kugeln sind schwer: bis zu 35 % langsamer.
  - Kein Tiefschnee auf dem Dorfplatz, auf den geräumten (hellblauen) Wegen, auf dem Eis und in den Häusern. Bild und Server nutzen dafür dieselbe Wegeliste.
  - Ab Ø 1,40 m lässt sich die Kugel als Fuß abstellen (mit 2,4 m Abstand zu anderen Schneemännern, höchstens 80 je Runde). Darauf kommen zwei weitere Kugeln, jede mindestens 20 cm kleiner im Durchmesser als die darunter und mindestens Ø 80 cm groß. Mehrere Wichtel können an einem Schneemann bauen.
  - Punkte gibt es erst für den fertigen Schneemann: je eigener Kugel 40 × Radius³ (Radius in Metern), dazu 15 für jeden Beteiligten. Beispiel Ø 160/120/90 cm: 20 + 9 + 4 + 15 = 48. Ein Riesenschneemann (Fuß ab Ø 1,90 m) bringt 10 extra und wird angesagt.
  - Der große Schneemann heißt jetzt „Herr Frost“ und gibt Deko: Nase, Hut und Schal, 5 Punkte je Teil an einem fertigen Schneemann.
  - Hinweise zeigen Größe in Zentimetern, ob die Kugel passt und was als Nächstes geht. Mit R lässt man die Kugel fallen. Zur nächsten Runde verschwinden alle Schneemänner.
  - Fortschritt im HUD: Kugelgröße und Zahl der fertigen Schneemänner; Schneemänner erscheinen auf der Minimap.
- **Sounds:** drei neue synthetische Effekte (Fanfare, Feuerwerk, Kugel aufsetzen), alle unter 0,5 s. Der Weihnachtsmann jubelt im Finale neben dem Podest.
- **Technik:**
  - Neues Modul `public/festive.js`: Ablauf und Texte der Siegerehrung, Kamerafahrt, Feuerwerk, Schneemann-Modelle und -Hinweise sowie die Schneeregeln (identisch zu `server.py`).
  - Weltdaten (`scripts/make_world.py`): Podest, geräumte Wege und alle Schneemann-Zahlen; die Station „snowman“ heißt „Herr Frost“.
  - Snapshot: neue Raumfelder `snowmen` und `ceremony`, `progress` für den Schneemann. Neuer Befehl `{t:'rate', game, stars}`. `Player.data()` ist unverändert.
  - Der Kompatibilitätsrenderer ohne WebGL zeigt Podest, Pokale, Schneemänner und Feuerwerk ebenfalls.
  - Unraid-Template: Der Beschreibungstext nennt die Siegerehrung; Einstellungen unverändert.
- **Tests:**
  - Neu: `tests/test_rc12.py` (38 Tests), `tests/festive.test.js` (9 Tests), `tests/festive_network.py` (echte WebSockets: Schneekugel rollen, gemeinsame Schneemänner, Podest, Pokal, Bewertungen, Export; läuft in der CI).
  - Angepasst, nicht abgeschwächt: `test_game.py` prüft statt der alten 10-Punkte-Lieferung die neuen Schneemann-Regeln; `test_rc8.py` und `market.test.js` kennen das Podest als neues überspringbares Hindernis; `clock_boundaries.py` kennt die neuen Zeitkonstanten.

# 1.0.0-rc.11 - Nordwiese

Rückmeldung zu rc.10: „Das ist ja immer noch alles recht simpel. Cool wäre noch mehr Weihnachtlichkeit. Ein Weihnachtsmann, ein Schlitten mit Rentieren, vielleicht auch als Wettrennen, Tannenbaum-Weitwurf wäre cool.“ rc.11 erweitert das Dorf nach Norden um die **Nordwiese** und bringt zwei neue Disziplinen sowie den Weihnachtsmann.

- **Nordwiese (neues Gelände):**
  - Die Karte reicht jetzt bis z = 118 statt 53 (136 × 171 statt 136 × 106 Spieleinheiten). Durch einen Torbogen „NORDWIESE“ hinter dem Dorf geht es auf die Wiese; Zaun, Wald, Berge und Schneefall wurden mit nach Norden verlegt.
  - Ovale Schlittenbahn (2 Geraden à 68 m, Kurvenradius 21 m, 6,5 m breit, 268 m Runde) mit rot-weißen Randsteinen, Spurrillen, Schneewall in den Kurven und auf der Gegengeraden, 16 Toren mit Lichterbögen, karierter Start-/Ziellinie und vier goldenen Turbo-Feldern mit leuchtenden Pfeilen.
  - Im Innenfeld der Wurfplatz für den Tannenbaum-Weitwurf: rote Abwurflinie, Seitenlinien, Weitenmarken alle 10 m mit Schildern und drei Tannenstapel.
  - Die Minimap schaltet auf der Wiese auf eine eigene Karte um (Bahn, Ziellinie, Wurflinie, nächstes Tor, Weihnachtsmann).
- **Weihnachtsmann:**
  - Steht mit seinem großen Schlitten (Geschenkesack, fünf Rentiere, vorne Rudolph mit leuchtender Nase) am Eingang der Nordwiese und winkt.
  - In Lobby und Vorbereitung gibt er jedem Wichtel mit E ein Geschenk, höchstens alle 45 Sekunden pro Wichtel (mit Glöckchenklang). Mit vollen Händen bittet er, erst etwas abzulegen.
  - 6 Sekunden vor jedem Geschenkeregen hebt er mit dem Schlitten ab, fliegt in 14 Sekunden mit Sternenspur tief über den Dorfplatz und verschwindet wieder. Während des Fluges ist sein Platz leer.
  - Beim Schlittenrennen schwenkt er im Countdown die Zielflagge, beim Weitwurf steht er als Schiedsrichter an der Linie.
- **Neue Disziplin „Rentierschlitten-Rennen“:**
  - Alle Wichtel starten aus einer Startaufstellung (7 pro Reihe) hinter der Ziellinie; 3 Sekunden Countdown „3 – 2 – 1 – LOS“, vorher steht jeder Schlitten. Eine Pause hält den Countdown an.
  - Steuerung: W = Gas, A/D = lenken, Shift = schneller. Der Schlitten hat Schwung und Bodenhaftung statt sofortiger Richtungswechsel; die Kamera fährt hinterher.
  - Neben der Bahn bremst der Tiefschnee auf 55 %. Ein Turbo-Feld gibt 1,4 Sekunden lang 40 % mehr Tempo.
  - Punkte: 5 je Tor in der richtigen Reihenfolge, 20 zusätzlich je Runde. Nach 8 Runden: Zielbonus 60/50/40/30/25/20 für die Plätze 1–6, danach 15. Ehrenrunden zählen weiter, die letzten 30 Sekunden doppelt wie überall.
  - HUD: Runde, Tor und Platz; Torhinweis „➜ TOR k“ über dem nächsten Tor; Schlitten mit zwei Rentieren und sitzendem Wichtel. Weit entfernte Schlitten werden vereinfacht gezeichnet (Bildrate).
  - Kein Springen, Boxen oder Schubsen während des Rennens.
- **Neue Disziplin „Tannenbaum-Weitwurf“:**
  - Alle stellen sich hinter der Abwurflinie auf. Tanne am Stapel mit E holen, F oder Maustaste gedrückt halten und loslassen. Die Kraftanzeige pendelt (voll nach 0,8 s, danach wieder schwächer).
  - Weite 8–42 m, mit Anlauf (sprinten beim Loslassen) bis 47 m. Gewertet wird ab der roten Linie in Metern. Übertreten oder Landung außerhalb des Feldes zählt nicht.
  - Die Tanne fliegt im Bogen und überschlägt sich, landet mit „Plumps“ und bleibt kurz mit Weitenschild liegen. Ein Rundenrekord ab 25 m wird angesagt.
  - Punkte: jede gültige Weite zählt (Summe aller Würfe); die Bestweite steht im HUD.
- **Rundenplan:** Elf Disziplinen. „Klassisch + Abwechslung“ beginnt jetzt mit Baum schmücken, Schlittenrennen, Geschenkefabrik, Schneeballschlacht, Tannenbaum-Weitwurf und Plätzchen backen. Schneemann, Eis-Arena, Rundlauf, Sternenschatzsuche und Quiz folgen in längeren Partien; ab einer Stunde kommen alle elf vor. Zufallsauswahl und eigene Auswahl enthalten die neuen Spiele ebenfalls. Alle vier Spieldauern bleiben.
- **Sounds:** fünf neue synthetische Effekte (Schlittenglocken, Turbo, Wurf, Aufprall, Zielfanfare), alle unter 0,5 s.
- **Technik:**
  - Neue Module `public/nordwiese.js` (Bahn- und Wurfmathematik, identisch zu `server.py`) und `public/santa.js` (Weihnachtsmann, Rentiere, Schlitten, Tanne als prozedurale Teilmodelle).
  - Der Kompatibilitätsrenderer ohne WebGL zeigt Bahn, Schlitten, Weihnachtsmann und Tannen ebenfalls.
  - Die Schlittenbewegung wird im Client vorhergesagt wie auf dem Server (`sleighVelocity` in `motion.js`).
  - Unraid-Template: Der Beschreibungstext nennt elf Minispiele; Einstellungen unverändert.
- **Tests:**
  - Neu: `tests/test_rc11.py` (22 Tests), `tests/nordwiese.test.js` (8 Tests), `tests/nordwiese_network.py` (echte WebSockets: Startaufstellung, Countdown, Torpunkte, Turbo, Tanne holen und werfen, Geschenk und Flug des Weihnachtsmanns; läuft in der CI).
  - Angepasst, nicht abgeschwächt: `test_game.py` erwartet als zweite Runde `GAMES[1]` statt fest „Plätzchen“; `test_rc8.py` räumt vor den Marktstand-Tests die zufälligen Geschenke weg (ein Geschenk direkt am Stand wurde sonst zuerst aufgehoben); `motion.test.js` und `winter.test.js` prüfen die neuen Kartengrenzen; `clock_boundaries.py` kennt die neuen Zeitkonstanten.

# 1.0.0-rc.10 - Look & Feel

Rückmeldung zu rc.9: „Es wirkt alles sehr billig.“ rc.10 ändert keine Spielregeln, sondern das Aussehen von Oberfläche und Welt. Vorher/Nachher: `preview/rc9-lobby-before.jpg`, `preview/rc10-lobby.jpg`, `preview/rc10-village.jpg`.

- **Oberfläche:**
  - Zwei runde Open-Source-Schriften: Fredoka für Überschriften und Knöpfe, Nunito für Text. Beide stehen unter der SIL Open Font License 1.1, werden wie Babylon beim Docker-Build aus NPM kopiert (`@fontsource-variable/*` 5.3.0, nur lateinischer Zeichensatz, zusammen 69 KB) und lokal ausgeliefert. Ohne sie greifen die Systemschriften.
  - Einheitliche Gestaltung aller Panels: dunkelblaues Glas mit feiner Lichtkante, größere Rundungen, weiche Schatten. Echte Glasunschärfe nur auf „Hoch“, weil sie über dem 3D-Bild GPU-Zeit kostet.
  - Goldene Hauptknöpfe, eigene Auswahlfelder mit Pfeil, helle Tastenkappen in der Steuerungshilfe.
  - Oben links ein kompakter Kopf: Logo, Spielerzahl, Grafik, Ton und Musik in einer Zeile; FPS und Ping klein darunter.
  - Gastgeber-Panel breiter: „Klassisch + Abwechslung“ und „Automatisch (ab 4 Wichteln)“ werden nicht mehr abgeschnitten.
  - Steuerungshilfe als zwei- bzw. dreispaltiges Raster. Sie klappt nach 75 Sekunden im Raum von selbst ein; „Steuerung zeigen/ausblenden“ schaltet um und merkt sich die Wahl. Mausfang, Maus-Optionen und Emote-Knöpfe bleiben immer sichtbar.
  - Gesamtwertung mit Gold-, Silber- und Bronzeabzeichen. Aufgabenkarte mit hervorgehobenem Ziel. Namensschilder als Pillen, Stationen als Schilder, das aktuelle Ziel in Gold.
  - Startkarte mit plastischem Schriftzug, Sternenglanz und Trennlinie, Hinweise und Popups im selben Stil. Die Panels gleiten beim Betreten des Raums kurz herein (nicht bei reduzierter Bewegung).
- **Licht und Bild (Babylon):**
  - Farbkorrektur mit neutralem Tone-Mapping (Khronos PBR Neutral), mehr Kontrast und +22 Sättigung. Heller Schnee clippt nicht mehr.
  - Dämmerung als kräftige „blaue Stunde“ statt Pastell-Lila: kühles Himmelslicht, warme tiefe Sonne, blauvioletter Dunst. Nacht und Tag etwas klarer.
  - Lichterketten leuchten jetzt in ihrer Farbe. Babylons Glow-Ebene kennt nur die Emissionsfarbe, deshalb strahlte vorher jede Lampe weiß. Die Lampen werden für den Glow jetzt mit ihrem eigenen Material gezeichnet; kräftige Farben bekommen zusätzlich mehr Sättigung. Der Glow ist enger, Fenster verschwimmen nicht mehr zu großen weißen Flecken.
  - Lichthöfe um Laternen und Stern waren seit rc.7 unsichtbar: Den Flächen fehlten Texturkoordinaten, die Textur wurde an einer durchsichtigen Ecke gelesen. Behoben.
  - Neu: warme Lichtkegel im Schnee unter jeder Laterne, um den Baum und vor den Werkstatttüren (Dämmerung und Nacht).
  - Nordlicht als weicher Vorhang (unten hell, nach oben und zu den Enden ausblendend) statt eines hartkantigen Bandes.
  - Schneeflocken sind rund. Die bisherigen 5,5-cm-Würfel lagen wie Würfel im Schnee.
- **Welt und Wichtel:**
  - Der Dorfplatz ist ein Kopfsteinpflaster in Ringen mit Schnee in den Fugen und zwei Ziegelbändern statt großer heller Fliesen.
  - Neuer Weihnachtsbaum: fünf gezackte Etagen in zwei Grüntönen, Schnee auf den Astspitzen, dunkle Unterseite, goldenes Band in vier Windungen, eine bunte Kugel unter jeder Astspitze, 70 warme Lichter entlang des Bandes und ein facettierter Stern. Die gesammelten Baumkugeln sitzen jetzt auf der Oberfläche statt davor (Hülle wie bisher).
  - Wichtel runder: Hosen, Fellstulpen und gebogene Stiefel mit Goldbommel statt gestapelter Quader. Mantel mit weichem Fellsaum und Kragen. Umhang und Schürze rund. Haare am Hinterkopf (sonst sah man von hinten eine kahle Kugel) und Augenbrauen. Weiterhin 53 geteilte Modelle und 4.608 Kombinationen.
- **Tests:**
  - Neu: `tests/look.test.js` (7 Tests): Pflaster flach und unter Kontaktschatten und Fußspuren, alte Fliesen weg; Baumhülle passt zu den Kugelplätzen; farbige Lichter; Paletten gesättigt und im Lichtbudget; Haare und keine Kastenformen (die rc.9-Modelle scheitern mit 22–100 % flachen Kastenflächen); lokale Schriften mit Lizenz; alle HUD-Bedienelemente und alle 19 Tastenbelegungen.
  - `browser_smoke.py`: beide Schriften geladen, Steuerung ein- und ausklappen samt Speicherung, Emotes bleiben sichtbar, Lichthof- und Lichtkegel-Flächen haben Texturkoordinaten, Nordlicht mit Verlauf, Tone-Mapping aktiv, Medaillen in der Rangliste.
  - Workflow: Der Image-Test lädt beide Schriften und ihre Lizenztexte aus dem fertigen Container.

# 1.0.0-rc.9 - Teamgeist

- **Teams:** Der Gastgeber wählt in der Lobby zwischen Automatisch, Aus, 2 und 4 Teams.
  - Automatisch ist der Standard: unter 4 Wichteln keine Teams, unter 12 Wichteln zwei Teams, sonst vier Teams.
  - Es gibt nie mehr Teams als Spieler online. Bleiben weniger als zwei Teams übrig, ist die Teamwertung aus.
  - Verteilung beim Start: gemischt und ausgeglichen (Rote Zipfel, Grüne Tannen, Blaue Eiszapfen, Goldene Sterne).
  - Nachzügler kommen ins kleinste Team, bei Gleichstand ins Team mit weniger Punkten. Ein Reconnect behält das Team.
  - Teamwertung je Runde: Durchschnitt der Rundenpunkte (100–1000) der Mitglieder. So zählt die Teamgröße nicht. Die Einzelwertung bleibt unverändert.
  - Anzeige: Teamleiste über der Gesamtwertung, Abzeichen in Rangliste und Namensschildern, farbiger Ring unter den Füßen, Minimap in Teamfarben.
  - Rundenergebnis mit Teamzeilen. Im Finale wird der Teamsieg verkündet, auch ein geteilter. Er steht auch im JSON-Export (`teams`, `team` je Ergebnis).
  - Schneeballtreffer auf das eigene Team zählen nicht.
- **Streunender Krampus:** Er erscheint in Lobby und Vorbereitung, das erste Mal nach 70–130 s, danach alle 160–260 s.
  - Er steigt an einem der vier Waldrand-Verstecke in der Nähe eines zufälligen Wichtels aus dem Schnee und brüllt (räumlicher Ton).
  - 50 s lang jagt er den nächsten Wichtel in 26 m Sichtweite. Die Wegfindung führt um Häuser und Zäune (Rastersuche mit 1,5 m Zellen).
  - Tempo 6,8: Wer sprintet (9), entkommt; wer geht (6), wird erwischt.
  - Wer erwischt wird, fällt 1,3 s um, lässt Gehaltenes fallen und ist danach 5 s geschützt. Es gibt keinen Punktabzug.
  - Sicher sind Häuser, Bänke und alle, die den Krampus abgeschaltet haben.
  - Schneebälle vertreiben ihn (Treffer im Radius 1,25 m). Nötig sind 5 Treffer plus 1 je 8 Wichtel. Dann flieht er, verliert fünf Geschenke, und wer am meisten getroffen hat, wird angekündigt.
  - Beim Start einer Disziplin verschwindet er.
  - Anzeige: Statusleiste mit Trefferzähler, roter Punkt auf der Minimap, Warnhinweis bei Verfolgung, eigener Fang-Sound. In Babylon läuft der vorhandene 3D-Krampus mit Lauf- und Rutenanimation durchs Dorf.
- **Krampus-Abschaltung:** Die persönliche Einstellung „Krampus-Überraschungen deaktivieren“ geht jetzt auch an den Server (`prefs`). Wer sie gewählt hat, wird weder gejagt noch privat erschreckt. Der streunende Krampus ist dann unsichtbar und stumm. Nur die Statuszeile meldet ihn mit „(für dich ausgeblendet)“, und Stürze anderer Wichtel bleiben sichtbar.
- **Schlussspurt:** Die letzten 30 s jeder Disziplin zählen doppelt. Alle Disziplinpunkte laufen dafür über `Room.gain`. Dazu kommen ein Banner, ein Hinweis im Phasentext und ein Ton.
- **Skalierung:** Die Zahl der Sterne in der Eis-Arena (24–48) und der Schatzsuche (32–64) wächst mit der Spielerzahl.
- **Korrektur Zeitgrenzen:** Alle 30 Abklingzeiten und Lebensdauern im Server werden jetzt als feste Endzeitpunkte verglichen (`t < start + d`), nicht als verstrichene Zeit (`t - start < d`).
  - `(t+3)-t` kann in Gleitkomma knapp unter 3 liegen. Je nach Stand der Systemuhr lief dann ein Emote bei genau 3 s noch, oder die Partyhupe war noch gesperrt.
  - So scheiterte der Actions-Lauf auf `main` nach dem rc.9-Merge an `test_cosmetics` und der erste Korrekturlauf an `test_chaos` (Hupe).
  - Der Fehler steckte seit v1.0 im Code und hatte mit rc.9 nichts zu tun.
  - Neue Regressionstests in `tests/test_rc9.py`: `EmoteClockBoundaries` (3) und `CooldownDeadlines` (2, inklusive einer Prüfung, dass keine solche Rechnung mehr im Server steht).
  - Neu ist auch `tests/clock_boundaries.py`, ebenfalls in der CI: Es führt alle Unit-Tests bei 46 gezielt ungünstigen Uhrwerten aus.
- **Snapshot:** Die Spielerdaten haben ein Feld mehr (Index 27: Team). Neue Raumfelder: `teamMode`, `teams`, `teamRound`, `finalTeams`, `krampus`, `stretch`. Ältere Clients ignorieren sie.
- **Tests:**
  - 18 Python-Tests (`tests/test_rc9.py`) und 5 JavaScript-Tests (`tests/teams.test.js`).
  - Neuer Netzwerktest `tests/team_network.py`, auch in der CI.
  - Der Browser-Rauchtest spielt mit zwei Teams. Er prüft Teamleiste, eigenes Team, Ringe und dass die Teamleiste auch bei fünfstelligen Punkten nicht überläuft.
  - CI prüft zusätzlich die Syntax von `teams.js`.
  - Gleiches Image, gleiche Ports, kein neues Unraid-Template.

# 1.0.0-rc.8 - Dorfleben

- Maus: Babylons Szene hing sich beim Erzeugen selbst an die Eingaben und brach `pointerdown` ab. Dadurch kamen `mousedown`/`mouseup` und `mousemove` bei gedrückter Taste nie an: kein Mausfang per Klick, kein Klick-Werfen, kein Ziehen. Die Szene-Eingabe ist jetzt abgekoppelt. Klick ins Bild fängt die Maus. Ziehen mit linker oder mittlerer Taste dreht die Kamera auch ohne Mausfang. Ausreißer in `movementX/Y` werden gefiltert. Ein Fehlschlag wird nur gemeldet, wenn die Maus nach dem Ersatzversuch wirklich frei ist.
- Tastatur über Fernwartung (`input.js`): Sofort-Tipps (keydown und keyup in derselben Millisekunde, Wiederholung alle 15–35 ms) gelten beim Laufen als gehalten. Echte Loslasser wirken sofort.
- Boxen: Laufzeitausgleich über eine kurze Positionsspur je Spieler (Treffer auch dort, wo der Gegner vor 0,1–0,2 s stand), Reichweite 2,6 m, breiterer Kegel, Drehung zum Getroffenen, Rückstoß vom Angreifer weg. Der eigene Schlag wird sofort animiert. Hinweis, wenn Q während einer Disziplin nichts tut.
- Marktstände (`market.js`): Kakao (+20 % Tempo), Lebkuchen (+30 % Sprungkraft), Überraschungsgeschenk. Je 12 s, 25 s Wartezeit, nur Lobby und Vorbereitung, endet beim Disziplinstart. Waren auf den Theken, Standschilder, Hinweis und Toast, eigener Ton. Die Vorhersage berücksichtigt das Kakao-Tempo.
- Niedrige Hindernisse: Bänke lassen sich überspringen und betreten, Zäune nur mit hohem Sprung. Gleiche Regel in Server und Client-Vorhersage; Wände, Fließbänder und Stände bleiben fest.
- Acht versteckte goldene Glöckchen (`world-layout`: `bells`). Eines hängt nur per Sprung oder von der Bank erreichbar. Fundzähler, Ankündigung und 🔔 vor dem Namen bei allen acht.
- Geschenkeregen: alle 2,5–4 Minuten in Lobby und Vorbereitung bis zu zehn Geschenke auf dem Dorfplatz, die sichtbar vom Himmel fallen. Die 40-Geschenke-Grenze bleibt.
- Dorfmusik: zwei ruhige, eigens erzeugte Stücke für Lobby und Vorbereitung, leiser als die Wettkampfmusik. Atemwölkchen vor den Gesichtern (Mittel und Hoch).
- Spielerdaten im Snapshot um vier Felder erweitert (Leckerei, Restdauer, Stand-Wartezeit, Glöckchen-Maske). Ältere Clients ignorieren sie.
- `scripts/make_world.py` schreibt immer UTF-8 (unter Windows entstand sonst cp1252).
- Neue Tests: 24 Python (`tests/test_rc8.py`), 16 JavaScript (`tests/input.test.js`, `tests/market.test.js`, `tests/breath.test.js`). Der Browser-Rauchtest prüft echte Maus-Ereignisse (Ziehen dreht die Kamera, Klick fängt die Maus oder erklärt den Fehlschlag). Er prüft die Mützen beider Wichtel jetzt auf Grafik „Mittel“: Auf „Niedrig“ lag der zufällig gesetzte Gast in etwa 40 % der Läufe außerhalb der Detailreichweite und der Test scheiterte. Vermutlich war das auch der nicht näher protokollierte Ausreißer im rc.7-Protokoll. CI prüft zusätzlich die Syntax von `input.js` und `market.js`. Gleiches Image, gleiche Ports, kein neues Unraid-Template.

# 1.0.0-rc.7 - Winterzauber

- Babylon-Atmosphäre (`atmosphere.js`): Farbverlauf-Himmelskuppel je Tageszeit mit Sonnenschein, neu abgestimmte Licht-Paletten (Licht-Budget verhindert überstrahlten Schnee), Echtzeitschatten per PCF auf Mittel (1024) und Hoch (2048) mit kamerafolgendem, texelgerastertem Schattenausschnitt, Vignette und Kontrast. Niedrig bleibt ohne Schatten und Glow.
- Fenster, Lampen, Baumstern und Lichterketten als ungeschattetes Leucht-Mesh mit tageszeitabhängiger Helligkeit, Glow und additiven Lichthöfen. Behebt in rc.6 kaum sichtbare Festbeleuchtung und Mondsichel (ungeleuchtete Materialien ohne Emissive-Farbe).
- Schattierte Schneedecke mit Verwehungen außerhalb des Zauns (Spielfläche bleibt exakt flach), geschichteter Schneefall mit Wind, Fußspuren im Schnee (nicht drinnen, auf dem Eis oder in der Luft; Budget je Qualitätsstufe).
- 3D-Krampus (`krampus.js`) für die private Überraschung: prozedurales Modell, 2,7-s-Ablauf (aus dem Schnee steigen, brüllen, weglaufen), Platzierung mit Sichtlinienprüfung vor der eigenen Kamera, Schneewolke, Kamerawackler (respektiert reduzierte Bewegung), rote Randblende statt SVG im Babylon-Renderer. Aufgenommenes Gebrüll (`public/audio/krampus-roar.mp3`) mit synthetischem Fallback. Serverlogik, Abstände und Opt-out unverändert.
- Musik (`music.js`): zwei abwechselnde, überblendete Wettkampfstücke über den gemeinsamen AudioContext, Ducking beim Krampus, eigener Lautstärkeregler in Startmenü und HUD (gespeichert). Ton aus schaltet auch die Musik ab.
- Quiz: Pool von 12 auf 113 Fragen (die ersten 12 unverändert), Auswahl ohne Wiederholung innerhalb einer Partie mit Nachfüllen, gemischte Antwortreihenfolge je Frage (Wertung nach angezeigter Position), neues Snapshot-Feld `quizReveal` mit der Lösung der vorherigen Frage, Lösungs-Toast mit „Richtig/Leider falsch“.
- `sfx.js`: aufgenommene Samples werden nur einmal geladen und über denselben räumlichen Bus abgespielt.
- Optionaler Debug-Zugriff `?debug` (`globalThis.nordpolDebug`) für Browser-Prüfungen; ohne Parameter nicht vorhanden.
- Neue Tests: 4 Python (`tests/test_winter.py`), 7 JavaScript (`tests/winter.test.js`). CI prüft zusätzlich die Syntax der drei neuen Module. Gleiches Image, gleiche Ports, kein neues Unraid-Template.

# 1.0.0-rc.6 - Quality & Feel

- Pointer Lock, einstellbare Maussteuerung, Zoom, Kamera-Kollision und Fokus-/Menübereinigung der Eingaben.
- Weichere Wichtelgeometrie, Lauf-/Sprint-/Trefferbewegungen und Waffenrückstoß, neue Schnee- und Trefferpartikel, Kontaktschatten, zusätzliche Fassaden- und Himmelsdetails, optionales Glow.
- Eigener Krampus-Sound mit Knurren und Rasseln; Schreck-Animation, Tonpräferenz und Opt-out respektiert.
- Punktefeedback, Rundenbanner, automatisch registrierte Lauf-Checkpoints und träge Eissteuerung.
- Einmal je Raum komprimierte Gzip-Snapshots mit Legacy-Fallback; erweiterte Kamera-, Mechanik-, Kompressions- und Voice-Tests. Bestehende GitHub-/Unraid-Konfiguration kompatibel.

# 1.0.0-rc.5 - Bonk & Bounce

- 15 selbst erzeugte, räumlich lokalisierte Web-Audio-Effekte; unterscheidbare Waffensounds, Treffer und Konfetti.
- Q: Boxen mit serverseitiger Reichweite, Blickrichtung, Sichtlinie, Treffer-Cooldown, kurzzeitiger Knockdown-Animation und Wiederaufstehen; Rechtsklick schubst weiterhin.
- H: Überraschungsgeschenke mit drei zufälligen Ergebnissen, J: Partyhupe, vier erreichbare Sprungbretter.
- Stummschaltbare Spielsounds getrennt vom Voice-Chat. Standardaktivierung bei Benutzerinteraktion und gespeicherte Präferenz.
- Neue Unit-, Netzwerk-, Last- und Chromium-Web-Audio-Tests; GitHub-Pipeline um diese Prüfungen erweitert. Kein neues Unraid-Template nötig.

# 1.0.0-rc.4 - Social & Chaos

- Separater selbst gehosteter Voice-Relay mit Push-to-talk, Mikrofon-Freigabe, individueller und globaler Stummschaltung, Sprechindikatoren und bounded buffering.
- Globaler Raumchat mit Rate-Limit, begrenztem Verlauf und Reconnect.
- 4.608 serverseitig zufällig zugewiesene Outfit-Kombinationen, 12 Emotes.
- 12 reservierbare Sitzplätze, drei verteilte Spielzeuge, Munition, Konfetti-Effekte und private Krampus-Überraschung mit Opt-out.
- Neuer optionaler `VOICE_MAX_TALKERS`, gleicher Docker-Port und Image-Name.
- Netzwerk-/Voice-Lasttests und verpflichtender Browser-Mikrofontest in CI.

## v1.0.0-rc.3 – Winter Village & Workshop

- 136 × 106 Welt, neue Wege, Marktstände, Wald, acht Gebäude, zwei betretbare Innenräume, gemeinsame Layoutdaten.
- Durchgehende Wand-/Möbelkollision und segmentbasierte Bewegungsprüfung; keine Punkte oder Treffer durch Wände.
- 40–120 verteilte Weihnachtskugeln (10/20/35 Punkte), geteilte Pickups, zufälliges Wiedererscheinen, tatsächliche Farben am Baum.
- Zwei serverseitig bewegte Fließbänder, drei unterschiedliche Spielzeugmodelle, zeitgesteuertes Verpacken und farblich passende Abgabe.
- Innenraum-Bäckerei mit zweisekündigem Backvorgang, acht Checkpoints, größere Minimap und Zielhinweise.
- Neue Dächer, Innenbeleuchtung, Holzverkleidungen, Lichterketten, NPC-Wichtel. Die Dächer blenden im Babylon-Renderer aus, sobald man das Gebäude betritt.
- Neue Wegfindungs-, Kollisions-, Spielregel-, WebSocket- und CI-Browserregressionstests. rc.2-Uhrfix und alle vier Spielzeiten bleiben erhalten.

# Changelog

## 1.0.0-rc.2 – Clock hotfix

- Partie-, Phasen- und Quizzeit intern in ganzzahligen Mikrosekunden; keine Rundungssekunde mehr durch Pause/Fortsetzen.
- Fünf neue deterministische Regressionstests, inklusive 200 wiederholter Pausen, exakter Übergänge und aller vier Spieldauern.
- Keine Änderung am GitHub-Workflow, Unraid-Template, Image-Namen oder Netzwerkprotokoll.

## 1.0.0-rc.1 – Winter Wonderland / Chaos / Olympics / Party / Scaling / Polish

- Neun Disziplinen: Rundlauf, Schatzsuche, Weihnachtsquiz zusätzlich zu den bisherigen sechs.
- Gastgeber: klassische, zufällige oder eigene Disziplinfolge, Pause/Fortsetzen, Raumsperre, Spieler entfernen und JSON-Ergebnisexport.
- Längere Partien mit wechselnden Rundenplänen, Turbo und Mondschwerkraft.
- Gemeinsame Geschenkobjekte, Aufheben/Ablegen/Werfen; sichtbarer Fortschritt beim Schmücken.
- Gebäudedetails, Girlanden, Quizfelder, Tag/Dämmerung/Nacht, Nordlicht, optionale prozedurale Spielsignale und Wind.
- Spatial Hash für Projektil-Kollisionen, Begrenzung von Impulsen und Objekten, Origin-Check, Handshake-Timeout, leere Räume freigeben.
- CI: Ubuntu 24.04 bleibt; Protokolltest, 30 Sekunden/100 WebSockets, erweiterter Babylon-Browsertest als Pflicht vor Veröffentlichung.
- RC statt final, da echte Browser-, Internet- und Langzeittests noch fehlen.

## 0.3.0 – Character Update (Test-Build)

- Modulares Low-Poly-Modell mit 26 GPU-batchfähigen Teilen und 128 Aussehen-Kombinationen.
- Charakterauswahl mit echter geometrischer Vorschau im Startmenü; lokale Speicherung und Reconnect-Unterstützung.
- Kontinuierliche Idle-, Lauf-, Sprint- und Sprungposen statt fünf diskreter Laufbilder.
- Vier serverseitig validierte, synchronisierte Emotes, ohne Einfluss auf Spielpunkte.
- 14 Python- und 12 JavaScript-Tests, erweiterter 100-Client- und Chromium-Smoke-Test.
- Beide GitHub-Jobs dauerhaft auf Ubuntu 24.04 gepinnt, um den bisherigen Playwright-Fehler zu vermeiden.
- Keine Änderung am Unraid-Template, Image-Namen oder den vier Partiedauern.

## 0.2.0 – Game Engine & Movement (Test-Build)

- Babylon.js 9.38.0 wird im Docker-Build installiert und lokal ausgeliefert; kein CDN beim Spielen.
- Statische Welt und farbige Wichtel-Posen werden als persistente GPU-Geometrie erstellt. Thin Instances bündeln Charaktere, Projektile, Items und Schnee.
- Drei Grafikstufen, Anzeige von Renderer/FPS/Ping, reduzierte DOM-Aktualisierungen.
- Lokale horizontale Vorhersage mit serverseitiger Korrektur; 125 ms Snapshot-Puffer für andere Spieler und Projektile. Keine Änderung der autoritativen Serverregeln.
- GitHub Actions auf Node 24 umgestellt; sechs JS-Bewegungstests und zwei-Browser-Smoke-Test vor Publish hinzugefügt.
- Unraid-Template und Image-Name unverändert; alle vier Spieldauern und sechs Disziplinen erhalten.
- Babylon-/Docker-End-to-End-Test lokal nicht möglich; die CI-Publish-Schranke ist deshalb ausdrücklich beibehalten.

## 0.1.1 – GitHub / Unraid packaging

- GitHub Actions: tests, Docker build for Linux/amd64, HTTP and 100-client WebSocket smoke/load test before publication to GHCR.
- `latest`, commit SHA and version tags; optional prebuilt-image Compose file.
- Unraid v2 XML template with WebUI, bridge networking, host port, room limit, icon and preview.
- Non-root Docker runtime, HTTP healthcheck, minimal build context.
- German install/update/rollback guide; `.gitignore` and version file.
- No gameplay changes from v0.1. All four durations and six disciplines retained.

## 0.1.0 – Initial prototype

- Shared 3D Christmas village, six minigames, room codes, reconnect, host controls and scoring.
- 30/60/120/240-minute games, up to 100 player slots per room.
