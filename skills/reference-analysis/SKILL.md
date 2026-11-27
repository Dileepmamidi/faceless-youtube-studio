---
name: reference-analysis
description: Study reference videos to learn broad production principles (pacing, structure, graphics, typography, sound) without copying anyone's protected work. Produces a timestamped, evidence-labelled analysis, a reference index and an original style bible. Use when the user supplies reference videos or channels, or asks to learn a style.
---

# Reference analysis

Reference videos teach principles. They are never a source of footage, audio, graphics, logos or layouts. Never invent an observation: if a video has not been inspected, its status is **pending**.

## Protocol

1. **Record each reference**: title, creator (as the user stated it or as visible on the video; mark it unconfirmed otherwise), URL if known, duration, format, how it was accessed, date of analysis.
2. **Set the status**: `full` (every part inspected), `partial` (sampled frames and measurements) or `pending` (not yet inspected).
3. **Measure what can be measured**:
   - FFprobe metadata.
   - Cut counts and shot lengths by scene detection (say the method: frame rate, size, threshold).
   - Loudness and pause statistics.
   - A contact sheet of evenly spaced frames with true timestamps. `scripts/reference-analysis/analyse-reference.ps1` samples frames and metadata.
4. **Look** at the frames and write observations with timestamps. Cover: hook and opening pace, structure and chapter breaks, shot scale and framing, camera movement (only where visible), graphics, maps, charts, typography, transitions, colour, sound design.
5. **Separate three layers** for every finding:
   - **Observation**: what is on screen or measured, with a timestamp.
   - **Interpretation**: why it might work.
   - **Principle**: what to apply, in an original way.
6. **Compare** at least three videos per channel where possible. With fewer, mark confidence low.
7. **Record what not to copy**: logos, set designs, distinctive graphic compositions, sequences, music, footage, branding, outlet logos inside screenshot cards.
8. **Write the outputs**:
   - `references/REFERENCE-INDEX.md`: one row per reference with title, creator, URL, status, techniques, lessons.
   - `references/REFERENCE-ANALYSIS.md`: the evidence and findings.
   - `references/STYLE-BIBLE.md`: the original identity this studio takes from the lessons (palette, type, motion, pacing, audio).

## Evidence labels

Mark each finding **observed**, **inferred** or **guessed**, and give a confidence: high, medium or low.

## Limits to state every time

- Stills cannot show camera movement, transitions, sound effects, music or voice pacing.
- Scene detection on small frames counts animated graphics as cuts and misses dissolves, so counts are approximate.
- Silence detection cannot see pauses under a music bed or room tone, so a low pause count does not prove tight editing.
- A title alone does not tell you the creator, the date or the intent.
- Frames sampled every 30 seconds cannot describe cutting rhythm within a minute.

## Never claim

Never write "I watched" unless playback actually happened. Write "I inspected N sampled frames and measured cut counts and loudness".

## Applying the lessons

Turn each lesson into an original rule: pacing targets, how numbers and sources are shown, how chapters are marked, how much footage versus graphics. Then judge a new video against those rules, not against a particular reference.

## Publishing

Reference videos are copyrighted. Keep links and written analysis in a public repository. Never store reference video files, their frames, or contact sheets made from them there.

## Reporting

Finish with the status of each reference (full, partial or pending), the main measurements, the principles taken, the things deliberately not copied, and the questions that need the user (which references matter most, any others to study).
