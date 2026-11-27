# Scripts reference

All scripts are plain PowerShell 5.1 or Python 3 (standard library only) and call FFmpeg and FFprobe. None of them install anything, download anything or send data off the computer. Paths are relative to the repository root unless noted.

| Script | Purpose |
|---|---|
| `system-audit/audit.ps1` | Inspect the computer, test encoders, recommend settings, write `system-report.json` |
| `system-audit/preflight.ps1` | Original quick preflight (kept for compatibility) |
| `audio-analysis/analyze_voice.py` | Measure a narration file: loudness, speech regions, pauses, emphasis. Writes `voice-map.json` and `voice-segments.csv` |
| `audio-analysis/make_sfx.py` | Generate the original sound-effect library with FFmpeg (no downloads) |
| `voice-timing/build_cue_sheet.py` | Turn a voice map and a list of visual events into a sound-effect cue sheet |
| `audio-analysis/mix_audio.py` | Build the sound-effect bus and the final mix from the cue sheet |
| `quality-control/check_mix.py` | Verify the mix: effects sit under the voice, no clipping, loudness, peaks, gaps |
| `quality-control/check_video.py` | Verify a rendered MP4: size, frame rate, codec, audio, black frames, frozen frames |
| `quality-control/check_repo.py` | Public-safety scan: secrets, personal paths, large files, binaries |
| `quality-control/validate_skills.py` | Check that every `SKILL.md` has valid front matter |
| `render/render.ps1` | Render a HyperFrames project on the CPU with low-memory settings and the installed Chrome |
| `setup/setup-skill.ps1` | Copy the skill into the user's Claude Code skills folder (asks first) |
| `setup/install-hyperframes.ps1` | Install the HyperFrames plugin (asks first) |
| `reference-analysis/analyse-reference.ps1` | Sample frames and metadata from a reference video |

## Command lines

```text
python scripts/audio-analysis/analyze_voice.py <audio> --out <dir> [--min-pause 0.18] [--sentence-pause 0.40]
python scripts/audio-analysis/make_sfx.py --out assets/sfx
python scripts/voice-timing/build_cue_sheet.py --voice-map <voice-map.json> --events <events.csv> \
       --sfx-manifest assets/sfx/manifest.json --out <cue-sheet.csv> [--snap-window 0.35]
python scripts/audio-analysis/mix_audio.py --voice <voice.wav> --cues <cue-sheet.csv> --sfx-dir assets/sfx \
       --out-dir <dir> [--target-lufs -14] [--no-duck]
python scripts/quality-control/check_mix.py --voice <voice-norm.wav> --sfx-bus <sfx-bus.wav> --mix <mix.wav> \
       --cues <cue-sheet.csv> --voice-map <voice-map.json> --report <report.json>
python scripts/quality-control/check_video.py <video.mp4> --width 1920 --height 1080 --fps 30 --report <report.json>
python scripts/quality-control/check_repo.py [--root .]
python scripts/quality-control/validate_skills.py [--root .]
powershell -File scripts/system-audit/audit.ps1 [-OutFile system-report.json]
powershell -File scripts/render/render.ps1 -Project <project-dir> -Output <file.mp4> [-Quality looks|draft|delivery] [-Workers 1]
```

## Events file (`events.csv`)

One row per visual moment that might deserve a sound. Times are seconds on the final timeline.

```text
scene_id,event_id,visual_event,event_time_s,event_type,importance,anchor_hint
S01,E01,Headline enters,1.20,entrance,functional,
S01,E02,Number counter lands,3.10,number,functional,
S02,E03,Map pin drops,6.80,map-pin,functional,
S02,E04,Soft background swell,0.00,ambience,decorative,
```

- `event_type`: `entrance`, `exit`, `transition`, `number`, `map-pin`, `ui`, `impact`, `ambience`.
- `importance`: `functional` (helps the viewer notice something) or `decorative`.
- `anchor_hint`: optional free text (the word or phrase the event belongs to).

## Cue sheet (`cue-sheet.csv`)

```text
cue_id,scene_id,event_id,visual_event,event_time_s,cue_time_s,duration_s,effect_file,fade_in_ms,fade_out_ms,
gain_db,nearby_voice_dbfs,voice_state,ducking,snap_note
```

- `cue_time_s`: when the sound starts. It is the event time moved to a safe moment (see below).
- `gain_db`: gain applied to the effect file so its peak lands the required distance under nearby voice peaks.
- `nearby_voice_dbfs`: the voice peak level around the cue (peak of the voice segment before, at and after the cue).
- `voice_state`: `pause`, `speech-start`, `speech-edge`, `over-speech`, or `bed` (a long ambience cue that stays under the voice).
- `ducking`: `none`, `light` or `strong`, with the amount in dB when not `none` (for example `strong -8`).
- `snap_note`: why the cue moved, or why it was kept in place.

## Placement and gain rules (implemented in `build_cue_sheet.py`)

1. An event is moved by at most `--snap-window` seconds (default 0.35) to the nearest safe moment.
2. Safe moments, in order of preference: inside a pause of the voice, a few tens of milliseconds before a speech segment starts, or just after a segment ends.
3. If no safe moment exists inside the window the cue stays on the event time, is marked `over-speech`, gets an extra 6 dB of attenuation and `strong` ducking.
4. Effect peak target: `functional` effects land 12 dB under the nearby voice peak, `decorative` effects 18 dB under it, `ambience` effects 20 dB under it. An effect counts as decorative when either the event or the effect file (see its `class` in the manifest) is decorative.
5. Different effect files get different gains because the gain is computed from each file's measured peak, not set to one fixed level.
6. A cue is never placed over a segment flagged `emphasis` unless it is marked `over-speech`.
7. An `ambience` bed is set against the typical (median) voice peak instead of one loud word, and the mixer ducks it further while the voice speaks.

## Mixing (implemented in `mix_audio.py`)

- Effects are delayed to their cue time, faded, gained and summed into `sfx-bus.wav`.
- Ducking reduces the effect bus while speech is present, using the voice as a side-chain.
- The mix is the voice plus the ducked effect bus. Loudness is normalised to the target (default -14 LUFS integrated) with a peak limiter (ceiling -1.5 dBFS) so the true peak stays at or below -1 dBTP. The checker reports how many dB of limiting the loudest voice peaks needed and warns above 2 dB; if it does, choose a lower target such as -16 LUFS instead of squashing the voice.
- No background music is added.
