# Testprotokoll – 1.0.0-rc.3

## Lokal erfolgreich

- 43/43 Python-Tests. Die rc.2-Uhrregressionen, alle Spielzeiten und 48 simulierten Runden bleiben geprüft. Die 11 zusätzlichen Tests umfassen gemeinsame Layoutdaten, erreichbare Stationen per Flood-Fill, Türen, Wände und Fließbänder (swept collisions), verteilte Kugeln, eindeutige Pickups, unterschiedliche Werte, keine Ferninteraktionen durch Wände, Farb-Sortierung, Verarbeitungszeiten, Pause und blockierte Projektile/Schubser.
- 17/17 Node-Tests: bisherige Animationen, Bewegung und Weltgeometrie plus gemeinsamer Layoutvergleich und durchgehende Client-Kollision.
- `tests/release_network.py`: echter WebSocket-Protokolltest (Rollen, Origin, Raumverwaltung, Reconnect, Pause, Ergebnisse).
- `tests/world_network.py`: echte WebSocket-Aktionen mit zwei Clients und vom Test gesetzten Serverpositionen; Goldkugel nur einmal, echter Baumfortschritt, bewegte Spielzeuge, zeitgesteuertes Verpacken, falsche Farbe ohne Punkte, richtige Farbe 25 Punkte.
- 100-Client-Standardtest, 10 Sekunden aktiver Verkehr: mindestens/median 100/104 Snapshots, 100 ms medianer und 139 ms maximaler Host-Snapshot-Abstand, 121,02 MB aggregierte empfangene JSON-Nutzdaten. Überlauf, Bewegung, Reconnect und Gastgeberfunktionen bestanden.
- `tests/world_load.py`: jeweils 8 Sekunden in beiden laufenden neuen Wettbewerben mit 100 WebSocket-Verbindungen und normalen Inputs, Interaktion und Würfen. Baum (120 Kugeln): min/median 81/81 Snapshots, 100 ms medianer / 106 ms maximaler Abstand, 120,04 MB aggregiert. Fabrik: min/median 81/81 Snapshots, 100 ms medianer / 109 ms maximaler Abstand, 80,78 MB aggregiert. Testweise gesetzte Startpositionen, keine 100 menschlichen Spieler.
- Isolierter Chromium-UI-Test mit künstlichen WebSocket-Daten und bewusst deaktiviertem WebGL: Charakterauswahl, Konfiguration, bestehende HUDs, neue Kugel- und Fabrik-HUDs, Farbanzeige, Arbeits-Countdown, keine JS-Seitenfehler. Software-Fallback ca. 9 FPS; nicht repräsentativ für Babylon-GPU-Rendering. Screenshots in `preview/rc3-tree-compatibility.png` und `preview/rc3-factory-compatibility.png`.
- Python-/JS-Syntax, XML-Template und YAML (Workflow/Compose) erfolgreich geprüft.

## Noch offen

Ein erster 35-Sekunden-Standard-Lasttest wurde durch das Ausführungszeitlimit der Umgebung beendet und ist nicht als bestanden gewertet. Der kürzere Standardtest und der gezielte aktive Wettbewerbs-Lasttest waren erfolgreich. Die gemessenen JSON-Nutzdaten liegen während des Baumtests bei ca. 120 Mbit/s aggregiert; die LAN-/WAN- und Zielserverleistung, insbesondere Upload und Browser-FPS, muss separat geprüft werden.

Der Download von `babylonjs@9.38.0` scheitert lokal weiterhin mit DNS-Fehler `EAI_AGAIN`. Docker und der neue echte Babylon-Renderpfad konnten deshalb nicht lokal ausgeführt werden. Der GitHub-Workflow testet weiterhin auf Ubuntu 24.04; er enthält jetzt zusätzlich beide aktiven Disziplinen im Zwei-Browser-Test, Dachmeshes und sichtbare Kugel-/Bandinstanzen sowie die neuen WebSocket- und Lasttests. Das CI-Ergebnis dieses Pakets ist noch offen; nur nach erfolgreichen Tests wird das Image veröffentlicht.

Die 48-Runden-Simulation ist kein vierstündiger Echtzeitbetrieb. Noch keine Aussage über 100 echte 3D-Browser, öffentliches Hosting, Grafikleistung, umfassendes Balancing oder Produktionsreife.
