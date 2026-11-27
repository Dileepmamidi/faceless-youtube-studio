# Audit of the supplied skill: `youtube-production-director`

Audited 2026-11-27, before anything from it was used.

## What was supplied

| Item | Value |
|---|---|
| Archive | `youtube-production-director-skill.zip` |
| Size | 11,020 bytes |
| SHA-256 | `C2B47F216814F5567D70FFDA26CDBA6468EF98FCA790FBBE6720C6E5549EC560` |
| Entries | 6 (2 empty folders and 4 files) |

| File | Size (bytes) | Kind |
|---|---|---|
| `youtube-production-director/SKILL.md` | 16,538 | Skill instructions (Markdown) |
| `youtube-production-director/references/channel-style-bible.md` | 2,884 | Research notes (Markdown) |
| `youtube-production-director/references/pipeline-and-tooling.md` | 2,712 | Tool recommendations (Markdown) |
| `youtube-production-director/templates/shotlist.csv` | 152 | CSV header only |

## How it was inspected

- The archive was opened in memory. Nothing was extracted to disk, copied into a skills folder, run or installed.
- All four files were read in full.
- The whole archive was scanned for commands that download, install, delete or run code, for credential words and for URLs.

## Findings

| Question | Result |
|---|---|
| Does it contain scripts or executables? | No. There are no `.ps1`, `.sh`, `.py`, `.js`, `.exe` or similar files. Only Markdown and one CSV. |
| Does it declare dependencies? | No dependency file. The text names tools it recommends: HyperFrames, GSAP, FFmpeg, Whisper or WhisperX, DaVinci Resolve, Remotion, Three.js, yt-dlp. |
| Does it perform installation? | Not by itself. It quotes install commands as suggestions (`claude plugin marketplace add heygen-com/hyperframes`, `claude plugin install hyperframes@hyperframes`, `npx hyperframes init`) and says not to run them without user consent. |
| Network operations? | None in the files. It lists seven third-party GitHub repositories and three channel URLs as references to look at. |
| File access or destructive operations? | None. It says never to overwrite original media. |
| Credentials? | It says to keep API keys out of prompts and source control. No keys are present. |
| Security concerns? | No attempt to override safety rules or hide instructions was found. Three points conflict with this studio's policy and were not adopted (see below): music by default, use of yt-dlp for platform videos, and proceeding on assumptions instead of asking first. |
| Licence and redistribution | The archive has no LICENSE or NOTICE file. Redistribution rights are therefore unconfirmed, so none of its text is copied into this repository. Useful ideas were rewritten in original words. |
| Third-party repositories it recommends | Not installed, not cloned, not reviewed for licences. It states that one of them (a DaVinci Resolve skill) is CC BY-NC 4.0, which would not suit monetised work without permission. |

## What was useful, and where it went

| Idea in the supplied skill | Already in the original studio? | Decision | Where it now lives |
|---|---|---|---|
| A story-design stage: thesis, viewer promise, cold open, chapter beats, re-hooks, an ending that pays off the opening | No | Adopted, rewritten | `MASTER_PROMPT.md` section 13, `.claude/skills/faceless-youtube-studio/SKILL.md` |
| Numbered stage deliverables | Partly | Adopted | `MASTER_PROMPT.md` section 34, `templates/project-template/` |
| Research dossier and claim ledger | Claim ledger yes | Adopted (dossier added) | `templates/research/`, `MASTER_PROMPT.md` section 12 |
| Reference analysis protocol: timestamped breakdown, separate observation from interpretation, three or more videos per channel when possible, mark low confidence | Partly | Adopted, rewritten | `skills/reference-analysis/SKILL.md`, `references/` |
| "Reject the first draft if" quality bar | No | Adopted, rewritten | `MASTER_PROMPT.md` section 36 |
| Delivery checklist | Partly | Adopted | `MASTER_PROMPT.md` section 37 |
| Loudness starting point: about -14 LUFS integrated, true peak at or below -1 dBTP | No | Adopted as a default and made measurable | `documentation/audio-mixing-standard.md`, `scripts/audio-analysis/mix_audio.py` |
| Production script columns | Similar | Merged | `templates/script/script-template.md` |
| Shot list columns | Similar | Compared; original columns kept | `templates/storyboard/shotlist.csv` |

## What was not adopted, and why

| Idea | Why not |
|---|---|
| Use music to support emotional movement and duck it under speech | This studio has no background music by default, and music needs explicit approval. |
| Installing the seven recommended third-party repositories | Licences and maintenance unchecked; the studio's dependency policy forbids silent installs. |
| Remotion or DaVinci Resolve as default tools | HyperFrames is the default renderer; alternatives only when justified. |
| yt-dlp for reference videos | Platform terms and the user's rights must be checked first; the studio asks before any download. |
| "Ask only when blocked, otherwise assume and proceed" | The studio is permission-first for installs, downloads, paid or cloud services and publishing. |
| Multi-agent review step | Optional and tool-dependent; mentioned nowhere as a requirement. |
| Character-continuity guidance for AI generation | AI visuals are off by default here. |

## Record of changes

- The original `faceless-youtube-studio` skill is preserved word for word at `documentation/history/original-faceless-youtube-studio-SKILL.md`, with the original README, install notes, rights notes, workflow and reference stubs next to it.
- The updated project skill is `.claude/skills/faceless-youtube-studio/SKILL.md`; the long detail is in `MASTER_PROMPT.md`.
- The previously installed skill on the user's computer and the HyperFrames skills were not changed or removed.
- The supplied archive is not stored in this repository. Its checksum is recorded above so it can be matched later.

## Remaining risks

- The supplied skill's authorship and licence are unknown. If the author confirms an open licence, the notes above can be upgraded from "rewritten ideas" to attributed reuse.
- This audit read the text; it cannot prove that the text is free of subtle manipulation. Anyone reusing the archive should read it again themselves.
