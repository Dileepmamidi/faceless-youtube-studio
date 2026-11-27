# Third-party notices

The original text, scripts and templates in this repository are released under the MIT licence (see `LICENSE`). Everything listed below is third-party. Each item remains under its own licence, and this repository grants you no rights to it beyond what its own licence gives you.

**Nothing third-party is bundled in this repository except the two SIL Open Font License fonts listed first.** Every other tool is used from the user's own computer or installed from its upstream source after the user approves.

## Bundled

| Item | Licence | Where |
|---|---|---|
| Inter (variable font, version 4.1) | SIL Open Font License 1.1. "Inter" is a trademark of Rasmus Andersson. | `assets/fonts/inter/`, licence text in `assets/fonts/inter/OFL.txt` |
| Noto Sans Telugu (variable font, version 2.005) | SIL Open Font License 1.1 | `assets/fonts/noto-sans-telugu/`, licence text in `assets/fonts/noto-sans-telugu/OFL.txt` |

The font files are unmodified copies from the upstream releases. `assets/fonts/FONTS.md` records the exact sources, versions and SHA-256 hashes. Keep each `OFL.txt` next to its font if you redistribute them.

## Used but not bundled

| Tool | Licence and notes |
|---|---|
| HyperFrames (HTML-to-video renderer and its Claude Code skills) | Check the licence in the upstream repository before installing or redistributing: https://github.com/heygen-com/hyperframes |
| FFmpeg and FFprobe | Licence depends on the build you install (LGPL or GPL). Check your build's licence: https://ffmpeg.org/legal.html |
| GSAP | Used for animation in compositions, normally loaded from a CDN. Check current commercial terms: https://gsap.com/standard-license |
| Google Chrome (or Chromium) | Used by HyperFrames to capture frames. Governed by the browser's own terms. The studio reuses an installed browser and never downloads another. |
| Node.js, Python, Git | Installed by the user under their own licences. |

## Media

| Source | Notes |
|---|---|
| Pexels | Stock footage or photos from Pexels are used under the Pexels licence (https://www.pexels.com/license/). Attribution is optional but recommended. Do not resell unaltered files or redistribute them on stock platforms. Raw stock files are not stored in this repository. |
| Other media sources | Pixabay, Wikimedia Commons, NASA and government sources each have their own conditions. See `documentation/licensing.md`. |
| Sound effects | The effects in `assets/sfx/` are original, generated locally with FFmpeg by the project scripts. |

If you believe something here is attributed or licensed incorrectly, please open an issue.
