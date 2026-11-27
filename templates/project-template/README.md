# Video project template

Copy this whole folder to a new location for each video (keep it outside the public repository) and rename it, for example `004-my-topic`. Never work inside the template itself.

## Folders

| Folder | What goes there |
|---|---|
| `source/` | Your original uploads (recordings, scripts, images, screenshots). Never modified. Copies are used for work |
| `research/` | Research notes, `claim-ledger.csv`, `asset-register.csv`, `sources.md` |
| `scripts/` | Script versions and the pronunciation guide |
| `voice/` | Narration files, their analysis (`voice-map.json`, segments) and the events and cue sheet for sound effects |
| `storyboard/` | The storyboard and `shotlist.csv` |
| `assets/footage/` | Approved footage (originals untouched; working copies named clearly) |
| `assets/images/` | Approved images |
| `assets/maps/` | Map data and map graphics, with sources |
| `assets/graphics/` | Charts, cards, titles and other original graphics |
| `assets/sfx/` | Sound effects used by this project |
| `compositions/` | HyperFrames scenes and the main page |
| `subtitles/` | Subtitle files (SRT or VTT), one set per language |
| `exports/drafts/` | Draft renders and review contact sheets |
| `exports/final/` | Approved final renders |
| `documentation/` | `qa-report.md`, `credits.md` and any notes about decisions |

Audio lives in `voice/` and `assets/sfx/`. There is no separate `audio/` folder.

## Telugu and English versions
If one documentary has both, make a parent folder with one project folder inside it per language. Each language keeps its own script, voice, subtitles, language-specific graphics and exports. Share only neutral things such as research and footage by copying them, so each version stays self-contained.

## First steps
1. Fill in `PROJECT.md` (topic, language, length, aspect ratio, voice source, footage source, AI permission).
2. Put your own originals in `source/` and tell Claude what each one is.
3. Research into `research/`, then write the script into `scripts/`.
4. Analyse the narration in `voice/`, then build the storyboard in `storyboard/`.
5. Propose assets in `research/asset-register.csv`. Download nothing until you approve the list.
6. Build scenes, sync, add subtitles, build and check the sound-effect cue sheet (see `templates/audio-cue-sheet/README.md` in the studio repository).
7. Render a draft, fill in `documentation/qa-report.md`, and review it yourself. Render the final only after you approve.
