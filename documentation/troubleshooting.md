# Troubleshooting

Every entry below is a real problem that came up while building and testing this studio on Windows.

## GPU encoding fails: "Driver does not support the required nvenc API version"

**Symptom:** FFmpeg's `h264_nvenc` encoder reports that the driver does not support the required nvenc API version, naming the required and found versions, and says a newer minimum driver is needed.

**Cause:** the installed FFmpeg build needs a newer NVIDIA driver than you have.

**Fix:** use CPU encoding (`libx264`). The studio's render wrapper uses the CPU by default. Do not use a GPU flag (`--gpu`) with HyperFrames unless a short smoke test passes. The studio never updates drivers; if you want GPU encoding, update the driver yourself and re-run the audit.

## The first render downloads its own browser

**Symptom:** the render log says it is "getting Chrome ready" and "the first use downloads it", then a browser folder of a few hundred MB appears in your user cache.

**Cause:** HyperFrames did not find a browser path and fetched its own headless browser.

**Fix:** before the first render, set the environment variable `HYPERFRAMES_BROWSER_PATH` to your installed Chrome executable. Confirm it with the HyperFrames doctor check, which reports `env: <path>`. If a browser was already downloaded and you do not want it, remove only that cache folder. The studio asks before changing the variable.

## A freshly set environment variable is not visible

**Symptom:** you set `HYPERFRAMES_BROWSER_PATH` but a running terminal or Claude Code session shows it empty.

**Cause:** a user environment variable is only visible to programs started after it was set.

**Fix:** restart the program or session, or set it inline in the same command, for example in PowerShell `$env:HYPERFRAMES_BROWSER_PATH = "<path to chrome.exe>"` before the render command.

## FFmpeg 9: "Unrecognized option 'vsync'"

**Cause:** the `-vsync` option was removed in FFmpeg 9.

**Fix:** use `-fps_mode` instead, for example `-fps_mode passthrough`.

## Windows drive letters break filter options: "No option name near '/Users/...'"

**Symptom:** a filter that takes a file path (for example the stabiliser's `result=` option) fails when the path starts with `C:`.

**Cause:** the colon after the drive letter is read as an option separator in filter strings.

**Fix:** use a relative path, or run the command from the folder that holds the file so no drive letter is needed.

## `drawtext` fails or shows no text

**Cause:** `drawtext` needs a font file path, and the colon in a Windows path must be escaped.

**Fix:** point it at a font file and escape the colon, for example `fontfile='C\:/Windows/Fonts/arial.ttf'`.

## PowerShell silently copies nothing from a file with brackets in its name

**Symptom:** `Copy-Item` on a file such as `Font[wght].ttf` does nothing and reports no error.

**Cause:** square brackets are wildcard characters in PowerShell paths.

**Fix:** use `-LiteralPath`.

## Out of memory, slow or failing renders

**Symptom:** very little free memory, long render setup, or crashes.

**Cause:** each render worker launches its own browser process (roughly 256 MB each) and 8 GB computers often have under 1 GB free.

**Fix:** use one worker and low-memory mode, close other applications (browsers with many tabs are the usual cause), avoid stacking many full-resolution video layers, and keep to 1080p. The render wrapper defaults to one worker.

## Preview or render needs internet

**Symptom:** a scene is blank or animation does not run offline.

**Cause:** the composition loads GSAP from a CDN.

**Fix:** keep an internet connection while rendering, or save GSAP locally and reference the local file.

## HyperFrames lint and check messages

| Message | Meaning | Fix |
|---|---|---|
| `media_variable_src_no_fallback` | a video uses a variable source but has no fallback `src` | add a `src` attribute with a real file as well as the variable binding |
| `first_frame_empty` (warning) | an opening fade makes frame 0 almost fully covered, so a thumbnail from frame 0 would be dark | start the fade at less than full black, or accept it if frame 0 is never used as a thumbnail |
| `container_overflow` | an element, such as an intentionally oversized camera wrapper, extends beyond its clipping parent | mark intentional overflow with `data-layout-allow-overflow` |
| `canvas_covered` (info) | a full-frame background covers the canvas | expected for a video background |

## Telugu text looks cramped or conjuncts break
Check for negative letter-spacing on the element or an inherited rule, per-character animation, a missing `lang="te"`, or a font family that is not the Telugu font. See `documentation/typography.md`.

## Still stuck
Run the system audit, note the exact error text and the step that failed, and ask Claude to look at that step. Keep the logs; do not retry a failing command in a loop.
