# Audio assets

Original audio generated for Nordpol Chaos with the project owner's PixelLab account
(rc.7 and rc.8, December 2026). No third-party recordings or samples.

| File | Use | Source |
|---|---|---|
| `contest-1.mp3`, `contest-2.mp3` | Background music during competitions (two takes, alternating, crossfaded) | PixelLab `create_music`, instrumental, prompt "Energetic original Christmas party game music …", 150 BPM; re-encoded 128 kbit/s |
| `krampus-roar.mp3` | Private Krampus jump-scare | PixelLab `create_sound_effect`, "deep monstrous growl rising into a loud roar … chains and cowbells"; leading silence trimmed, faded, normalized to −12 LUFS |
| `village-1.mp3`, `village-2.mp3` | Calm music in lobby and preparation (rc.8; two takes, alternating, crossfaded) | PixelLab `create_music`, instrumental, prompt "Cozy original Christmas village ambience music … celesta and glockenspiel … pizzicato strings, soft sleigh bells", 96 BPM; silence trimmed, lowered to about −18.5 LUFS (quieter than the contest music), re-encoded 112 kbit/s |

All other sound effects remain locally synthesized (`public/sfx.js`).
Music is optional: players can turn it down with the 🎵 slider or switch all game sound off.
