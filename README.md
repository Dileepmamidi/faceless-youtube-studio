# Faceless YouTube Studio

A Windows-first studio for making faceless, research-led YouTube explainers with Claude Code. You bring a topic (and optionally your own narration, script and images). Claude helps with research, scripting, storyboards, licensed footage, Telugu and English typography, motion graphics, sound effects and quality checks, and renders an MP4 on your own computer.

It is permission-first: nothing is installed, downloaded, paid for or published until you say yes.

## What you get

| Area | What the studio does |
|---|---|
| Research | Source-first research, a claim ledger with evidence and confidence, an asset register with licences |
| Scripts and storyboards | Spoken-language scripts, shot lists, and a storyboard where every narration beat has a purposeful visual |
| Voice | Measures a narration recording: loudness, speech regions, pauses and emphasis, so visuals and sounds follow the voice |
| Sound effects | A cue sheet places each effect from narration timing and visual events, sets its level from the nearby voice, and ducks it under speech. No background music by default |
| Typography | Inter for English, Noto Sans Telugu for Telugu, bundled with their licences. Telugu is animated as whole words or lines so conjuncts never break |
| Motion graphics | HyperFrames (HTML to video) with GSAP animation, camera moves, charts, map guidance |
| Rendering | CPU rendering with low-memory settings for small computers, using your installed Chrome |
| Quality control | Scripts that check the mix, the rendered video, the skills and the repository before you share anything |
| Separate projects | Every video gets its own folder created from a template |

<!-- SAMPLES:BEGIN -->
## Samples

Two samples live in `samples/`. Their honest status:

| Sample | Status |
|---|---|
| [English, 14.9 s](samples/english/README.md) | Rendered (`samples/english/english-sample.mp4`, 1080p30 H.264) and checked by script. Not yet watched or listened to by a person. |
| [Telugu](samples/telugu/README.md) | **Not finished.** Composition and Telugu typography are verified in still frames. No narration yet and no video; the Telugu text needs native review. |

![English sample: ranking card](documentation/images/english-sample-ranking-card.jpg)
![English sample: process diagram](documentation/images/english-sample-process-diagram.jpg)
![Telugu typography check](documentation/images/telugu-composition-typography.jpg)

The stock footage is not stored in the repository; each sample explains how to fetch it.
<!-- SAMPLES:END -->

## System requirements

Windows 10 or 11, Node.js 22 or newer, FFmpeg with FFprobe, Python 3, Git, Google Chrome, and Claude Code. At least 8 GB of memory and 10 GB of free disk space; more is better. A GPU is optional. Full details, hardware tiers and the author's reference machine are in [`setup/system-requirements.md`](setup/system-requirements.md). Performance depends on your computer.

## Installation

You do not need to type commands yourself. Claude runs each step after you approve it.

1. Install the basics if they are missing: Git, Node.js, Python, FFmpeg and Chrome. Claude can tell you what is missing (step 3).
2. Get the repository:
   ```text
   git clone https://github.com/Dileepmamidi/faceless-youtube-studio.git
   ```
3. Open the folder in Claude Code (see the next section) and ask: "Run the first-run setup." Claude runs the read-only system audit and reports what it found.
4. Approve only the installs you want. The full order, with the approval gates, is in [`setup/bootstrap.md`](setup/bootstrap.md). The rules for tools are in [`setup/dependency-policy.md`](setup/dependency-policy.md).

## Open the project in Claude Code

1. Open the repository folder in Claude Code (in the desktop app choose the folder, or run `claude` from inside it).
2. The project skill in `.claude/skills/faceless-youtube-studio/` loads automatically for this folder. Type `/faceless-youtube-studio` to start it.
3. For the full operating specification, tell Claude: "Read MASTER_PROMPT.md and follow it." `MASTER_PROMPT.md` is the detailed rulebook for how Claude runs every stage. This README is the short guide for people.

## Install the skill for all your projects (optional)

The repository's own skill only loads when you open this folder. To make it available everywhere, run:

