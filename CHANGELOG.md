# Changelog

All notable changes to this project are recorded here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/).

The original studio files, before this release, are preserved unchanged in `documentation/history/`.

## [0.1.0] - 2026-11-27

First public release. It turns the original Windows-first Faceless YouTube Studio skill into a complete, reusable repository.

### Added
- `MASTER_PROMPT.md`: the detailed operating specification for Claude, separate from the README.
- A beginner-friendly `README.md`, `STUDIO.md` (permanent rules), `THIRD_PARTY_NOTICES.md` and a standard MIT `LICENSE`.
- Setup guides: `setup/bootstrap.md`, `setup/system-requirements.md` and `setup/dependency-policy.md`.
- Documentation: typography, map animation guidance, licensing, and troubleshooting based on problems found while building the studio.
- A project template (`templates/project-template/`) with one isolated folder layout per video, plus storyboard, script, research and audio cue sheet templates.
- Scripts (see `scripts/README.md`): a system audit, voice analysis, a sound-effect cue-sheet builder, an audio mixer, mix and video quality checks, a public-safety scan, a skill validator and a CPU render wrapper.
- A sound-effect workflow that places effects from narration timing and visual events, sets each effect's level from the nearby voice level, and ducks effects under speech.
- Two bundled open-licence fonts (Inter and Noto Sans Telugu) with their licence texts.
- `incoming/` for personal material that is never committed.
- A `.claude/skills/` project skill so the studio loads automatically when the repository is opened in Claude Code.

- `samples/english`: a 14.9 s rendered sample with narration, footage, diagram and a checked sound-effect mix. `samples/telugu`: composition and typography only; narration and video pending.
- Ten generated sound effects (`assets/sfx/`, CC0) and 16 automated tests for the audio pipeline.

### Changed
- The repository layout was reorganised: the original `docs/`, `scripts/` and `templates/` content was moved into `setup/`, `documentation/`, `scripts/` subfolders and `templates/` subfolders. The original loose templates remain in `templates/`.
- The sound-effect cue sheet now records scene, visual event, cue time, duration, effect file, fades, gain, nearby voice level and ducking.
- Original rules were carried forward: permission before installs and downloads, no background music by default, Telugu animated as whole words or lines, no copying of reference creators' work, and no publishing without approval.

### Preserved
- The original skill text, README, install notes, rights notes, workflow, reference notes and style notes, unchanged, in `documentation/history/`.
- The original configuration files in `config/` and the original helper scripts (moved, not rewritten).

### Known limitations
- Sample videos are added only after they are rendered and verified.
- Playback and listening review of rendered videos is done by a person. Automated checks cover measurements only.
- No map generator script exists yet. `documentation/map-animation.md` is guidance.
- Telugu text-to-speech is not available offline on most computers. Telugu narration needs a recording or an approved voice source.
