---
name: hyperframes-workflow
description: Verified workflow for building and rendering Faceless YouTube Studio videos with HyperFrames (HTML to video). Covers project scaffolding, sub-composition scenes, variables, local fonts, silent footage, lint and check loop, snapshots, CPU rendering with the installed Chrome, and common warnings. Use when creating, editing, checking or rendering a HyperFrames composition.
---

# HyperFrames workflow

These facts were verified with HyperFrames 0.9.102 on a Windows laptop with 8 GB of RAM. Check `--help` for the installed version before relying on a flag, and read the installed HyperFrames documentation rather than guessing options.

## Scaffold

```text
init <name> --skip-skills --non-interactive --resolution 1080p
```

- `--skip-skills` stops the scaffold installing skills (installing skills is the user's decision).
- `--non-interactive` uses the bundled blank template and needs no network. It fails rather than overwriting a non-empty folder.
- Put `data-fps="30"` on the root composition; the default render frame rate is 30 if it is absent.
- The project folder gets `index.html`, `hyperframes.json`, `meta.json`, `package.json` and agent instruction files. The `package.json` scripts call `npx --yes`, which can download packages; run the CLI directly instead.

## Scenes

- Build each scene as a sub-composition file in `compositions/*.html` and mount it from `index.html` with a host element that has `data-composition-src`, `data-start`, `data-duration` and size.
- The scene file's content is wrapped in `<template>`. Styles and scripts outside `<template>` are dropped.
- Three ids must match: the host element id, the scene root's `data-composition-id`, and the key in `window.__timelines[id]`. A mismatch makes each render wait about 45 seconds per scene and then show static frames.
- Use `fromTo`, not `from`, inside scenes: the host re-seeks the scene each time it is shown.
- Keep one paused root timeline per composition. Never nest a scene's timeline into the root's.
- Size the scene root with `inset: 0`; keep ids unique across the whole page by prefixing them.

## Variables

- Declare variables on the scene root with `data-composition-variables` (a JSON array of `id`, `type`, `label`, `default`; types include string, number, color, boolean, enum).
- Bind text with `data-var-text="id"` and media sources with `data-var-src="id"`.
- A video bound with `data-var-src` also needs a normal fallback `src`. Lint reports `media_variable_src_no_fallback` otherwise.
- Override a variable per mount with `data-variable-values` on the host element.
- Read variables in script with `window.__hyperframes.getVariables()` once at start.

## Media

- Silent footage: `muted playsinline`. A timed video with neither sound nor `muted` fails lint.
- **Never call `play()`, `pause()` or seek on media.** The renderer controls media time. Do not add autoplay or loop for timed clips; make the clip as long as its slot.
- Give timed elements `class="clip"`, `data-start` and `data-duration`.
- Every `<audio>` needs an `id`, `data-start` and `data-duration`. Overlapping audible clips in one Studio track draw a `duplicate_audio_track` warning; give the effect a duration so lint does not treat it as running to the end.

## Layers and camera

Inside the scene root, a camera wrapper (oversized so edges never show) carries the only camera movement. Put the base gradient, the footage, the light effects and the grain in it, in that order, then place the readability scrim, the text, and the fade-to-black layer outside it, with the fade on top. Footage has no transform of its own. Mark an intentionally oversized wrapper with `data-layout-allow-overflow` (otherwise `check` reports `container_overflow`).

## Fonts and Telugu

- Declare fonts with local `@font-face` rules from `assets/fonts` and use distinct family names, `InterLocal` and `NotoTeluguLocal`. A plain name that matches a bundled family can make the compiler fetch it from a remote font service; distinct names avoid any font request.
- Scope the Telugu face with `unicode-range: U+0C00-0C7F, U+200C-200D` so Latin text uses Inter and Telugu falls through.
- Animate Telugu as whole lines (or whole words). Never split by character.
- Give the mask around an animated Telugu line generous vertical padding; use `lang="te"`; remove any negative letter-spacing inherited from a template.
- Check shaping in snapshots from the real renderer.

## The loop

1. Write or edit.
2. `lint`.
3. `check --json` (read errors and warnings; a lint error stops the layout and contrast checks from running).
4. `snapshot` at the seconds you care about (for example `--at 0.5,1.2,2,4,6,7.5`) and look at the images.
5. Fix, repeat.
6. Render a short draft.

Lint and check messages seen in practice:

| Message | Meaning and fix |
|---|---|
| `media_variable_src_no_fallback` | Add a fallback `src` to the video |
| `first_frame_empty` | An opaque layer (such as an opening fade) covers frame 0; start the fade a little below fully opaque, or accept it as intentional |
| `container_overflow` | An element extends beyond its container; mark intentional overflow with `data-layout-allow-overflow` |
| `sweep_static` | Nothing moved under seeking; expected on a still test scene |
| `nested_structure_needs_subcomposition` | A timed element contains nested elements; move the content into a sub-composition |
| `duplicate_audio_track` | Overlapping audible clips; give clips durations or separate lanes |
| `text_below_floor` | Text under 28 px at 1080p; enlarge it or mark it as texture |
| `canvas_covered` (info) | Footage covers the canvas; expected for a full-bleed background |

## Render

```text
render . -o <file.mp4> --format mp4 --quality looks --fps 30 --workers 1 --low-memory-mode
```

- Use the wrapper `scripts/render/render.ps1` so the safe settings and browser path are applied every time.
- `looks` is the default first-real-encode quality (CRF 16). `draft` is the fast, low-quality mode for iterating. `delivery` is for finals.
- **Do not pass `--gpu`** on this class of machine. NVENC fails when the driver is older than the FFmpeg build needs ("Driver does not support the required nvenc API version"). Use CPU encoding.
- One worker and low-memory mode on 8 GB or less. Each worker is a separate browser process (about 256 MB).
- An 8-second 1080p title took about three minutes with one worker on the reference laptop. Measure on the user's own machine.
- The render output includes the audio from `<audio>` elements and footage; verify with FFprobe that the audio stream exists.
- A short clip may come out one frame long; verify the frame count.

## Browser

Set `HYPERFRAMES_BROWSER_PATH` to the installed Chrome (or Edge) executable before the first render. Without it, the first render downloads its own Chrome Headless Shell (about 284 MB) into a cache in the user's profile. Ask before setting a user-level variable; programs already running do not see it, so set it inline for the render command in the current session. Confirm with the read-only health check that the browser source is the environment variable. Never download another browser.

## Telemetry

`telemetry disable` turns off anonymous usage reporting. Mention it to the user and apply it if they ask.

## After rendering

Probe the file (size, duration, frame rate, frame count, codec, audio). Run `scripts/quality-control/check_video.py`. Extract frames with true timestamps. Analyse the audio of the rendered file. State what is automated and what still needs a person to watch and listen.
