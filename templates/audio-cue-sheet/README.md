# Audio cue sheet

Sound effects are placed from the narration and from visual events, not from arbitrary timestamps. The voice is always dominant: effects land roughly 12 to 18 dB under the nearby voice peaks, duck under speech, use natural fades and never cover a spoken word. There is no background music by default.

The full column definitions and placement rules are in `scripts/README.md`. Run the commands below from the repository root, replacing `<project>` with your video project's folder. Each command only reads and writes the files you name.

## Files in this folder
| File | Purpose |
|---|---|
| `events.csv` | Copy it into your project's `voice/` folder and list every visual moment that might deserve a sound. Two example rows are included |
| `cue-sheet.csv` | The empty cue sheet (header only). `build_cue_sheet.py` fills it in |

## The workflow

1. **Analyse the narration.** Measure loudness, speech regions, pauses and emphasis:
   ```text
   python scripts/audio-analysis/analyze_voice.py <project>/voice/narration.wav --out <project>/voice/analysis
   ```
   This writes `voice-map.json` and `voice-segments.csv`.

2. **List the visual events.** Copy `events.csv` to `<project>/voice/events.csv` and add one row per moment, with the event time in seconds on the final timeline, its type (`entrance`, `exit`, `transition`, `number`, `map-pin`, `ui`, `impact`, `ambience`) and its importance (`functional` or `decorative`). Use only moments that help the viewer notice something. Never put a sound on every cut.

3. **Build the cue sheet.** Events are moved a short distance (default 0.35 s at most) to a safe moment, such as a pause, and each effect's gain is set from its own measured peak and the nearby voice level:
   ```text
   python scripts/voice-timing/build_cue_sheet.py --voice-map <project>/voice/analysis/voice-map.json --events <project>/voice/events.csv --sfx-manifest assets/sfx/manifest.json --out <project>/voice/cue-sheet.csv
   ```

4. **Review the cue sheet by hand.** Open it and read `voice_state`, `ducking` and `snap_note`. Remove or soften anything that feels decorative or crowded. Cues marked `over-speech` need extra care.

5. **Mix.** Build the effects bus and the final mix:
   ```text
   python scripts/audio-analysis/mix_audio.py --voice <project>/exports/drafts/audio/voice-norm.wav --cues <project>/voice/cue-sheet.csv --sfx-dir assets/sfx --out-dir <project>/exports/drafts/audio
   ```

6. **Check the mix.** Verify that effects sit under the voice, nothing clips, loudness and true peak are within target and there are no gaps:
   ```text
   python scripts/quality-control/check_mix.py --voice <project>/exports/drafts/audio/voice-norm.wav --sfx-bus <project>/exports/drafts/audio/sfx-bus.wav --mix <project>/exports/drafts/audio/mix.wav --cues <project>/voice/cue-sheet.csv --voice-map <project>/voice/analysis/voice-map.json --report <project>/exports/drafts/audio/mix-report.json
   ```

## A word on listening
These checks measure levels and timing. They cannot tell you how the mix sounds. A person must listen to the final mix, ideally on headphones and on speakers, and note the result in the project's QA report. Until then, listening review is still pending.
