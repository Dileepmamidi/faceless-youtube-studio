# English sample: "Sixth in the world"

A 14.9 second explainer made with the studio's own tools. It shows the full chain on a small scale: a sourced hook, narration, licensed footage, a slow camera push, a process diagram, a closing line, and sound effects placed from the narration's timing.

| | |
|---|---|
| Video | `english-sample.mp4`, 1920x1080, 30 fps, H.264, AAC audio, 14.9 s, 22.4 MB |
| Topic | India's rank as a producer of chemicals (a single, sourced claim) |
| Language | English |
| Voice | The built-in Windows voice "Microsoft Zira Desktop", generated offline. Its terms for published output were not checked, so treat the voice as a demonstration. |
| Music | None |

## What was verified, and how

Automated checks (all ran on the real files):

| Check | Result |
|---|---|
| Video: codec, size, frame rate, pixel format, duration | h264, 1920x1080, 30.000 fps, yuv420p, 14.900 s: pass |
| Black and frozen frames | None (the opening and closing fades are the only dark frames) |
| Loudness and peak | -14.1 LUFS integrated, -1.5 dBTP true peak: pass |
| Mix checks (`check_mix.py`) | 24 passes, 0 warnings, 0 failures (`audio/mix-check-report.json`) |
| Sync of the audio inside the MP4 against the checked mix | Correlation 1.000 at 0 ms offset |
| Lint and check (HyperFrames) | 0 errors, 0 warnings, contrast 9 of 9 samples pass |
| Frames | Fourteen frames from the rendered MP4 were inspected: footage cut, number card, diagram build, closing line and fades all appear at their designed times |

**Not verified:** nobody has watched this video at full speed or listened to its sound. Whether the effects sound right, feel in sync and stay clear of the words, and how the synthetic voice sounds, still needs a human on headphones and on speakers. Camera smoothness was judged from frames and the clips' own motion, not by eye in playback.

## Claim and source

| Claim on screen and in the narration | Source | Status |
|---|---|---|
| India ranks sixth in the world as a chemicals producer | NITI Aayog, chemical industry report (July 2025): https://www.niti.gov.in/sites/default/files/2025-07/NITI-Aayog-Chemical-industry-report.pdf. The same global rank is stated by the Department of Chemicals and Petrochemicals and by IBEF. | Supported by several official sources. The Asia rank is not used because sources disagree on it. |

Everything else in the narration is general description (plants turn raw material into products) and makes no numeric claim. The footage is not claimed to show any particular place or company.

## Storyboard and timing

| Time (s) | Narration | Visual | Sound |
|---|---|---|---|
| 0.0 to 0.7 | (silence) | Fade up from black; "India - Chemicals" kicker and large "6th" enter | Short whoosh at 0.15 |
| 0.7 to 3.7 | "India ranks sixth in the world as a chemicals producer." | Ranking card with its source line over the first clip, slow push | Room-air bed |
| 3.7 to 4.5 | (pause) | Cross-fade to the second clip | Short whoosh at 3.85 |
| 4.5 to 10.2 | "Behind that ranking are industrial plants, turning raw material into the products we use every day." | Headline, then a three-step diagram building: raw material, plant, everyday products | Click at 7.00, in the short pause |
| 10.2 to 13.3 | "The quiet machinery behind everyday life." | Closing line; accent rule; credits | Soft whoosh at 10.20, pop at 13.45 |
| 13.3 to 14.9 | (silence) | Hold, then fade to black | Bed fades out |

The full cue sheet is `audio/cue-sheet.csv`; events in `audio/events.csv`; the voice map in `voice/analysis/`.

## Files

| Path | Contents |
|---|---|
| `index.html` | The composition (HyperFrames) |
| `voice/` | `narration.wav` (generated voice, 0.6 s of lead silence added), `narration-text.txt`, `analysis/` |
| `audio/` | `events.csv`, `cue-sheet.csv`, `mix.wav`, `mix-check-report.json` |
| `assets/fonts/` | Inter and Noto Sans Telugu (SIL Open Font License) |
| `assets/footage/` | Instructions and a script to prepare the stock clips (the clips themselves are not stored) |
| `documentation/` | `video-check-report.json`, `credits.md` |
| `english-sample.mp4` | The rendered video |

## Rebuild it

1. Download the two clips named in `assets/footage/README.md` (the 2560x1440 size) and run `assets/footage/prepare-footage.ps1`.
2. Make sure Chrome is installed and `HYPERFRAMES_BROWSER_PATH` points to it (see `scripts/system-audit/audit.ps1`).
3. Render (CPU, one worker):
   ```powershell
   powershell -File scripts/render/render.ps1 -Project samples/english -Output samples/english/english-sample.mp4 -Force
   ```
   The render took 1 minute 39 seconds on a laptop with 7.7 GB of RAM.

## Known limitations

- The synthetic voice is flat compared with a human narrator.
- The footage creator describes it as Navi Mumbai and Mumbai; this was not verified, so the sample does not name a location.
- HyperFrames logged two harmless "resource not found" messages during the render; the output was unaffected.
- GSAP is loaded from a CDN, so previewing and rendering need an internet connection.
