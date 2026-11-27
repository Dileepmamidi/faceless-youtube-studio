# Dependency policy

How the studio treats the tools it depends on. The goal is a lightweight setup that never surprises you.

## Principles
1. **Reuse first.** Detect what is already installed (FFmpeg, Node.js, Python, Git, Chrome, HyperFrames, fonts) and use it. Do not reinstall or upgrade a working tool just to match a version.
2. **Ask before installing.** Before any install or download, say what it is, why it is needed, its licence, its size, the exact command or source, and what it changes. Install only after a clear yes.
3. **Smallest set.** Install only what the current video needs. The catalogue in `config/repositories.json` is a list of tools to evaluate, not a to-do list. Never install optional repositories silently or all at once.
4. **Inspect before running.** Read a project's current README, dependencies, maintenance state and exact LICENSE before using it. Never run a remote script without reading it.
5. **Record it.** Write the tool, version, source and licence into the install manifest (`templates/install-manifest.json`).
6. **Verify it.** After an install, check the version and run a small test. Do not assume it worked.
7. **Keep secrets out.** API keys go in an ignored `.env` file, never into chat, scripts or git.

## Browsers
- If Chrome is installed, point HyperFrames at it with `HYPERFRAMES_BROWSER_PATH` after asking.
- Never let a render download another browser. If a render log says it is "getting Chrome ready" or "downloads it", stop and set the variable first. See `documentation/troubleshooting.md`.

## Drivers and system settings
- Never update drivers.
- Never change system-wide settings without asking. Prefer user-level settings over machine-level ones.

## Heavy optional components
These need extra approval because of size, memory or accuracy limits:
- Speech-to-text models (Telugu usually needs a larger multilingual model).
- Text-to-speech engines, especially cloud or paid ones.
- Local music or image generation models. Music is off by default.
- Additional render engines (alternatives to HyperFrames) are used only when there is a concrete reason.

## Licences
- Check each tool's licence before bundling it or copying its code. Prefer calling an upstream tool under its own licence over copying it.
- Some community skills carry non-commercial licences. Do not use those for monetised work without separate permission.
- This repository bundles only two open-licence fonts. See `THIRD_PARTY_NOTICES.md`.
