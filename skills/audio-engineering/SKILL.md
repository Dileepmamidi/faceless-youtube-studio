---
name: audio-engineering
description: Narration-timed sound design and mixing for the Faceless YouTube Studio. Analyses a voice recording, builds a sound-effect cue sheet from visual events, mixes effects under the voice with ducking, and verifies loudness, peaks and effect-to-voice margins. Use when adding sound effects, mixing audio, fixing effect volume or placement, or checking a mix. No background music by default.
---

# Audio engineering

Goal: sound effects that follow the narration and the visuals, sit clearly under the voice, never hide a spoken word, and are checked with measurements rather than assumed.

The scripts named here are described in `scripts/README.md`. Run them; do not re-implement them.

## Rules

1. The voice is always the dominant audio.
2. No background music unless the user explicitly asks for it for this project.
3. Effects sit about 12 to 18 dB below nearby voice peaks as a starting guideline, adjusted by measurement and by listening.
4. Decorative effects are quieter than functional ones. Do not give every effect the same volume.
5. Duck effects where they overlap important narration.
6. Avoid harsh clicks, loud impacts and heavy bass. Use natural fades.
7. Never let an effect hide a spoken word.
8. Never alter, trim, re-time or normalise the user's original recording. The mix is a new file.
9. Do not claim you listened. If you cannot play audio, report "listening review pending".

## The workflow

### Step 1: measure the narration

```text
python scripts/audio-analysis/analyze_voice.py <audio> --out <dir> [--min-pause 0.18] [--sentence-pause 0.40]
```

Outputs `voice-map.json` and `voice-segments.csv`: loudness, speech regions, pauses, sentence-like segments, per-segment level and emphasis flags. Use the default thresholds first. Say what the analysis cannot tell you: it does not know the words, a pause is not a sentence, and emphasis is a loudness proxy.

If the narration is split into clips, join them with the planned gaps into a new file first, and keep the clips unchanged.

### Step 2: make sure there are effects to place

```text
python scripts/audio-analysis/make_sfx.py --out assets/sfx
```

This synthesises the original effect library with FFmpeg and writes `assets/sfx/manifest.json`. No download is involved. Any other effect needs the user's approval and a recorded licence.

### Step 3: list the visual events

Write `events.csv`:

```text
scene_id,event_id,visual_event,event_time_s,event_type,importance,anchor_hint
```

- Times come from the composition's timeline, in seconds on the final timeline.
- `event_type`: `entrance`, `exit`, `transition`, `number`, `map-pin`, `ui`, `impact`, `ambience`.
- `importance`: `functional` (helps the viewer notice something) or `decorative`.
- One row per motivated moment. Never one per cut.

### Step 4: build the cue sheet

```text
python scripts/voice-timing/build_cue_sheet.py --voice-map <voice-map.json> --events <events.csv> \
       --sfx-manifest assets/sfx/manifest.json --out <cue-sheet.csv> [--snap-window 0.35]
```

Columns:

```text
cue_id,scene_id,event_id,visual_event,event_time_s,cue_time_s,duration_s,effect_file,fade_in_ms,fade_out_ms,
gain_db,nearby_voice_dbfs,voice_state,ducking,snap_note
```

Placement and gain rules as implemented:

1. An event moves at most `--snap-window` seconds (default 0.35) to the nearest safe moment.
2. Safe moments in order of preference: inside a pause, a few tens of milliseconds before a speech segment starts, just after a segment ends.
3. If none exists in the window, the cue stays put, is marked `over-speech`, gets 6 dB extra attenuation and `strong` ducking.
4. Effect peak targets: functional 12 dB under the nearby voice peak, decorative 18 dB, ambience 20 dB.
5. Gain is computed from each file's measured peak, so different effects get different gains.
6. No cue over a segment flagged `emphasis` unless it is marked `over-speech`.

### Step 5: review the cue sheet before mixing

- Every cue belongs to a real visual event.
- No effect on every cut.
- Decorative cues are quieter than functional ones.
- Each `over-speech` row has a reason, or is moved by hand into a pause (change the event time or the animation, then rebuild).
- No harsh effects, no heavy bass, fades on every cue.
- The number of cues suits the length. A short video needs a handful.

### Step 6: mix

```text
python scripts/audio-analysis/mix_audio.py --voice <voice.wav> --cues <cue-sheet.csv> --sfx-dir assets/sfx \
       --out-dir <dir> [--target-lufs -14] [--no-duck]
```

Writes `sfx-bus.wav` and `mix.wav`. Effects are delayed to the cue time, faded, gained and summed. Ducking lowers the effect bus while speech is present. The mix is voice plus ducked effects, normalised to the target (default -14 LUFS integrated) with a peak limiter (ceiling -1.5 dBFS) so the true peak stays at or below -1 dBTP. The checker reports how many dB of limiting the loudest voice peaks needed and warns above 2 dB; if it does, choose a lower target such as -16 LUFS instead of squashing the voice. Use `--no-duck` only for comparison.

### Step 7: check the mix

```text
python scripts/quality-control/check_mix.py --voice <voice-norm.wav> --sfx-bus <sfx-bus.wav> --mix <mix.wav> \
       --cues <cue-sheet.csv> --voice-map <voice-map.json> --report <report.json>
```

| Check | Pass |
|---|---|
| Integrated loudness | Within 1 LU of the target |
| True peak | At or below -1 dBTP |
| Clipping | None |
| Functional effect peaks | Design target 12 dB under nearby voice peaks; the check passes at 10 dB or more |
| Decorative effect peaks | Design target 18 dB under; passes at 16 dB or more |
| Ambience peaks | Design target 20 dB under the typical (median) voice peak; passes at 18 dB or more |
| `over-speech` cues without ducking | None |
| Unintended gaps | None |

When a check fails, fix the cue sheet or the effect, rebuild and recheck. Report each check as passed, failed or not run, with the value.

### Step 8: after rendering

Analyse the audio of the rendered video, not only `mix.wav`, to confirm the file carries the checked mix and the loudness and peaks are unchanged.

## Cautions

- A quiet recording can raise its noise floor when normalised to a target. Look at the noise floor and the peaks first.
- Laptop speakers do not reproduce very low frequencies. A very low effect may be inaudible there and still use up headroom. Prefer effects with energy in the mid range.
- A waveform proves timing and level, not quality. Ask the user to listen on headphones and on the speakers they will actually use.

## Report format

Two lists: **Measured** (values from the scripts) and **Pending** (listening review, subjective balance). Never write "sounds good" unless a person listened and said so.
