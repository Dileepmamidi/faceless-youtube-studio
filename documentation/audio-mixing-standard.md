# Audio mixing standard

This is how the studio places sound effects and mixes them under narration. The rules are implemented in scripts and tested, not only written down. Run `python -m unittest discover -s tests -v` to see the tests.

## Principles

1. The narration is always the dominant sound. It is never edited or re-timed, only scaled by one common gain.
2. Effects are placed from the narration's timing and from visual events, never from arbitrary timestamps alone.
3. Effects sit well under the voice: about 12 to 18 dB below nearby voice peaks as the design target.
4. Different effects get different levels, because gain comes from each file's measured peak and its class.
5. Where an effect has to overlap speech it is quietened further and ducked.
6. No background music by default.

## The workflow

```text
narration.wav
   |  analyze_voice.py
   v
voice-map.json  ----+
                    |   events.csv (from the animation timeline)
                    v          |
              build_cue_sheet.py <---- assets/sfx/manifest.json (make_sfx.py)
                    |
                    v
              cue-sheet.csv
                    |   mix_audio.py (+ narration.wav)
                    v
   voice-norm.wav, sfx-bus.wav, mix.wav, mix-report.json
                    |   check_mix.py
                    v
              check report (PASS / WARN / FAIL), then a listening review
```

Commands are listed in `scripts/README.md`.

## What the voice analysis measures

`analyze_voice.py` finds speech regions, pauses, sentence-like segments, per-segment peak and level, a loudness-based emphasis flag, noise floor, integrated loudness and true peak. It measures sound, not words:

- A pause is not always a sentence end. Pauses of 0.18 to 0.40 s are called commas, 0.40 to 0.90 s sentence pauses, and 0.90 s or more paragraph pauses. These are adjustable.
- Emphasis flags mark segments that are at least one standard deviation louder than the narration's typical level. Loudness is only a proxy for importance.
- The speech threshold adapts to the recording: a synthetic voice with digital silence and a noisy room recording are both handled.
- Confirm boundaries with a transcript or by listening before relying on one.

## Placement rules (`build_cue_sheet.py`)

| Rule | Detail |
|---|---|
| Snap window | An event moves at most 0.35 s (adjustable) to the nearest safe moment. |
| Safe moments | Inside a pause, where the whole effect finishes before the next word if the pause is long enough; 80 ms before a segment starts; 50 ms after a segment ends. |
| No safe moment | The cue stays, is marked `over-speech`, loses a further 6 dB and gets strong ducking. The note names the nearest safe moment so the visual can be retimed instead. |
| Emphasised segments | A cue never lands on one unless it is marked `over-speech`. |
| Large moves | A cue moved more than 0.25 s produces a warning to check the picture still feels in sync. |
| Ambience beds | Kept at their event time and set against the typical (median) voice peak, then ducked while the voice speaks. |

## Gain rules

The effect peak lands under the nearby voice peak by:

| Class | Distance under the voice |
|---|---|
| Functional (helps the viewer notice something) | 12 dB |
| Decorative (the event or the effect file is decorative) | 18 dB |
| Ambience bed | 20 dB |
| Any cue over speech | a further 6 dB |

"Nearby" means the loudest voice peak from 0.5 s before the cue to 0.5 s after it ends, taken from a 50 ms peak envelope, so one loud word elsewhere in a long segment does not set the level. Gain is `target peak - the effect file's measured peak`, never above 0 dB.

## Ducking

The mixer groups cues by their ducking amount and runs each group through a side-chain compressor keyed by the voice. The compressor's ratio is chosen from the narration's own speech level so that the effect bus is reduced by about the amount in the cue sheet (`light -4`, `strong -8`, `strong -6` for beds) while speech is present. Cues in pauses are not ducked.

## Loudness and peaks

- Default target: -14 LUFS integrated. This is a starting point. Content with a high peak-to-average ratio, such as natural narration, may need heavy limiting to reach it.
- A peak limiter with a -1.5 dBFS ceiling keeps the true peak at or below -1 dBTP. The checker reports how many dB of limiting the loudest voice peaks needed and warns above 2 dB. If it warns, choose a lower target (for example -16 LUFS) rather than squashing the voice.
- The same single gain is applied to the voice and the effect bus, so the margins between them are preserved. The limiter acts on the final sum.
- A mono narration is copied to both channels at full level. (A plain mono-to-stereo conversion lowers it by 3 dB and would silently shrink the margin.)
- Measurements average the channels. (FFmpeg's default stereo-to-mono conversion adds 3 dB for identical channels.)

## What `check_mix.py` verifies

| Check | Pass condition |
|---|---|
| loudness | Integrated loudness within 1 LU of the target |
| true-peak | At or below -1 dBTP |
| clipping | No full-scale samples in either channel |
| limiter | Reported; WARN when the limiter pulled the voice down by more than 2 dB |
| margin | At every cue, in the parts no other effect overlaps, the effect peak is at least 10 dB (functional), 16 dB (decorative) or 18 dB (ambience, against the typical voice peak) under the nearby voice peak. These are the design targets minus a 2 dB tolerance. |
| placement | Cues marked pause, speech-start or speech-edge overlap speech by at most 25 percent and are not on an emphasised segment; over-speech cues give a WARN |
| sync | The effect starts within 30 ms of its cue time, by correlating the effect file's first 150 ms against the effect bus; WARN when masked and not verifiable |
| dropout | The mix is never more than 3 dB quieter than the voice while the voice speaks |

The script exits with an error when any check FAILs. A WARN needs a human decision.

## Tested behaviour

The test suite (`tests/test_audio_pipeline.py`) generates synthetic narration and checks, among other things:

- three segments and three pause classes are found at the right times;
- a loud segment is flagged as emphasis;
- cues in pauses stay in pauses; a cue mid-speech is marked over-speech, quietened and ducked; a cue just before speech is moved out of it;
- every class gets the required distance under the voice and different files get different gains;
- a CSV with a byte-order mark (as PowerShell and Excel write) is read correctly;
- the mixed narration equals the source narration up to one common gain;
- the checker FAILS an effect that is far too loud, and FAILS a cue built 80 ms late;
- the effect files start and end without a jump.

Bugs the tests and trial mixes found and fixed while building this: a mono-to-stereo conversion that lowered the voice 3 dB; a stereo-to-mono measurement that added 3 dB; clipped measurements of stems above 0 dBFS; a cue builder that ignored the effect's length when fitting it into a pause; ambience set against the single loudest word; and the byte-order mark in CSV files.

A trial run on a 27.6 s synthetic-voice narration with 9 events produced 26 passes, 5 warnings and 0 failures. The warnings were three cues deliberately left over speech, 2.5 dB of limiting, and one sync check that could not be verified because a ducked effect sat under the ambience bed.

## What is not verified

- **Listening.** The checks are measurements. Whether the effects sound right, feel in sync and stay out of the way of the words must be judged by listening, on headphones and on the speakers the audience will use. State "listening review pending" until someone has done it.
- **Important words.** Without a transcript the studio cannot know which words matter. The emphasis flag and your own reading of the script are the only guides. With a transcript, put the key words' times into `events.csv` as `anchor_hint` notes and keep effects away from them.
- **Real narration.** The trial used a synthetic voice. Natural speech has more varied pauses, breaths and noise; tune `--min-pause` and `--sentence-pause` on real recordings.
- **Ducking accuracy.** The ducking amounts are approximate. Verify the result with the checker and by ear.
