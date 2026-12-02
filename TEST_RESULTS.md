# Testprotokoll – 1.0.0-rc.5 Bonk & Bounce

## Lokal erfolgreich

- Python: 61/61 Regel- und Regressionstests (51 vorherige, 10 neue Chaos-Tests). Enthält die ursprüngliche Uhr, alle vier Spielzeitmodi, simulierte vier Stunden, Gebäudezugang, alle vier Sprungbretter, Schlagreichweite/Blickrichtung/Sichtlinie, Sitzplatzschutz, Knockdown/Erholung, Cooldowns, drei Überraschungseffekte, Soundereignisse/Salven, Pausen und Wettbewerbssperren.
- JavaScript: 24/24 Tests (20 vorherige plus 4). Enthält Schlag-/Sturzpose, endliche 3D-Transformationen, unterscheidbare Sound-Presets, räumliche Lautstärke und Stereo-Pan, Wiedergabegrenze und Freigabe von Audio-Knoten.
- `tests/chaos_network.py`: echte WebSockets für Boxen, Knockdown, Erholung, Raumtrennung, eindeutige SFX-Ereignisse, Waffenschuss, Hupe, Geschenk und Sprungbrett.
- `tests/release_network.py`, `tests/world_network.py`, `tests/social_network.py`: alle bestanden, inklusive Host-Rechte, Pausen, synchronisierte Gegenstände, Chat, Voice-Relay, Stummschaltung, Sitzplätze und Wiederverbindung.
- `tests/chaos_load.py`: 100 gleichzeitig aktive WebSocket-Spieler, sechs Sekunden, 60 Snapshots pro Client, medianer Abstand 100 ms. 100,25 MB aggregierte empfangene JSON-Daten in diesem absichtlich intensiven Szenario (~134 Mbit/s aggregiert, ohne Voice oder Protokoll-Overhead). Boxen, Treffer, Minigun, Hupen, Überraschungen und weitere SFX wurden tatsächlich übertragen. Keine Aussage über die Performance von 100 echten Browsern oder WAN-Bandbreite.
- `tests/voice_load.py`: zusätzlich 100 Spiel- plus 100 Audio-Verbindungen, vier Sekunden, acht synthetische Sprecher; min./median 652/752 Audioframes, min. 39 Spiel-Snapshots, medianer Abstand 101 ms.
- `tests/sfx_browser.py --executable /usr/bin/chromium`: alle 15 Effekte durch Chromiums echte Web-Audio-Engine offline in PCM berechnet. Nicht-stille, endliche Samples, unterschiedliche Waffensounds, Stereo-Ortung und Peak-Headroom geprüft; kein Hörtest mit echten Lautsprechern.
- `tests/ui_isolated.py`: isolierter Chromium-Test mit simuliertem WebSocket-Zustand und Software-Renderer bestanden. Neue Q/H/J-Eingaben, Aktivieren/Abschalten der SFX, einmalige Audiowiedergabe trotz wiederholter Event-ID, bisherige Social- und Gastgeber-Bedienung. Keine JavaScript-Seitenfehler. Software-Fallback ca. 9 FPS, kein Babylon-Performance-Benchmark.

## Offen

Kein lokal gebauter Docker-Container, kein echter Unraid-Host und keine vollständige Babylon.js-End-to-End-Ausführung dieses Builds. Die bisherige CI-Prüfung mit zwei echten Browsern bleibt verpflichtend und testet nun auch neue Soundereignisse und Sprungbrett-Meshes. Zusätzlich führt CI den echten Web-Audio-Offlinetest und den Chaos-Lasttest aus. Veröffentlichung erst nach erfolgreichem GitHub-Workflow. Kein tatsächlicher GitHub-Push erfolgt.

Spielerzahl, Bandbreite, Browser-Bildrate, lange Laufzeit und Sprachqualität auf dem Zielserver müssen praktisch erprobt werden. Boxen verwendet eine kurze animierte Sturzpose, keine physikalischen Ragdolls. Der Voice-Relay ist unverändert (HTTPS für Mikrofon, Standard 8 gleichzeitige Sprecher). Die Spielsound-Events erzeugen keine zusätzlichen übertragenen PCM-Audiodaten. Laufende Partien sind weiterhin flüchtig.
