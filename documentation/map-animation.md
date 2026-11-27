# Map animation

> **Status: guidance only.** No map generator script exists in this studio yet. This page describes how to plan and build a map animation by hand or with Claude. Nothing here is automated.

A map is only worth animating when the narration is about a place, a route, a spread or a comparison between places. A good map explains something that words cannot do quickly. Avoid maps as decoration.

## 1. Plan before building
Write down:
- **What the viewer should learn** in one sentence.
- **The narration lines** the map accompanies, with start and end times.
- **The places** to show and the exact spelling of each label.
- **The sequence**: where the camera starts, what appears first, where it moves, how it ends.
- **The source** of every border, point and number.

## 2. Data sources
- Use public-domain or properly licensed data. Natural Earth (public domain) is a good base for countries, coasts and populated places. Government open-data sets are allowed only when their licence permits your use; check the original publisher's terms.
- Record the dataset, version, licence and download date in the asset register.
- Do not trace maps from copyrighted publications. Do not copy another creator's map graphics.
- Ask before downloading any map data.

## 3. Accuracy and sensitivity
- Check every label against a reliable source. Use the same spelling throughout and say which transliteration you use.
- Country and region borders can be disputed. Decide how to show them, mention the choice in the notes, and keep it consistent. When a border is contested, consider a neutral note rather than silently picking one version.
- Mark estimates, approximate positions and illustrative routes as such on screen.
- Show units, dates and scale for any data on the map.

## 4. Projection and framing
- Choose a projection that suits the area. A web-style projection stretches areas near the poles; an equal-area or regional projection often tells a more honest story for comparisons.
- Keep the north direction consistent unless you say otherwise.
- Leave safe margins and room for the headline and the source line.

## 5. Camera and motion
- Use one continuous camera move per map scene: a slow push toward the area of interest, or a pull back for context. Avoid repeated zooms.
- Reveal in the order of the narration. Start the motion slightly before the word that introduces it.
- Ease in and out (smooth ease-outs of about 0.5 to 0.8 s). Animations must be deterministic and seekable so renders are repeatable.
- Draw routes along their path with a stroke animation; let pins drop once and settle.

## 6. Style
- Use the studio palette. One highlight colour (amber) for the thing being discussed, a secondary colour for context, muted greys for everything else.
- Label only what the narration mentions. Keep labels at least 28 px.
- Pins: small, consistent, with a subtle shadow. Routes: single weight line with a clear arrowhead or moving dot for direction.
- Telugu labels follow the typography rules: whole labels animated as units, no character-level animation.

## 7. Sound
A single soft pin or tick sound can mark a pin landing. Add it to the cue sheet as an event of type `map-pin`; the cue builder places it relative to the voice. See `scripts/README.md`.

## 8. Credit and accessibility
- Put a small source line on screen or in the credits: dataset name, publisher, licence.
- Do not rely on colour alone to tell categories apart; add labels or shapes.
- Make sure the narration still makes sense if the viewer does not look at the map.

## 9. Checklist
- [ ] Learning goal written down
- [ ] Data sources approved, licensed and recorded
- [ ] Labels checked and spelled consistently
- [ ] Disputed borders handled and noted
- [ ] Projection chosen
- [ ] One camera move planned
- [ ] Source credit written
- [ ] Rendered frames inspected
