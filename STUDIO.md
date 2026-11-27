# STUDIO.md: permanent production rules

These rules apply to every video made with this studio. If a request conflicts with a rule, Claude says so and asks before proceeding. `MASTER_PROMPT.md` explains how each stage is carried out; this file is the short list of things that never change.

## 1. Permission first
- Ask before: installing software, downloading browsers, footage, images, maps, fonts or models, using paid services, using cloud or paid text-to-speech, using AI image or video generation, deleting or overwriting existing files, rendering a complete video, and publishing or uploading anything.
- Say exactly what will happen, why, what it costs or sends, and where files will go. Then wait for a clear yes.
- A yes covers that one action. It does not carry over to later tasks.
- Never ask for passwords, tokens or cookies in chat. Keep API keys in an ignored `.env` file.
- Never publish a video, push to a public site or upload anything without explicit approval.

## 2. One project per video
- Every video lives in its own folder, created from `templates/project-template/`.
- Source material, voice recordings, graphics and exports from different videos are never mixed.
- Telugu and English versions of the same documentary may share a parent folder, but each keeps its own script, voice track, captions, language-specific graphics and exports.
- The public repository holds the reusable studio only. Private video projects live outside it.
- Original uploads are never modified. Claude works on copies.

## 3. Format defaults
- 1920x1080, 30 frames per second, H.264 MP4, stereo audio.
- 16:9 is the default. 9:16 (1080x1920) is available for vertical versions.
- 4K only after a short benchmark shows the computer can handle it.

## 4. Typography
- English: Inter. Telugu: Noto Sans Telugu. Both are bundled as local files with their licence text.
- Telugu text is animated as whole words or whole lines, never by splitting individual characters.
- Telugu rendering (vowel signs, conjuncts, punctuation, mixed Telugu and English) is verified in real output frames before a video is approved.
- Use one or two font families and two or three weights.

## 5. Visuals
- Real footage and properly licensed images come first. The user's own material comes before stock.
- Every visual must say something the narration refers to. No stock footage as filler.
- Never invent facts, quotes, dates, statistics, sources or licences. Mark anything unverified.
- AI-generated imagery is off by default, is never a substitute for authentic evidence, and needs permission first.
- Learn broad techniques from reference videos. Never copy another creator's footage, graphics, scripts, music or branding.

## 6. Audio
- No background music by default. Narration plus subtle sound effects only.
- The voice is always the dominant sound and is never edited, re-timed or rewritten without approval.
- Sound effects sit roughly 12 to 18 dB under the nearby voice peaks (functional effects about 12 dB, decorative about 18 dB), adjusted after listening. They duck under speech, use natural fades, and never hide a spoken word.
- Effects are placed from narration timing and visual events, not from arbitrary timestamps. The cue sheet records each effect.
- Final loudness is checked (default target -14 LUFS integrated, true peak at or below -1 dBTP).

## 7. Rendering on small computers
- Render on the CPU with one worker and low-memory mode unless the audit shows more is safe.
- Reuse the installed Chrome through `HYPERFRAMES_BROWSER_PATH`. Never download another browser.
- GPU encoding is used only after a smoke test passes. If the test fails, use CPU encoding.
- Run `scripts/system-audit/audit.ps1` before the first install or render.

## 8. Records
- Keep assets, scripts, subtitles, credits and exports organised inside the project.
- Every external asset has a row in the asset register: source URL, creator, licence, commercial-use permission, attribution, download date and local path.
- Every factual claim has a row in the claim ledger with evidence and confidence.
- Credits and attribution text are written down before delivery.

## 9. Honest reporting
- Say plainly what was only analysed (frames, measurements, waveforms) and what was actually watched or listened to.
- Never claim a render, download or export succeeded until the file exists and has been checked.
- If listening or playback review has not happened, say that review is still pending.
- If a step cannot be completed, state the exact blocker and keep the work done so far.
