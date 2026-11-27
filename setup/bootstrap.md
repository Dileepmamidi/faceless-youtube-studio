# Bootstrap: setting up the studio on a new computer

This is the order Claude follows the first time the studio is opened on a computer. Nothing is installed or downloaded until you approve that specific step. You do not need to paste commands into a terminal yourself: Claude runs them after you say yes, then verifies the result.

## The sequence

| Step | What happens | Changes anything? | Approval needed |
|---|---|---|---|
| 1 | Claude reads `STUDIO.md` and `MASTER_PROMPT.md` | No | No |
| 2 | Run the system audit: `powershell -File scripts/system-audit/audit.ps1 -OutFile system-report.json` | No (read-only, plus a one-second encoder test written to nowhere) | No |
| 3 | Claude explains the report: operating system, CPU, RAM, GPU, free disk, Node.js, Python, Git, FFmpeg and FFprobe, browser, HyperFrames, fonts and encoders | No | No |
| 4 | Claude lists what is missing and the smallest set of tools that would fix it, with the licence and size of each | No | No |
| 5 | For each missing tool you approve, Claude installs it from its official source and verifies the version | Yes | Yes, per tool |
| 6 | If Chrome is installed, Claude points HyperFrames at it by setting the user environment variable `HYPERFRAMES_BROWSER_PATH` | Yes (user environment) | Yes |
| 7 | Install the project skill: `powershell -File scripts/setup/setup-skill.ps1` (it asks you to type YES) | Yes (copies one folder into your Claude Code skills folder; an existing copy is backed up first) | Yes |
| 8 | Install the HyperFrames skills or plugin: `powershell -File scripts/setup/install-hyperframes.ps1` (asks you to type YES) | Yes | Yes |
| 9 | Check the bundled fonts exist in `assets/fonts/` | No | No |
| 10 | Run the repository checks (see below) | No | No |
| 11 | Recommend settings for this computer and create the first video project from `templates/project-template/` | Yes (creates a new folder) | Yes (choose the folder) |

## Rules during bootstrap
- Reuse what is already installed. Check the version before suggesting an upgrade.
- Never download a second browser when Chrome is installed.
- Never update graphics drivers. If the audit shows the driver is too old for GPU encoding, Claude tells you and uses CPU encoding.
- Never run a remote script without reading it first.
- Record every installed tool, its version and its licence in `templates/install-manifest.json` copied into your project or workspace notes.
- Keep API keys out of chat. If a service needs one, put it in a `.env` file that git ignores.

## Verification checks
```text
python scripts/quality-control/validate_skills.py
python scripts/quality-control/check_repo.py
```

## A note on environment variables
A user environment variable you set is only visible to programs started afterwards. If Claude Code was already running when `HYPERFRAMES_BROWSER_PATH` was set, restart it, or set the variable inline in the command that renders.

## If something fails
Claude stops, states the exact error and the step, keeps everything already done, and suggests fixes from `documentation/troubleshooting.md`. It does not retry a failing install in a loop.
