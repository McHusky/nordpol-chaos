# Testprotokoll – 1.0.0-rc.2

## Hotfix erneut lokal geprüft

- 32/32 Python-Tests, inklusive des unveränderten ursprünglichen Pausentests und fünf neuen Regressionstests. Der alte Code scheiterte mit den neuen deterministischen Testwerten (8 fehlgeschlagene Assertions/Subtests); der korrigierte Code besteht alle.
- 15/15 JavaScript-Tests.
- Echter aiohttp-WebSocket-Protokolltest bestanden (Origin, Rollen, Sperre, Reconnect, Pause, Kick, Report, Reset).
- 100 gleichzeitige WebSocket-Spieler für 10 Sekunden: 100/104 Snapshots min/median, 100 ms medianer und 107 ms maximaler Host-Snapshot-Abstand, 109,73 MB aggregierte empfangene JSON-Nutzdaten. Überlauf, Bewegung, Reconnect und Gastgeberfunktionen bestanden.
- Unraid-Template und Referenzen erfolgreich geprüft.

Docker, Babylon-Browsertest und vierstündiger Echtzeitbetrieb sind für rc.2 nicht lokal verifiziert. Der unveränderte GitHub-Workflow behält alle verpflichtenden Tests vor der Veröffentlichung bei.

---

# Testprotokoll – 1.0.0-rc.1

## Lokal erfolgreich

- 27 Python-Tests: bisherige Regeln und Charaktere; alle vier Dauern; exakter simulierter Ablauf aller 48 Runden einer 4-Stunden-Partie mit Rundenwertung; Modus und Auswahl; Pausen; Quiz; Lauf; Schatzsuche; gemeinsame Objekte; Kollisions- und Objektlimits; Modifikatoren; unveränderte Finalwertung.
- 15 Node-Tests: Bewegungsmodell, Interpolation, Charaktere, Turbo-Geschwindigkeit, Weltgeometrie endlich und begrenzt, Quizstationen.
- Echter lokaler aiohttp-WebSocket-Protokolltest: Origin-Schutz, Rollen, individuelle Disziplinfolge und Eingabevalidierung, Raumsperre, Reconnect, Pause, Entfernen, Ergebnisreport, Reset und Freigabe leerer Räume.
- Lokaler Lasttest mit 100 gleichzeitig aktiven WebSocket-Clients über 30 Sekunden: 300/304 Snapshots min/median, 100 ms medianer und 106 ms maximaler Host-Snapshot-Abstand, 326,94 MB empfangene JSON-Nutzdaten aggregiert. Bewegungen, Wurf/Jump, Kosmetik, Emotes, 101. Client abgelehnt, Reconnect, Gastgeberstart/Stop/Reset. Das entspricht ca. 87 Mbit/s aggregiertem JSON ohne Netzwerk-Overhead; echte WAN-Bandbreite, Latenz und GPU-Leistung können abweichen. Testrechner nicht der Unraid-Host.
- Isolierter Chromium-UI-Test mit künstlichen WebSocket-Daten und bewusst deaktiviertem WebGL: Charakterauswahl, eigene Disziplinliste, Sperre, Pause, Quiz-/Rundlauf-/Schatzsuche-HUD, Bewegung, FPS/Ping; keine Seitenfehler. Software-Fallback im isolierten Test etwa 8 FPS; nicht repräsentativ für Babylon.js. `preview/release-compatibility.png` und `preview/release-menu.png` zeigen diesen UI-Test, keine Live-Netzwerkaufnahme.
- Syntaxprüfung und Unraid-XML-Referenzen.

## Nicht lokal prüfbar

Der NPM-Abruf von `babylonjs@9.38.0` scheitert in der Umgebung mit `EAI_AGAIN`. Docker ist nicht verfügbar. Damit ist der reale neue Babylon-Renderpfad nicht lokal ausgeführt. Der bestehende Pflicht-Browsertest in CI prüft die tatsächliche Babylon-Szene (inkl. Nordlichtmesh), zwei echte Clients, Outfit-Instanzen, Emotes, Auswahl, Raumsperre, Pause, Bewegung und FPS/Ping. Der Workflow ist auf Ubuntu 24.04 festgelegt und veröffentlicht erst nach bestandenem Test. Das CI-Ergebnis für diesen Build ist noch unbekannt.

Vor finaler Freigabe: erfolgreiches CI auf GitHub, Test auf Ziel-Unraid, 100 reale Browser im Zielnetz, mindestens eine vierstündige Echtzeitpartie und Sicherheits-/Balancing-Abnahme. Die 48-Runden-Simulation ist kein vierstündiger Echtzeit-Soak-Test. Keine Leistungs- oder Produktionsreifegarantie.
