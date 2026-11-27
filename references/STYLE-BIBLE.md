# Style bible: the studio's default original style

This is the studio's own default identity. It continues the palette and type tested in the sample compositions and takes only general principles from the reference analysis. A channel or project can override any item.

## Identity

- **Feel:** serious, data-led, cinematic. Dark grounds with warm amber highlights. No on-camera presenter.
- **Palette:** ground `#05070b`, deep teal `#16324a`, glow blue `#468cbe`, amber accent `#f2a33a`, off-white text `#f4f1ea`.
- **Colour roles:** amber marks the one thing to look at; teal is the secondary series; greys carry context.
- **Evidence cards:** documents and quotes appear as light cards on the dark ground so they read as evidence.

## Typography

- English: Inter. Telugu: Noto Sans Telugu. Both are local files in `assets/fonts/` under the SIL Open Font License.
- Sizes at 1080p: hero headline about 150 px (Telugu) with a 66 px English line; body or labels 40 to 60 px; nothing under 28 px.
- Animate Telugu as whole words, lines or groups only, never single code points; never apply letter-spacing to Telugu. Verify shaping in real output frames.
- Check contrast against the footage actually behind the text; use a darkening scrim.

## Motion

- Smooth ease-outs of 0.5 to 0.8 s, restrained travel (12 to 24 px), one idea per move.
- Entrances and exits mirror each other. No spinning, bouncing or glitch transitions.
- Camera: a slow push of 4 to 8 percent over a scene with a small drift. When the footage already moves, reduce the push.
- Charts draw in with the narration, then hold. Maps zoom with one continuous move.

## Visual techniques and when to use them

| The narration is about | Use |
|---|---|
| A place or facility | Real footage or a photograph, with a label chip |
| A route, location or spread | Animated map with pins and one camera move |
| A change over time | Timeline or line chart with one highlighted point |
| A number or comparison | Big-number card, then a bar or donut chart with its source line |
| A claim from a document | Paper card with the key sentence highlighted and the source named |
| A person speaking | Quote card with attribution |
| A process | Simple 2D diagram |
| A chapter change | Short text card |

Every visual must say something the narration refers to. No stock footage as filler.

## Pacing

Proposed from the measured references and to be tuned to the narration:

- Average visual length about 3 to 5 s; holds of 8 s or more only for charts or maps that need reading time.
- A denser opening: roughly twice the later rate of visual change in the first minute.
- A chapter card every few minutes.
- Visuals follow the narration; never stretch or cut the narration to fit pictures.

## Audio

- The narration is primary and is never altered except by one common gain.
- No music unless approved.
- Effects: soft whooshes on entrances, a tick when a number appears, a pin sound on maps, quiet interface sounds, a little ambience on footage scenes. Placement and levels follow `documentation/audio-mixing-standard.md`.
- Loudness target for discussion: about -14 LUFS integrated, true peak at or below -1 dBTP.

## Subtitles

Burned-in subtitles in the same two fonts, inside the safe area, two lines at most, one clause per caption. Telugu captions break only at word boundaries.

## Hardware limits (a small laptop)

1920x1080 at 30 fps, H.264, CPU encoding, one render worker and low-memory mode, the installed Chrome via `HYPERFRAMES_BROWSER_PATH`. Avoid stacking many full-resolution video layers or heavy blur.