```text
powershell -File scripts/setup/setup-skill.ps1
```

It shows where it will copy the skill (your user Claude Code skills folder), asks you to type `YES`, backs up any existing copy and then copies. Restart Claude Code afterwards and use `/faceless-youtube-studio`.

HyperFrames is installed separately and also asks first: `powershell -File scripts/setup/install-hyperframes.ps1`.

## Your first video

1. Ask Claude to start a new video. It will ask for the topic first, then the language, length, aspect ratio, voice source and footage preference.
2. Claude creates a project folder from `templates/project-template/` in a location you choose (keep it outside this repository).
3. Claude researches, writes a script and builds a storyboard. You review each stage before the next one begins.
4. You approve a list of assets before anything is downloaded. Free stock is checked item by item for its licence.
5. Claude builds the scenes, syncs them to the narration, adds subtitles and a sound-effect cue sheet, and mixes the audio.
6. Claude renders a short draft, checks it, and tells you what was checked by measurement and what you still need to watch and listen to.
7. Only after your approval does it render the full video. Nothing is published without your say.

## A Telugu video

- Say "Telugu" at the start. Claude uses Noto Sans Telugu and checks vowel signs, conjuncts, punctuation and mixed Telugu and English in real frames.
- You need a Telugu narration. Most computers have no offline Telugu voice, so either record your own, or approve a text-to-speech option. Claude asks before using any cloud or paid voice.
- Have a Telugu reader review the script and captions. Claude cannot guarantee translation quality.
- See [`documentation/typography.md`](documentation/typography.md).

## An English video

- Say "English". Claude uses Inter and checks readable contrast and a clear text hierarchy.
- Narration can be your recording, or a voice you approve. Offline Windows English voices exist but may sound robotic; Claude tells you the options.

## 16:9 and 9:16

- 16:9 (1920x1080) is the default for long videos.
- For 9:16 vertical videos (1080x1920), say so up front. Claude plans safe margins for phones and uses a vertical project size. A vertical version of a long video is a separate project export with its own layout, not a crop.

## How projects are organised

Every video is a folder created from `templates/project-template/`:

```text
source/    voice/    research/    scripts/    storyboard/
assets/ (footage, images, maps, graphics, sfx)
compositions/    subtitles/    exports/ (drafts, final)    documentation/
```

- Do not mix files between videos.
- A Telugu and an English version of one documentary can share a parent folder, but each keeps its own script, voice track, captions, language-specific graphics and exports.
- Keep your private projects outside this public repository. Put your own recordings, scripts and images in `incoming/` first; nothing there is ever committed.
- Original files are never modified. Claude works on copies.

## Scripts

All scripts are listed in [`scripts/README.md`](scripts/README.md): system audit, voice analysis, cue sheet builder, mixer, mix and video checks, repository safety scan, skill validator and render wrapper. They never install or download anything.

## Troubleshooting

Common problems and fixes are in [`documentation/troubleshooting.md`](documentation/troubleshooting.md). Examples: GPU encoding errors, a render trying to download its own browser, PowerShell and FFmpeg quirks on Windows, and low memory.

## Contributing

Issues and pull requests are welcome. Please:
- Keep the permission-first and honest-reporting rules in `STUDIO.md`.
- Do not add personal data, private recordings, copyrighted footage or secrets. Run `python scripts/quality-control/check_repo.py` before opening a pull request.
- Test scripts you change and say how you tested them.
- Record changes in `CHANGELOG.md`.

## Licences and credits

- Original text, scripts and templates: MIT (see [`LICENSE`](LICENSE)).
- Bundled fonts Inter and Noto Sans Telugu: SIL Open Font License 1.1, with licence texts in `assets/fonts/`.
- HyperFrames, FFmpeg, GSAP, Chrome and stock media keep their own licences. See [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) and [`documentation/licensing.md`](documentation/licensing.md).
- Reference videos are never redistributed. The studio learns general techniques only.
