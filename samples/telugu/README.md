# Telugu sample: status, not finished

**This sample is not complete. There is no Telugu video yet.** What exists is the composition and its Telugu typography, verified in still frames. The narration is missing because no Telugu voice is available on the computer used to build the studio, and the studio does not use paid or cloud voices without the user's approval.

| Item | Status |
|---|---|
| Composition (`index.html`) | Built and checked: 0 lint errors, 0 warnings, contrast 9 of 9 samples pass |
| Telugu shaping | Verified in nine snapshots (see `documentation/images/telugu-composition-typography.jpg` in the repository root): conjuncts such as స్థానం, శ్రా and ర్మా, vowel signs and mixed Telugu and Latin text render correctly with Noto Sans Telugu |
| Telugu text | Written by an AI assistant as a translation of the English sample. **A native Telugu reader must review it before publication.** See `script.md`. |
| Narration | Missing: needs a voice source (see below) |
| Sound effects | Ready: the same cue plan as the English sample would apply once the narration timing is measured |
| Rendered video | Not rendered |

## What is needed to finish it

One of these, chosen by the user:

1. A Telugu voice recording of the narration lines in `script.md` (the person who records owns the recording and decides whether it may be published).
2. A Telugu text-to-speech voice the user approves, including any cost, the service that receives the text, and its terms for published audio.
3. Publish the sample as a silent typography demonstration, clearly labelled as having no narration.

Then:

```text
python scripts/audio-analysis/analyze_voice.py samples/telugu/voice/narration.wav --out samples/telugu/voice/analysis
python scripts/voice-timing/build_cue_sheet.py --voice-map ... --events samples/telugu/audio/events.csv --sfx-manifest assets/sfx/manifest.json --out samples/telugu/audio/cue-sheet.csv
python scripts/audio-analysis/mix_audio.py --voice ... --cues ... --sfx-dir assets/sfx --out-dir samples/telugu/audio
python scripts/quality-control/check_mix.py ...
```

Retime the animation in `index.html` to the Telugu narration (the current timing follows the English narration), uncomment the audio element, then render with `scripts/render/render.ps1` and run the checks.

## Footage and credits

Same two Pexels clips as the English sample; see `assets/footage/README.md`. Fonts are under the SIL Open Font License.
