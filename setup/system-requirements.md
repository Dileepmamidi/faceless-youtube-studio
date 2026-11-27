# System requirements

The studio is Windows-first. The scripts are PowerShell 5.1 and Python 3 and call FFmpeg, so other systems may work, but only Windows has been used.

## Software

| Tool | Needed for | Notes |
|---|---|---|
| Windows 10 or 11 (64-bit) | everything | Other systems untested |
| Claude Code | running the studio | Desktop app or command line |
| Node.js 22 or newer | HyperFrames | |
| FFmpeg and FFprobe | probing, audio, encoding, checks | Must include `libx264`. The `whisper` filter is optional and needs a model file you approve separately |
| Python 3 | audio analysis, cue sheets, checks | Scripts use only the standard library. Developed and tested on 3.13. Other 3.x versions are expected to work but are untested |
| Git | version control, publishing | |
| Google Chrome or Chromium | frame capture by HyperFrames | Reused, never downloaded again |
| HyperFrames | rendering | Installed after approval |

## Hardware tiers

| | Minimum | Recommended |
|---|---|---|
| CPU | 4 cores | 6 or more cores |
| Memory | 8 GB (one render worker, close other apps) | 16 GB or more |
| Free disk | 10 GB | 30 GB or more on an SSD |
| GPU | not required | Optional. Used only if the encoder smoke test passes |

## What to expect
- 1920x1080 at 30 fps is the default on every tier.
- On the minimum tier use one worker and low-memory mode. Rendering is slower, not impossible.
- 4K is not recommended until a 5 to 10 second benchmark render shows it is practical.
- GPU video encoding (NVENC) needs a graphics driver recent enough for the installed FFmpeg build. If it is too old, FFmpeg reports an error and the studio uses CPU encoding. The studio never updates drivers.

## Reference machine
The author's test machine is a laptop with an 8-core CPU (12 threads), about 7.7 GB of memory (often less than 1 GB free) and a 4 GB graphics card. It renders 1080p on the CPU with one worker. For example, an 8-second title with a video background took about 3 minutes 10 seconds. Performance depends on the computer, other running programs and the content, and is not guaranteed.

## Checking your own computer
Run the audit. It reads the computer and recommends settings without changing anything:

```text
powershell -File scripts/system-audit/audit.ps1 -OutFile system-report.json
```
