# Testprotokoll – 1.0.0-rc.6 Quality & Feel

## Lokale Ergebnisse

- Python: 64/64 Regel- und Regressionstests (61 vorherige plus 3 für automatische Checkpoints, Eis-Trägheit, normalen Boden und Pausen). Enthält die ursprüngliche Uhr, die vier Spielzeiten, den simulierten Vierstunden-Ablauf, Wettbewerbe, Kollisionen, Chat, Host-Rechte und Chaosmechaniken.
- JavaScript: 31/31 Tests (24 vorherige plus 7). Unter anderem Mausbewegung, Empfindlichkeit, Invertierung, 3D-Kamera-Hindernisse, weiche Rückkehr, Teleport, Gzip- und JSON-Decoding, statische Detailgeometrie, Partikelbudget und Rückstoßpose.
- `release_network.py`, `world_network.py`, `social_network.py`, `chaos_network.py`: bestanden. Echte WebSockets, Raumtrennung, Rollen, Sperre, Pausen, Export, Reconnect, einmalige Gegenstände, Fabrik, Voice-Authentifizierung und Stummschaltungen, Sitzen, Boxen, Waffen und Überraschungen.
- `compression_load.py --seconds 20`: 99 komprimierte und ein Legacy-Spielclient in einem Raum, 20 s unter aktiver Chaoslast. Mindestens und Median 198 Snapshots, Median 100 ms / p95 114 ms (Host). Über alle Clients 336,40 MB dekodierter JSON-Snapshot-Text gegenüber 103,69 MB übertragener Snapshot-Nutzdaten (69,2 % weniger, ohne Protokoll-Overhead). Privates Krampus-Kontrollpaket auf demselben Socket korrekt zugestellt. Kein Voice-Verkehr in diesem Test. Keine Messung realer Internet-Verbindungen.
- `voice_load.py`: 100 komprimierte Spiel- und 100 zusätzliche Voice-Verbindungen, acht synthetische Sprecher, 4 s; mindestens/Median 614/702 Audioframes, mindestens 40 Spiel-Snapshots, Host-Intervall Median 100 ms. Keine echte Sprachaufnahme oder Lautsprecherprüfung in diesem Test.
- `world_load.py` (Legacy-JSON): 100 aktive Clients, je 8 s Weihnachtsbaum und Fabrik; mindestens/Median 79/79 bzw. 80/80 Snapshots; Median 100 ms; max. 145 bzw. 119 ms.
- `chaos_load.py` (Legacy-JSON): 100 Clients, 6 s, mindestens/Median 60/60 Snapshots, Median 100 ms, 99,22 MB; Boxen, Treffer, Minigun und weitere Soundereignisse nachgewiesen.
- `sfx_browser.py --executable /usr/bin/chromium`: alle 16 Effekte mit echter Chromium-Web-Audio-Engine zu PCM berechnet. Nicht-stille, endliche Samples, unterscheidbare Waffensounds, Stereo-Ortung und Peak-Headroom. Kein physischer Hörtest.
- `ui_isolated.py`: isolierter Chromium-Test (simulierter Socket, Software-Renderer) bestanden. Mausoptionen, Krampus-Effekt und Opt-out (kein Ton und keine Einblendung), SFX-Deduplizierung, Chat, Emotes, Gastgeberfunktionen und UI. Keine Seitenfehler. Software-Fallback 9 FPS; nicht repräsentativ für Babylon oder Zielgeräte.
- JavaScript-Syntax aller Client-Module, Python-Kompilierung, Unraid-Template und Paketverweise geprüft.

## Offen und Freigabegrenzen

Babylon.js konnte in dieser Umgebung wegen DNS-/Netzwerkbeschränkungen nicht heruntergeladen werden. Auch der direkte Browserzugriff auf einen lokalen HTTP-Testserver war hier gesperrt. Kein lokaler Docker- oder Unraid-Start. Daher keine Behauptung über die tatsächliche Babylon-Bildrate, Lichtwirkung, subjektiven Höreindruck oder das Spielgefühl dieses Builds auf dem Zielgerät. Die GitHub-Pipeline prüft vor der Veröffentlichung weiterhin das Docker-Image, die echte Babylon-Darstellung (jetzt auch neue Detail-Meshes und Hoch-Modus), komprimierte Browser-Snapshots, zwei Browser mit simuliertem Mikrofon und die Web-Audio-Synthese. Kein GitHub-Push in diesem Arbeitsschritt.

100 echte Spieler, 100 echte 3D-Browser, Internet-Latenz und eine vierstündige Partie in Echtzeit sind nicht geprüft. Für die nächste Freigabe zuerst 8–12 reale Spieler in 30 Minuten, dann 24–50, dann 100. Vor der Feier Bandbreite, Browser-FPS und Voice-Qualität messen. Die Grafik ist weiterhin prozedural, keine fertigen Studio-Assets; weit entfernte Figuren haben einfachere Silhouetten. Krampus ist eine Einblendung, kein 3D-Gegner. Der Spielzustand bleibt flüchtig. Voice bleibt standardmäßig auf acht gleichzeitige Sprecher begrenzt.
