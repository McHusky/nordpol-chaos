# Testprotokoll – 1.0.0-rc.4 Social & Chaos

## Lokal erfolgreich

- 51/51 Python-Tests: 43 bisherige und 8 Social-/Gameplay-Regressionsprüfungen (zufällige, eindeutige Outfits, 12 Emotes, Sitzplätze/Bewegung, Spielzeug/Munition/Cooldown/Wettbewerbssperre, begrenzter Chat und Krampus-Ziel/Cooldown). Die vier Spielzeitmodi und 48 simulierten Runden sind weiterhin abgedeckt.
- 20/20 JavaScript-Tests: Bewegung, Welt, 4.608 Outfit-Kombinationen und 53 gemeinsam genutzte Meshes, Sitzpose, Audio-Kompression und Worklet-DSP-Test (48 kHz -> 16 kHz, Framegröße, Push-to-talk-Gating und Reset).
- `tests/release_network.py` und `tests/world_network.py` bestanden: Host-Rechte/Spielphasen/Reconnect sowie bisherige Baum-/Fabrikregeln.
- `tests/social_network.py` über echte WebSockets bestanden: Textchat und Raumtrennung, synchronisierte Sitzplätze, Spielzeug-Pickup/Munition, gezieltes Krampus-Paket, Authentifizierung und Origin-Prüfung des Voice-WebSockets, Audio-Weiterleitung, individuelle Stummschaltung, Alle-stumm, Wiederfreigabe, gleichzeitiges Sprecherlimit und Reconnect.
- Standardlasttest: 100 echte WebSocket-Testverbindungen, 6 s aktiver Spielverkehr; min/median 60/64 Snapshots, medianer Abstand 100 ms, maximal 102 ms, 87,66 MB aggregierte empfangene JSON-Daten. 101. Spieler abgelehnt, zufällige eindeutige Outfits, Emotes und Reconnect bestätigt.
- Kombinierter `tests/voice_load.py`: 100 Spiel- plus 100 Audio-WebSockets, acht gleichzeitig sendende synthetische Sprecher, 4 Sekunden. Audioframes pro Client min/median 652/745, min. 37 Spiel-Snapshots, medianer Abstand des Hosts 108 ms. Kein realer Mikrofon- oder WAN-Lasttest.
- Isolierter Chromium-UI-Test mit künstlichen Spiel-WebSocket-Daten und bewusst deaktiviertem WebGL bestanden. Zufallsoutfit-Hinweis, Textchat (HTML wird als Text angezeigt), Spielerliste und Mute-Schalter, 12 Emotes, private Krampus-Einblendung, vorherige Gastgeber- und Aufgaben-HUDs. Keine JavaScript-Seitenfehler. Software-Fallback ca. 8 FPS; kein Babylon-FPS-Benchmark. Screenshots in `preview/rc4-social-players.png` und `preview/rc4-krampus.png`.
- Python-/JS-Syntax, YAML-Dateien, Unraid-XML und Paketstruktur geprüft.

## Offen und Einschränkungen

Der lokale Chromium-Aufruf der echten Server-URL wurde mit `net::ERR_BLOCKED_BY_ADMINISTRATOR` abgewiesen. Somit konnten die echte Babylon.js-Darstellung, Mikrofonfreigabe, AudioWorklet im Browser und Wiedergabe in zwei realen Browsern hier nicht gemeinsam end-to-end geprüft werden. Der neue Pflichtschritt `tests/voice_browser.py` auf GitHub testet mit synthetischem Chromium-Mikrofon und zwei Browser-Tabs Capture/Relay/Mute/Unmute; die bisherigen Babylon- und Docker-Tests bleiben verpflichtend. CI und Unraid sind noch nicht ausgeführt. Kein tatsächlicher GitHub-Push erfolgt.

Der selbst gehostete Audio-Relay ist kein WebRTC-SFU. Begrenztes Audioformat (16 kHz mono, 8 Bit logarithmische Kompression), Standardlimit acht gleichzeitig aktive Sprecher pro Raum, konfigurierbar 1–16. Alle 100 können zuhören und nacheinander sprechen. TLS/vertrauenswürdiges HTTPS für Mikrofone erforderlich. Bei acht Sprechern und 100 Teilnehmern grob bis zu 102 Mbit/s Audio-Upload plus Overhead und Spielverkehr; Zielserver, WAN-Latenz und Sprachqualität testen. Keine Audioaufzeichnung; Chat/Partien im Arbeitsspeicher. Kein vierstündiger Echtzeitbetrieb und keine belegte Produktionsreife. Krampus ist eine private grafische Einblendung, kein 3D-NPC mit KI.
