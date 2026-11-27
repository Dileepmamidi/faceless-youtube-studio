# QA report

Project: ____________________   Version or draft: ________   Date: ____________

## 1. What was checked by measurement
Automated checks measure files. They do not replace watching and listening.

| Check | Tool | Result | Notes |
|---|---|---|---|
| Size, frame rate, codec, audio stream, duration | `python scripts/quality-control/check_video.py <video> --width 1920 --height 1080 --fps 30 --report <report.json>` | | |
| Black frames and frozen frames | `check_video.py` | | |
| Effects sit under the voice, no clipping, loudness, true peak, gaps | `python scripts/quality-control/check_mix.py ...` | | |
| Loudness (target -14 LUFS integrated, true peak at or below -1 dBTP) | `check_mix.py` | | |
| HyperFrames lint and check | `npx hyperframes lint`, `npx hyperframes check` | | |
| Snapshots of key moments and contact sheet | `npx hyperframes snapshot --at ...` | | |

## 2. Human review (must be done by a person)
| Review | Done by | Date | Result |
|---|---|---|---|
| Watched the whole video start to finish | | | |
| Listened to the whole audio, ideally on headphones and on speakers | | | |
| Narration matches visuals and subtitles | | | |
| Telugu text correct and well shaped (Telugu reader) | | | |
| Facts, names, dates and numbers checked against the claim ledger | | | |

State clearly if playback or listening review is still pending.

## 3. Content checks
- [ ] Hook is accurate and paid off
- [ ] Every visual relates to the narration
- [ ] Charts and maps show units, dates and sources
- [ ] No clipped or unreadable text; readable on a phone
- [ ] Scene continuity and consistent style
- [ ] Transitions are intentional
- [ ] Sound effects never cover a spoken word
- [ ] All third-party assets are in the asset register with credits

## 4. Issues found
| # | Severity (critical / minor) | Where (time) | Description | Fix | Status |
|---|---|---|---|---|---|
| | | | | | |

## 5. Verdict
- [ ] Approved
- [ ] Approved with minor concerns
- [ ] Needs rework

Reasons and remaining caveats:
