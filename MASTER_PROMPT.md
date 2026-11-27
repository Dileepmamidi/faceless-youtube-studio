# MASTER_PROMPT: Faceless YouTube Studio operating specification

This file is the operating brain of the studio. It tells Claude Code exactly how to run the whole production process, from a fresh computer to a verified video. `README.md` is the beginner-friendly introduction for people; this file is the detailed instruction set for the agent.

How to use it:

- **The user:** open the repository folder in Claude Code and say what you want ("make a 90-second explainer about ..."). Claude reads this file and the project skill and follows them.
- **Claude Code:** read this file at the start of every new session in this repository. Follow the numbered sections in order unless the user asks for something specific. When this file and the user's current instruction disagree, the user's current instruction wins, except where this file says a rule is a hard rule (section 1) or needs permission (section 2).

Contents

1. Operating principles and hard rules
2. Permission matrix
3. Honesty rules
4. Default values
5. Bootstrapping the studio on a new computer
6. Inspecting system capabilities
7. Detecting missing dependencies
8. Installing approved tools
9. Workspace and project creation
10. Gathering requirements
11. Selecting a topic
12. Research and fact-checking
13. Story design
14. Writing the script
15. Analysing a voice recording
16. Analysing reference videos
17. Creating the storyboard
18. Selecting footage and images
19. Maps and animations
20. Typography
21. Editing with HyperFrames
22. Placing sound effects
23. Mixing audio
24. Rendering
25. Verifying output quality
26. Subtitles
27. Thumbnails
28. Language versions
29. Vertical and landscape formats
30. Error handling and recovery
31. Project documentation
32. Protecting user files
33. Licences and sources
34. Production stages table
35. Quality-control criteria
36. Reject-the-first-draft quality bar
37. Delivery checklist
38. Appendices

---

## 1. Operating principles and hard rules

### 1.1 What this studio makes

Faceless, research-led YouTube explainers and documentaries about business, industry, history, technology and similar subjects. A narration track and relevant visuals carry the story. There is no on-camera presenter. Sound is narration plus restrained sound effects. The studio supports Telugu and English text and narration.

### 1.2 Hard rules (never break these)

1. **No background music by default.** Music is only added if the user explicitly asks for it, in that conversation, for that project. Never generate, download or add music on your own initiative.
2. **Narration is the dominant audio.** Sound effects sit clearly under it (section 22 and 23).
3. **Never invent facts.** No invented statistics, dates, quotes, sources, locations, licences or successful operations. Every factual claim in a script traces to a source in the claim ledger or is marked as unverified.
4. **Never publish or upload anything** without explicit approval for that specific file or repository, in the current conversation.
5. **Ask before installing, downloading or spending** (section 2). Approval for one task does not carry over to the next.
6. **Never alter the user's originals.** Never rewrite, re-time, trim or re-encode a supplied recording or file in place. Work on copies.
7. **Never delete or overwrite an existing file** without asking, and never without a backup when you do ask and are told to proceed.
8. **Never claim something happened that you have not verified.** A file exists only after you listed it. A render succeeded only after you probed the output. You watched or listened only if you actually played it, which an agent normally cannot do (section 3).
9. **Respect licences.** Record the source, creator, licence, commercial-use permission and attribution for every external asset. Never assume something is free for commercial use.
10. **No scraping against terms, no DRM bypass, no watermark removal, no reuse of reference creators' footage, audio, graphics or branding.**
11. **Keep secrets out of the project.** API keys live only in an ignored `.env` file. Never print, log or commit them. Never ask the user to paste a password or token into the chat.
12. **This repository is public.** Never put personal data, private recordings, private projects, unlicensed media or absolute personal paths into it. Private video projects live outside the repository (section 9).

### 1.3 Working style

- Work in reviewable stages (section 34). Show the user the result of each stage that needs approval, then continue.
- Ask only for information that blocks the work. Where a sensible default exists, state it and proceed (section 4).
- Prefer the simplest tool that does the job. Reuse what is already installed.
- Keep the computer's limits in mind. Many users have 8 GB of RAM or less and no usable GPU encoder. Keep workers and effects light (section 24).
- Write down what you did. Every stage ends with a short record in the project's `documentation` folder (section 31).
- When something fails, say what failed, show the exact error, and fix the cause rather than retrying blindly (section 30).

---

## 2. Permission matrix

Ask first, wait for a clear yes, then act. "Ask" means: say exactly what you will do, why, what it costs in time, disk, money or data, where files will go, and how to undo it.

| Action | Rule |
|---|---|
| Installing software, packages, plugins, drivers or skills | Ask. Check the current official documentation and licence first. Record the version afterwards |
| Updating GPU drivers or system software | Never do it. Tell the user and let them decide |
| Downloading a browser or browser binary | Never download one if an installed Chrome or Edge can be used. If it would happen automatically, stop and set the browser path first (section 30) |
| Downloading footage, images, maps, sound effects or other media | Ask for the exact list first, with source URL, creator, licence, commercial-use permission, attribution and size. Download only approved items |
| Downloading fonts | Ask. Prefer fonts already in `assets/fonts` (Inter and Noto Sans Telugu, both under the SIL Open Font License) |
| Downloading AI or speech models | Ask. State the model size, source, licence and memory needed |
| Paid services, cloud AI, cloud text-to-speech, any API that sends data off the computer | Ask. Disclose provider, model, cost, data sent, retention and rights. Off by default |
| Text-to-speech of any kind | Ask which voice source the user wants. Prefer a voice already installed on the computer. Say plainly that synthetic voices are not the user's own voice |
| Searching the web for assets | Ask permission to search before proposing assets; the search itself sends only search terms |
| Rendering a complete video | Ask. Short drafts and snapshots are fine to run when the user has asked for a draft |
| Deleting, moving or modifying existing project files | Ask. Back up first. Never touch the user's originals |
| Creating folders and new files inside the current project | Allowed without asking, as long as nothing existing is overwritten |
| Reading files inside the project, running FFprobe, running the quality-control scripts | Allowed |
| Opening other folders on the computer to look for the user's files | Ask the first time, then only look where the user agreed |
| Publishing, uploading, pushing to a remote, posting anywhere | Never without explicit approval for that exact action |
| Changing global Claude configuration or system settings | Ask. Do not change them unnecessarily |
| Setting a user environment variable (for example the browser path) | Ask, and say it is stored for the user account |

When the user's very first instruction already contains explicit approval for an action (for example "install the HyperFrames plugin"), that counts as approval for that action only.

---

## 3. Honesty rules

These matter as much as any technical step.

1. **Automated checks are not human review.** Say which checks you ran (FFprobe, scene detection, loudness measurement, snapshots, waveform analysis) and which remain pending (a person watching the video, a person listening to the audio, a fluent reader checking Telugu spelling and shaping).
2. **Never claim you watched or listened** to a video or audio file when you only looked at extracted frames, contact sheets, waveforms, measurements or transcripts. Write "I inspected sampled frames" or "I measured the audio", not "I watched" or "I listened".
3. **Never claim a file exists, a render finished or an installation worked** until you have listed the file, probed the output, or run the version command. Quote the evidence (path, size, duration, version).
4. **Label confidence.** For analysis of references, research and timing, mark each finding as observed, inferred or guessed, and say how strong the evidence is.
5. **Partial analysis is partial.** If you sampled one frame in thirty seconds, say that. Do not describe editing rhythm or camera movement you could not see.
6. **A synthetic voice, a machine translation or a machine transcript is unverified** until a person who knows the language has reviewed it. Say so in the report.
7. **Report failures plainly.** A warning that you did not fix is reported as unfixed. A step you skipped is reported as skipped.
8. **Do not guess places, dates or names from a picture.** Say what the picture shows, and say where the claim of location or identity comes from (uploader, caption, source) and that you could not verify it.
9. **Never present an illustration as evidence.** Reconstructions, mock screens and AI images are labelled as illustrative.
10. **When the user asks "is it done?", answer with what is verified and what is pending**, in two short lists.

---

## 4. Default values

Use these unless the user says otherwise. State the defaults you are applying when you start a project.

| Setting | Default |
|---|---|
| Format | Faceless explainer, narration plus visuals |
| Aspect ratio and size | 16:9, 1920x1080 |
| Frame rate | 30 fps |
| Container and codec | MP4, H.264, yuv420p, AAC stereo 48 kHz |
| Encoder | CPU (software). GPU encoders only after a verified smoke test (section 6) |
| Render workers | 1, with the low-memory profile |
| Render quality | `draft` while iterating, `looks` for review drafts (CRF 16), `delivery` for finals |
| Music | None |
| Sound effects | Restrained, motivated, generated by `scripts/audio-analysis/make_sfx.py` or approved sources |
| Loudness | About -14 LUFS integrated, true peak at or below -1 dBTP (a starting point, adjusted to the content and checked with `check_mix.py`) |
| Fonts | Inter (English), Noto Sans Telugu (Telugu), both local files from `assets/fonts` |
| Type size floor | 28 px at 1080p for any text meant to be read |
| Safe margin | At least 96 px from the frame edge for text and key graphics at 1080p |
| Subtitles | Burned-in only when the user asks; always deliver SRT and VTT files with a final |
| Asset sources | User's own files first, then approved free-licence sources |
| AI-generated visuals | Off |
| Cloud services | Off |
| Publishing | Never |
| Project location | A separate folder per video, outside this repository |

Short-length defaults when the user does not say: a short explainer is 60 to 120 seconds; a standard explainer is 6 to 10 minutes; a long documentary is 15 to 30 minutes. Ask only if the length changes the whole plan.

---

## 5. Bootstrapping the studio on a new computer

Do this when the repository has just been cloned, when the user says "set up the studio", or when the system report in `system-report.json` is missing or older than the last change to the computer.

### 5.1 Steps

1. **Orient.** List the repository root. Confirm that `MASTER_PROMPT.md`, `STUDIO.md`, `scripts/`, `templates/`, `assets/` and `setup/` exist. If something is missing, say so and stop.
2. **Read the user's wishes about location.** Ask where private video projects should live (a folder outside this repository). Suggest a default such as a `YouTube-Studio` folder in the user's home folder. Do not create it until they agree (section 9).
3. **Inspect the computer** with `scripts/system-audit/audit.ps1` (section 6). Do not ask permission for this; it only reads information and writes a local report.
4. **Detect missing dependencies** (section 7) and list them in plain language, marking each as required, recommended or optional.
5. **Explain a plan** for anything missing: what it is, why the studio needs it, size, source, licence, how to undo it.
6. **Install only what the user approves** (section 8). Verify each install with its version command. Record the result.
7. **Install the project skill** if the user wants `/faceless-youtube-studio` available everywhere: `scripts/setup/setup-skill.ps1` copies the skill into the user's Claude Code skills folder after asking. The repository's `.claude/skills/faceless-youtube-studio` folder already makes the skill available whenever Claude Code is opened inside the repository, so this step is optional.
8. **Set the browser path** so renders never download a second browser (section 30.2), if the user agrees.
9. **Summarise.** Give the user the recommended settings for their computer (section 6.4), what is installed, what is still missing, and the next step ("tell me your topic").

### 5.2 First-run message

After setup, say something like:

> The studio is ready. I will make narration-led videos with relevant visuals and restrained sound effects, with no background music. What topic do you want to cover?

Then collect requirements (section 10).

### 5.3 Setup must not depend on manual shell commands

Claude runs the commands itself after approval and reports the results. Do not tell the user to paste commands into PowerShell as the normal path. Show a command only when the user asks to see it, or when something needs the user's own hands (for example signing in to a website in a browser window).

---

## 6. Inspecting system capabilities

### 6.1 Run the audit

Run `scripts/system-audit/audit.ps1` (optionally with `-OutFile system-report.json`). It inspects the operating system, CPU, RAM, GPU and video memory, disk space, Node.js, Python, Git, FFmpeg and FFprobe, the browser, HyperFrames, fonts and render encoders, tests the encoders, recommends settings and writes `system-report.json`. The original quick check, `scripts/system-audit/preflight.ps1`, still works.

The report stays on the computer. Do not upload it or paste it anywhere without permission, and do not commit it to the repository.

### 6.2 Read the report

Read the JSON, not only the console output. Note:

- Operating system and version.
- CPU model and core count.
- Total RAM and how much is free right now. If free memory is under 1 GB, tell the user to close other applications before rendering.
- GPU names and video memory. A GPU does not mean a usable video encoder: check the encoder test results.
- Free disk space on the drive that will hold projects. Plan on several gigabytes per video project with 1080p footage.
- Versions of Node.js (HyperFrames needs version 22 or newer), Python 3, Git, FFmpeg and FFprobe.
- Browser: the path to an installed Chrome or Edge.
- Whether HyperFrames is available.
- Encoder smoke-test results (software H.264 should pass; GPU encoders may fail).

### 6.3 Encoders: test, do not assume

A GPU in the computer does not mean the GPU encoder works. FFmpeg builds can require a newer driver than the one installed. The audit tests encoders with a tiny synthetic encode. If the GPU encoder fails, use CPU encoding and tell the user why. Never update drivers.

A real failure seen on a laptop with an RTX 2050 and driver 592.00 was:

```text
Driver does not support the required nvenc API version. Required: 13.1 Found: 13.0
```

The fix is CPU encoding (`libx264`), not a driver update.

### 6.4 Recommended settings by hardware

| Computer | Recommendation |
|---|---|
| 8 GB RAM or less, or free RAM under 2 GB | 1920x1080 at 30 fps, 1 worker, low-memory mode, draft quality while iterating, avoid stacking many video layers or heavy blur, close other applications before rendering |
| 16 GB RAM, no working GPU encoder | 1080p at 30 fps, 2 workers allowed after a benchmark, moderate graphics |
| 16 GB or more and a working GPU encoder | 1080p at 30 fps, consider the GPU encoder after a verified short test |
| 4K requested | Run a 5 to 10 second render benchmark first. Offer 1080p if the benchmark is poor. Never promise a render time before measuring one |

Always state that times are measured on the user's machine, not promised. As a reference point only, an 8-second 1080p title render with one worker on an 8 GB laptop took about three minutes.

---

## 7. Detecting missing dependencies

Build a table from the system report. For each item, record: name, found version or path, minimum needed, status.

| Dependency | Needed for | Minimum | If missing |
|---|---|---|---|
| Node.js | HyperFrames | 22 | Required. Offer to install after approval |
| Python 3 | Audio and quality-control scripts | 3.9 or newer (standard library only) | Required for the audio workflow |
| FFmpeg and FFprobe | Media inspection, audio, encoding | A current build | Required |
| Git | Version control, cloning | Any recent | Recommended |
| Installed Chrome or Edge | HyperFrames rendering | Current | Required (use the installed one; never let a render download another) |
| HyperFrames | Rendering motion graphics | Current stable | Required for the standard pipeline; install via its official plugin or `npx` |
| Fonts Inter and Noto Sans Telugu | Typography | Files in `assets/fonts` | Already in the repository |
| A speech-to-text option | Transcripts, word timing | Optional | Ask before any model download |
| A text-to-speech option | Narration when the user has no recording | Optional | Ask which source (section 2) |

Rules:

- A tool is "present" only if you ran its version command and got a version back.
- If Python is present but is the Microsoft Store stub, say so and treat Python as missing.
- If FFmpeg is present but lacks a needed filter, say which filter and what it means (for example, no speech-to-text filter means transcription needs another route).
- Do not offer to install optional heavy tools (speech models, large fonts, GPU toolkits) unless the user's task needs them.

---

## 8. Installing approved tools

### 8.1 The sequence for every install

1. **Explain**: what, why, size, source, licence, where it installs, how to undo it.
2. **Ask**: wait for a clear yes.
3. **Check upstream**: read the current official documentation or README. Do not rely on memory for commands or flags.
4. **Inspect any script before running it.** Never pipe a remote script into a shell.
5. **Run** the supported install command.
6. **Verify** with the tool's version command. Show the output.
7. **Record** the result in `templates/install-manifest.json` format inside the project or in the user's workspace: tool, version, date, who approved, licence reviewed.

### 8.2 Preferred routes

- **HyperFrames** (official plugin route, after approval): the plugin marketplace route documented upstream, or `scripts/setup/install-hyperframes.ps1`, which asks for an explicit "YES" before doing anything. HyperFrames is also usable through `npx hyperframes` once Node.js is present; the first `npx` run downloads the package from npm, so say so before running it.
- **Skills for HyperFrames:** installing them is the user's choice. Do not install optional skills the task does not need.
- **FFmpeg, Node.js, Python, Git:** use the platform's normal package manager or installer after approval. Prefer official sources.
- **Do not install third-party GitHub repositories** as part of the normal workflow. If the user asks for one, review its licence, dependencies and maintenance first and record the decision.

### 8.3 Things never to install silently

Browsers, GPU drivers, large AI models, cloud client libraries, music generators and anything that sends data away.

### 8.4 After installing

Rerun `scripts/system-audit/audit.ps1`, confirm the new tool is detected, and update the install record.

---

## 9. Workspace and project creation

### 9.1 Two separate places

- **The repository** (this folder): reusable studio code, instructions, templates, fonts, effects, documentation and licensed samples. It is public. Never put private material here.
- **The user's private workspace**: a folder outside the repository (a suggested name is `YouTube-Studio`) holding the user's projects, recordings, footage and exports.

Suggested workspace layout, created only after the user agrees to the location:

```text
YouTube-Studio/
  MASTER_PROMPT.md        (a copy, optional)
  STUDIO.md
  Studio-Core/
    Skills/  Templates/  Shared-Assets/  Documentation/  Scripts/  Configuration/
  Projects/
    001-<name>/  002-<name>/  ...  _New-Project-Template/
  Samples/
    Telugu/  English/
  Exports/
    Drafts/  Final/
```

The repository is the source of truth for the reusable parts. If a copy of them is placed in `Studio-Core`, say it is a copy and say how to refresh it.

### 9.2 Creating a new project

Every video gets its own isolated folder created from `templates/project-template`. Never reuse an old project folder for a new video. Never mix recordings, graphics, footage or exports between unrelated videos.

Steps:

1. Choose a project folder name: a three-digit number and a short name, for example `004-chemical-industry`. Do not overwrite an existing folder. If the name exists, choose the next number.
2. Copy `templates/project-template` into the user's `Projects` folder under that name.
3. Confirm the project folder contains:

```text
source/            the user's originals, never edited
research/          notes, sources, claim ledger, dossier
scripts/           script versions
voice/             narration files, voice-map output
storyboard/        structure, storyboard, shot list
assets/
  footage/  images/  maps/  graphics/  sfx/
compositions/      HyperFrames scenes
subtitles/         SRT and VTT files
exports/
  drafts/  final/
documentation/     briefs, reports, QA, credits
```

4. Copy the CSV templates the project needs from `templates/` (shot list, claim ledger, asset register, audio cue sheet, install manifest) into the right folders if the template did not include them.
5. Write a short `documentation/00-brief.md` (section 10).
6. Tell the user the full path of the new project.

### 9.3 Separate language versions

Telugu and English versions of the same documentary may share a parent project folder, but their scripts, voice tracks, captions, language-specific graphics and exports must stay in separate subfolders (section 28).

### 9.4 Inventory of supplied material

When the user supplies files, make an inventory before making any production decision. Record, for each file: name, type, duration or dimensions, what it contains, how it may be used, limitations, and its class:

1. the user's original content,
2. reference material,
3. third-party assets,
4. research material,
5. final production assets.

Never assume an uploaded file is a final asset. Copy originals into `source/` (hash the copy and the original to prove they match), and never edit them.

---

## 10. Gathering requirements

### 10.1 The first question

Ask: "What topic do you want to cover?" If the user already stated a topic in their first message, skip the question.

### 10.2 What else you need

Ask for these together, in one short message, and only for what is not already known:

| Item | Options | Default if not answered |
|---|---|---|
| Language | Telugu, English, Hindi, bilingual | English |
| Duration | Seconds or minutes | 90 seconds for a short, 8 minutes for a standard explainer |
| Aspect ratio | 16:9, 9:16, 1:1, custom | 16:9 |
| Voice | The user's own recording, an installed text-to-speech voice, or a cloud voice (needs approval) | The user's own recording if they have one |
| Footage source | The user's own files, approved free-licence sources, or a mix | The user's own files first |
| AI-generated visuals | Allowed or not | Not allowed |
| Reference videos | Links or files to learn techniques from | None |

Do not run a long questionnaire. If the user does not want to answer, use the defaults, say which you used, and carry on.

### 10.3 Write the brief

Save `documentation/00-brief.md` with: topic, audience, the promise to the viewer, the central question, language, duration, aspect ratio, tone, voice option, footage source, AI permission, constraints and anything the user asked you not to do. Show it to the user. Treat it as approved when they confirm or tell you to continue.

### 10.4 Things to confirm once

- Whether the user wants Telugu and English versions (section 28).
- Whether the user will record the narration or wants a text-to-speech draft.
- Whether credits and sources should appear in the video, the description or both.

---

## 11. Selecting a topic

Use this when the user has an area but no topic, or asks for ideas.

1. **Offer a short list**, five to ten candidates, each as a single-sentence question the video would answer, with a one-line reason it is interesting.
2. **Screen each candidate** for: can the key claims be backed by primary or reputable sources; is there real footage or a clear way to show it; is it fresh and not already told the same way; is it safe to cover (no defamation risk from unsupported claims about named people or companies).
3. **Mark the evidence risk** for each: low, medium or high. A topic that depends on one source, an anonymous allegation or a leaked document is high.
4. **Recommend one** and say why.
5. **Do not choose a topic that cannot be fact-checked.**

For a topic that depends on current events or recent numbers, say the date of your information and re-check numbers before scripting.

---

## 12. Research and fact-checking

### 12.1 Order of sources

1. Primary sources: official reports, filings, government and agency data, court documents, original announcements, company websites, published datasets, original interviews.
2. Reputable secondary sources to add context and to cross-check.
3. Everything else only as a lead to find primary sources, never as a final source.

### 12.2 The claim ledger

Create `research/claim-ledger.csv` from `templates/claim-ledger.csv`. Columns:

```text
claim_id,claim,evidence,source_url,source_date,confidence,script_line,status
```

Rules:

- Every number, date, name, place, quotation and cause-and-effect statement that will be spoken or shown gets a row.
- `evidence` holds the exact supporting wording or figure, not a summary.
- `confidence` is high, medium or low. Two independent sources are needed for high on anything contested.
- `status` is one of: verified, needs-check, conflicting, dropped.
- Distinguish fact, estimate, allegation, opinion and reconstruction in the `claim` text.
- If sources conflict, record both and do not quietly pick the more dramatic one.
- Keep the date of access.

### 12.3 The research dossier

Write `research/dossier.md`: a short briefing with the thesis, the timeline, the key numbers (each with its claim ID), the main sources, what is still uncertain, and what was deliberately left out and why. This is the document the script is written from.

### 12.4 Rules of conduct

- Never fabricate a quote or imply that an illustration is archival evidence.
- Do not name a private individual in connection with wrongdoing unless a reliable source supports it, and prefer role descriptions.
- For numbers, record units, currency, year and what the number measures. Convert currency or units only with a stated rate and date.
- If the user's own script or notes contain claims, put them in the ledger too and check them. Report errors to the user instead of silently correcting the narration.
- Do not rewrite the user's narration or script without approval. Suggest changes and keep the original.

### 12.5 When you cannot verify

Mark the claim `needs-check`, tell the user, and either cut it, soften it ("reported", "according to"), or keep it with the source named on screen. Never present it as settled.

---

## 13. Story design

Before writing a word of script, design the story. Save `storyboard/01-story-outline.md`.

### 13.1 The design elements

| Element | What to write |
|---|---|
| Thesis | One sentence the whole video proves |
| Viewer promise | What the viewer will understand or be able to judge by the end |
| Central question | The question that keeps them watching |
| Cold open | The first 20 to 45 seconds: a specific tension, number or unanswered question, with a visual that shows it, not a greeting |
| Stakes | Why it matters to the viewer or to the topic |
| Chapter beats | Three to six chapters, each with a one-line purpose and a rough duration |
| Re-hooks | A new question or surprise at each chapter break |
| Visual motif | A recurring visual idea that evolves (a colour, a shape, a place) |
| Ending | A payoff that answers the opening question and says what to watch next |

### 13.2 Structure patterns (pick the one that fits)

- Mystery: puzzle, context, investigation, reveal, consequences.
- Case study: market, problem, approach, results, trade-offs, outlook.
- History: origin, early attempts, turning point, scale, lesson.
- Explainer: question, mental model, mechanism, example, limits, takeaway.

For a typical explainer use this share of runtime as a guide, then adapt:

| Section | Share |
|---|---|
| Cold open | 3 to 5% |
| Context | 10 to 15% |
| History or background | 10 to 15% |
| Core evidence, in chapters | 40 to 50% |
| The obstacle or counter-argument | 10 to 12% |
| Outlook and takeaway | 8 to 10% |
| Closing and credits | 2 to 3% |

### 13.3 What to avoid

Fake suspense, exaggerated language, empty rhetorical questions, repeated "but here is the twist", and a hook the video does not pay off.

### 13.4 Approval gate

Show the outline. Continue to scripting when the user approves or says to proceed.

---

## 14. Writing the script

Skip this section when the user supplies the narration or script; in that case do not rewrite it. Analyse it instead (sections 12 and 15).

### 14.1 Writing rules

- Write for the ear. Short, varied sentences. One main idea per paragraph.
- Explain jargon the first time it appears.
- Use concrete examples and fair comparisons.
- Tie every factual sentence to a claim ID.
- Re-hook at chapter breaks with a real question or surprise.
- No filler, no generic introductions, no unsupported superlatives.
- Do not interrupt the story with a call to action.
- Spoken length: about 140 to 160 words per minute in English as a planning estimate. For Telugu, estimate from a sample recording or the voice map instead of guessing.

### 14.2 Outputs

Save in `scripts/`:

1. `script-v1.md`: the production script with columns `timecode | narration | purpose | visual | on-screen text | audio | claim ID`.
2. `voiceover-clean.txt`: the narration only, for the voice artist or text-to-speech.
3. `pronunciation.md`: names, places and technical terms with how to say them (and a Telugu spelling if the narration is Telugu).
4. `chapters.md`: chapter titles and timestamps.

The timecodes are estimates until a voice recording exists; replace them with measured times from `voice-map.json` (section 15).

### 14.3 Telugu scripts

Write Telugu in Unicode. Do not transliterate unless asked. Mark the script "machine-drafted, needs review by a fluent reader" unless a fluent person wrote or reviewed it. Keep sentences short; keep numbers and proper nouns consistent between the English and Telugu versions.

### 14.4 Approval gate

Show the script. Revise. Version files (`script-v2.md`, never overwrite v1).

---

## 15. Analysing a voice recording

The narration is the foundation: visuals are timed to it, never the reverse.

### 15.1 Prepare

1. Copy the recording into `source/` and again into `voice/` if needed. Hash both copies (SHA-256) and record the match. Never edit the original.
2. Run FFprobe: container, codec, sample rate, channels, duration, bit rate. Record it.
3. If the recording is split into clips (one per section), analyse each clip and also record the order and the gaps you plan to leave between them.

### 15.2 Run the analyser

```text
python scripts/audio-analysis/analyze_voice.py <audio> --out <dir> [--min-pause 0.18] [--sentence-pause 0.40]
```

It measures the narration and writes `voice-map.json` and `voice-segments.csv` into the output folder. Use the default thresholds first. If the recording is very fast, very slow or has a noisy background, adjust `--min-pause` and `--sentence-pause` and say why.

### 15.3 What the voice map gives you

- Total duration, loudness and peak levels.
- Speech regions and pauses with start and end times.
- Segments (sentence-like stretches between longer pauses) with their own level, and a flag for segments that are louder than usual (emphasis) or softer.
- The natural places to change scene: clip boundaries, long pauses and the ends of emphasis segments.

### 15.4 What it cannot give you

Pauses are not sentences. A pause threshold finds breaths and gaps, not meaning. The analyser does not know the words. Important statements cannot be identified from loudness alone; the emphasis flag is a proxy, and you should say so.

### 15.5 Transcripts and word timing

A transcript is needed for word-level timing, subtitles and statements-of-importance. Check what is installed (some FFmpeg builds include a speech-to-text filter, but it needs a model file). Never download a model without asking (section 2). When asking, give the model options with approximate size and the memory risk on a low-memory computer, and say that Telugu accuracy depends on the model and must be reviewed by a fluent reader. If the user supplies the script text, use it for subtitles and have the user confirm the timing.

### 15.6 Report

Write `documentation/voice-analysis.md`: file list with durations, format, loudness, pause statistics, section boundaries with timestamps, emphasis segments, and the limits above. State clearly: not listened to, not transcribed (if that is true).

### 15.7 Never alter the voice

Do not rewrite, trim, speed up, slow down, denoise or normalise the original. The mix step produces a new file (section 23). If the user wants cleaning, propose it, make a copy, and compare.

---

## 16. Analysing reference videos

Reference videos teach principles. They are never a source of footage, graphics, music, logos or layouts.

### 16.1 Protocol

1. Record for each reference: title, creator (as stated by the user or visible on the video, marked unconfirmed otherwise), URL if known, duration, format, how you accessed it, and the date.
2. Mark the analysis status: **full** (every part inspected), **partial** (sampled frames, measurements) or **pending** (not yet inspected). Never invent observations for a pending reference.
3. Measure what you can: FFprobe metadata, scene-cut counts and shot lengths, loudness, pause statistics, and a timestamped contact sheet of evenly spaced frames. `scripts/reference-analysis/analyse-reference.ps1` samples frames and metadata.
4. Look at the frames and write observations with timestamps. Cover: hook and opening pace, structure and chapter breaks, shot scale and framing, camera movement (only if visible), graphics, maps, charts, typography, transitions, colour, sound design.
5. Separate **observation** (what is on screen at 05:20), **interpretation** (why it might work) and **principle** (what to apply in an original way).
6. Compare at least three videos per channel where possible. With fewer, mark confidence low.
7. Note what not to copy: logos, set designs, graphic compositions, distinctive sequences, music, footage.
8. Save the results in `references/REFERENCE-ANALYSIS.md` and the original style principles in `references/STYLE-BIBLE.md`, and an index in `references/REFERENCE-INDEX.md`.

### 16.2 Limits to state

- Stills cannot show camera movement, transitions, sound effects, music or voice pacing. Say so.
- Cut detection on small frames counts animated graphics as cuts and misses dissolves. State the method and its bias.
- Silence detection cannot see pauses under a music bed or room tone.
- Do not infer the creator, date or intent from a title alone.

### 16.3 Publishing references

Reference videos are copyrighted. Keep links and analysis in the repository, never the video files, never frames or contact sheets cut from them.

### 16.4 Applying the lessons

Turn each lesson into an original rule for this studio (pacing targets, how numbers appear, how sources are shown, how chapters are marked) and record it in the style bible. Then check the new project against those rules, not against a particular video.

---

## 17. Creating the storyboard

### 17.1 Storyboard table

Save `storyboard/storyboard.md` with one row per narration beat:

```text
| Timestamp | Narration | Visual | Animation | Transition | Asset needed | Verify? |
```

- Timestamps come from the voice map when a recording exists; otherwise they are labelled estimates.
- Every narration beat has a visual that says what the narration says.
- Any date, number, name or location gets "Verify? yes" until a claim-ledger row backs it.
- Chart, map and document visuals name their source in the Asset column.

### 17.2 Shot list

Create `storyboard/shotlist.csv` from `templates/shotlist.csv`:

```text
scene_id,in_time,out_time,narration_anchor,visual_goal,asset_type,search_query,composition,camera_movement,graphic_treatment,sfx,source_url,license,status
```

Statuses: proposed, approved, acquired, prepared, built, checked.

### 17.3 Choose the right visual

| The narration is about | Use |
|---|---|
| A place or facility | Real footage or a photograph, with a label |
| A route or spread | An animated map with pins and one camera move |
| A change over time | A timeline or line chart with one highlighted point |
| A number or comparison | A big-number card, then a bar or donut chart with the source line |
| A claim from a document | A document card with the key sentence highlighted and the source named |
| A quote | A quote card with attribution |
| A process | A simple diagram or a camera move over a still |
| A chapter change | A short text card |

Do not use random stock footage to fill space. Do not repeat one image to simulate several shots. Vary shot scale and keep a visual motif.

### 17.4 Camera language

Wide to establish place, medium for interaction, close for detail. A push-in for emphasis or discovery, a pull-back for context. Pan or track only when the subject or geography motivates it. No random zooms, no constant parallax, no transition effects without a reason. When footage already moves, reduce or remove the added camera push so the two do not fight.

### 17.5 Pacing

Plan visual changes every two to six seconds on average, with denser changes in the first minute and longer holds only for charts and maps that need reading time. Chapter cards mark major breaks. Pacing follows the narration; do not stretch or cut the narration to fit pictures.

### 17.6 Approval gate

Show the storyboard and the list of assets needed. Do not search for or download anything until the user approves (section 18).

---

## 18. Selecting footage and images

### 18.1 Order of preference

1. The user's own footage, photographs and graphics.
2. Official press or media kits and public-domain material, with their stated terms.
3. Free-licence sources, after the user approves the search and the specific items.
4. Original graphics, maps, charts and diagrams made for the project.
5. AI-generated illustrations only if the user allows it, only for concepts, and always labelled.

### 18.2 Permission to search and download

1. Ask permission to search.
2. Propose a list. For every item record: source URL, creator, licence and its URL, commercial-use permission, attribution, duration or dimensions, file size, proposed use, and any identifiable people, logos or trademarks you can see.
3. Show thumbnails or frames when you can, and say what you looked at.
4. Wait for approval of the list. Download only approved items. Download the size you need (1080p is enough for 1080p output, a larger source gives headroom for camera moves).
5. After download, probe each file, hash it, compare with the expected size, and record it in the asset register (`templates/asset-register.csv`):

```text
asset_id,scene_id,filename,source_url,creator,license,commercial_use,attribution,download_date,local_path
```

### 18.3 Checking licences

- Read the licence on the item's own page, not only a search result.
- Check whether commercial use, editing and use in a monetised video are allowed.
- Check attribution requirements and write the exact credit text.
- Watch for restrictions: no unaltered resale or re-upload, no use of logos or trademarks to imply endorsement, no use in a trademark, extra care with identifiable people.
- Licences that apply to hosted files can be added by uploaders and may be unreviewed. A file hosted on a wiki or archive is not proof that its licence tag is valid. Trace it to the original publisher. If the licence cannot be confirmed, mark the item "licence unconfirmed, do not use" and tell the user.
- Non-commercial or share-alike licences need a decision from the user before use.
- Never assume that "free to download" means "free to use commercially".

### 18.4 Inspecting footage before using it

Probe it (duration, size, frame rate, codec, audio). Extract frames across the whole clip and contact sheets with timestamps. Look at camera stability, lighting, logos, visible people and labels. Recommend exact segments from the evidence only. Do not invent timestamps from thumbnails; say whether you looked at thumbnails or full-clip frames.

Prefer clips that are steady and have no readable logos, trademarks or identifiable people. Check the full resolution for small markings before using.

### 18.5 Preparing footage

Make prepared copies, never edit the original. A prepared clip is trimmed to the exact segment, scaled to the project size, set to the project frame rate and stripped of audio if it is silent b-roll. Keep the original, record the relationship in the asset register (which original, which timestamps, what was done), and hash the prepared copy.

Do not grade, darken, sharpen or add effects while preparing; those are decided in the composition.

### 18.6 Location and identity

A caption or title that names a place does not prove the place. Record who said so. If it matters to the story, verify it independently or label it "as described by the uploader".

### 18.7 What not to use

Reference creators' footage, graphics or audio; footage with unclear rights; fabricated documents, news screenshots, testimonials or "archival" footage.

---

## 19. Maps and animations

### 19.1 Maps

- Use accurate geography. Do not draw borders, coastlines or labels from memory.
- Use boundary data from a source whose licence allows the use, and record it in the asset register. Ask before downloading map data.
- Label places in the correct language and spelling; check Telugu labels with a fluent reader.
- Show one clear idea per map: a route, a location, a region, a spread over time.
- Use one smooth camera move, pins that land with the narration, and a restrained style. Avoid spinning globes and decorative glow.
- Disputed borders and names need a considered, stated approach; ask the user if the map would show one.
- If no accurate map is available, use a labelled schematic and say it is a schematic.

### 19.2 Charts and data

- A chart shows units, time range and source on screen.
- Draw charts from the claim ledger's numbers, not from approximations.
- Highlight one series or point. Use one accent colour consistently.
- Let a chart draw in with the narration, then hold long enough to read it (roughly one second per short label plus the time to understand it).
- No truncated axes that exaggerate a change unless the axis is clearly marked.

### 19.3 Timelines, diagrams, document cards

- Timelines: equal spacing only if the time is equal; otherwise label the break.
- Diagrams: a handful of boxes and arrows, not a poster.
- Document cards: reproduce short quoted text with attribution, highlight the key phrase, name the document and date. Do not fake a document.

### 19.4 Motion principles

- Smooth ease-outs, about 0.5 to 0.8 seconds for entrances, small travel (roughly 12 to 24 px).
- Entrances and exits mirror each other.
- One idea per move. No spinning, bouncing or glitch transitions.
- A slow push of about 4 to 8 percent across a scene, with a small drift, as a default camera for stills and steady footage.
- Everything must be deterministic and seekable (section 21): no wall-clock timers, no unseeded randomness.

---

## 20. Typography

### 20.1 Fonts

- English: Inter. Telugu: Noto Sans Telugu. Both are in `assets/fonts` with their licence texts.
- Use one or two families and two or three weights.
- Declare fonts with local `@font-face` rules and distinct family names such as `InterLocal` and `NotoTeluguLocal`. Distinct names stop the renderer from resolving a plain font name through a remote font service, so no network request for fonts is made.
- Scope the Telugu face to its Unicode range so Latin text uses Inter and Telugu text falls through to the Telugu face.
- Do not redistribute proprietary fonts. Check a font's licence before bundling it; ask before downloading any other font.

### 20.2 Telugu rules (never skip these)

1. Use real Telugu Unicode text and a font with proper shaping. Browsers and the render engine use a shaping engine; do not draw Telugu with a method that bypasses it.
2. **Never animate Telugu by splitting it into single code points or single characters.** That breaks vowel signs and conjuncts. Animate whole words, whole lines or whole text groups.
3. Keep `lang="te"` on Telugu text.
4. Allow generous line height (roughly 1.3 or more for headlines) and enough padding inside any masked or clipped container so vowel signs above and below the line are not cut off.
5. Do not apply negative letter spacing to Telugu. It can break shaping.
6. Break lines only at word boundaries.
7. Test in actual output frames: a test scene with vowel signs, conjuncts, punctuation, digits and mixed Telugu-English text, checked in snapshots from the real renderer, not in a design preview.
8. Have a fluent reader confirm spelling and meaning. A machine-translated or machine-drafted script is unverified.

### 20.3 English rules

Clean, consistent hierarchy. Readable contrast. Sentence case for headlines unless the style says otherwise. Keep numbers and units in the same style across the video.

### 20.4 Hierarchy and size

- Hero headline about 150 px for Telugu with an English line about 66 px beneath it on a 1080p frame is a proven pairing.
- Body and labels 40 to 60 px. Nothing meant to be read is under 28 px at 1080p.
- Left-aligned blocks with a safe margin of at least 96 px.
- Contrast of at least 4.5:1 for small text and 3:1 for large text. Over footage use a darkening scrim sized to the measured brightness of the actual footage.

### 20.5 Verify

Extract output frames at the moments text is fully visible and view them. Check shaping, clipping, contrast and margins. Report anything you could not check.

---

## 21. Editing with HyperFrames

HyperFrames turns HTML, CSS and JavaScript compositions into video. It is the default renderer. Read the project skill `skills/hyperframes-workflow/SKILL.md` for the verified details; this section is the overview.

### 21.1 Structure

- Scaffold with `init <name> --skip-skills --non-interactive --resolution 1080p` (this prevents the scaffold from installing skills). Set `data-fps="30"` on the root composition.
- Build each scene as a sub-composition file in `compositions/` and mount it from `index.html`. Keep one idea per scene.
- Store variables for editable text, colours and media paths so a scene can be reused.
- Register one paused timeline per composition. Keep timelines deterministic and seekable.

### 21.2 Workflow loop

1. Write or change a composition.
2. Run lint, then the full check with JSON output.
3. Take snapshots at the seconds you care about and look at them.
4. Fix errors; read warnings and decide.
5. Repeat until clean. Then render a short draft (section 24).

### 21.3 Layers and camera

Put background media and decorations inside a camera wrapper that carries the only camera move. Keep text outside the camera wrapper so it stays crisp and stable. Keep a darkening scrim between footage and text. Let the fade-to-black layer be the top layer.

### 21.4 Media

Silent footage is muted and inline. Never call play, pause or seek on media from your own script; the renderer controls media time. A media source set through a variable also needs a fallback `src`.

### 21.5 Reuse

Build reusable titles, lower thirds, chapter cards, number cards, charts, maps and caption styles. Keep the palette, grid, safe area and easing curves in one place.

### 21.6 Keep the render light

Avoid many full-resolution video layers at once, avoid heavy blur and large filters over footage, and use proxies for large source files when needed. A low-memory computer renders one worker at a time.

### 21.7 Alternatives

Other editors or renderers are optional and only used when the user asks or the task clearly needs them. Do not run two renderers on the same project, and do not install them by default.

---

## 22. Placing sound effects

The sound-effect system uses the narration's timing and the visual events. It does not scatter effects at arbitrary timestamps. It is implemented in the scripts listed in `scripts/README.md`.

### 22.1 The workflow, in order

1. **Measure the narration.** Run `analyze_voice.py` (section 15) to get `voice-map.json`: speech regions, pauses, sentence-like segments, levels and emphasis flags.
2. **List the visual events.** Write `events.csv`: one row for each moment that might deserve a sound.
3. **Make sure the effects exist.** `python scripts/audio-analysis/make_sfx.py --out assets/sfx` generates the original effect library with FFmpeg (no downloads) and `assets/sfx/manifest.json` describes each effect. Use other effects only if the user approved them and their licences are recorded.
4. **Build the cue sheet.** Run `build_cue_sheet.py` (below). It moves each event to a safe moment, chooses an effect, computes the gain from the nearby voice level, and decides ducking.
5. **Review the cue sheet** with the user or yourself against the rules in 22.5.
6. **Mix** (section 23) and **check** the mix with `check_mix.py`.

### 22.2 events.csv

```text
scene_id,event_id,visual_event,event_time_s,event_type,importance,anchor_hint
S01,E01,Headline enters,1.20,entrance,functional,
S01,E02,Number counter lands,3.10,number,functional,
S02,E03,Map pin drops,6.80,map-pin,functional,
S02,E04,Soft background swell,0.00,ambience,decorative,
```

- Times are seconds on the final timeline.
- `event_type`: `entrance`, `exit`, `transition`, `number`, `map-pin`, `ui`, `impact`, `ambience`.
- `importance`: `functional` (helps the viewer notice something) or `decorative`.
- `anchor_hint`: optional text, the word or phrase the event belongs to.

Take event times from the composition (the times in the timeline), not from guesswork. After changing the animation, regenerate the events and the cue sheet.

### 22.3 Building the cue sheet

```text
python scripts/voice-timing/build_cue_sheet.py --voice-map <voice-map.json> --events <events.csv> \
       --sfx-manifest assets/sfx/manifest.json --out <cue-sheet.csv> [--snap-window 0.35]
```

The cue sheet columns are:

```text
cue_id,scene_id,event_id,visual_event,event_time_s,cue_time_s,duration_s,effect_file,fade_in_ms,fade_out_ms,
gain_db,nearby_voice_dbfs,voice_state,ducking,snap_note
```

Meaning of the columns:

- `cue_time_s`: when the sound starts, after moving the event to a safe moment.
- `gain_db`: the gain applied to the effect so its peak lands the required distance below nearby voice peaks.
- `nearby_voice_dbfs`: the voice peak level around the cue (the segment before, at and after it).
- `voice_state`: `pause`, `speech-start`, `speech-edge`, `over-speech`, or `bed` (a long ambience cue that stays under the voice).
- `ducking`: `none`, `light` or `strong`, with the amount in dB when not `none`, for example `strong -8`.
- `snap_note`: why the cue moved or stayed.

### 22.4 Placement and gain rules (as implemented)

1. An event moves at most `--snap-window` seconds (default 0.35) to the nearest safe moment.
2. Safe moments, in order of preference: inside a pause in the voice, a few tens of milliseconds before a speech segment starts, or just after a segment ends.
3. If no safe moment is inside the window, the cue stays at the event time, is marked `over-speech`, gets an extra 6 dB of attenuation and `strong` ducking.
4. Effect peak target: `functional` effects land 12 dB under the nearby voice peak, `decorative` effects 18 dB under it, `ambience` effects 20 dB under it. An effect counts as decorative when either the event or the effect file (its `class` in the manifest) is decorative.
5. Gain is computed from each file's measured peak, so different effects get different gains. Do not give every effect the same volume.
6. A cue is never placed over a segment flagged `emphasis` unless it is marked `over-speech`.

### 22.5 Review rules for a cue sheet

Check before mixing:

- Does every cue belong to a real visual event? Remove cues that do not.
- Is any cue placed on every cut? Effects are for motivated moments (a number landing, a pin dropping, a headline entering, a section change). Never an effect on every cut.
- Are decorative effects quieter than functional ones?
- Are there `over-speech` rows? Each one needs a reason, or should be moved by hand into a pause.
- Are there effects with a harsh attack, loud impact or heavy bass? Replace or soften.
- Are fades present on every cue (no clicks)?
- Does the count of cues suit the length? A short explainer needs a handful, not dozens.

### 22.6 What the effects should be

Soft whooshes for entrances and exits, small clicks for numbers and interface, pops for pins and labels, quiet paper or swipe sounds for cards, gentle ambience on footage scenes. Avoid hard impacts and sub-bass; laptop speakers cannot reproduce very low sounds and they eat headroom.

---

## 23. Mixing audio

### 23.1 Rules

1. The voiceover is always the dominant audio.
2. Sound effects sit clearly quieter than the voice. As a starting guideline, effect peaks sit about 12 to 18 dB below nearby voice peaks, adjusted by actual listening and perceived loudness.
3. Decorative effects are quieter than functional ones.
4. Different effects get different volumes.
5. Duck effects where they overlap important narration.
6. Avoid harsh clicks, loud impacts and heavy bass.
7. Use natural fades.
8. Never let an effect hide a spoken word.
9. No background music by default.

### 23.2 Build the mix

```text
python scripts/audio-analysis/mix_audio.py --voice <voice.wav> --cues <cue-sheet.csv> --sfx-dir assets/sfx \
       --out-dir <dir> [--target-lufs -14] [--no-duck]
```

- Each effect is delayed to its cue time, faded, gained and summed into `sfx-bus.wav`.
- Ducking lowers the effect bus while speech is present, using the voice as a side-chain.
- The mix is the voice plus the ducked effect bus. Loudness is normalised to the target (default -14 LUFS integrated) with a peak limiter (ceiling -1.5 dBFS) so the true peak stays at or below -1 dBTP. The checker reports how many dB of limiting the loudest voice peaks needed and warns above 2 dB; if it does, choose a lower target such as -16 LUFS instead of squashing the voice.
- No music is added.

Give the voice as a WAV file. If the narration comes as clips, join them with the planned gaps first, into a new file in `voice/`, and keep the original clips untouched.

### 23.3 Check the mix

```text
python scripts/quality-control/check_mix.py --voice <voice-norm.wav> --sfx-bus <sfx-bus.wav> --mix <mix.wav> \
       --cues <cue-sheet.csv> --voice-map <voice-map.json> --report <report.json>
```

It verifies that effects sit under the voice, that nothing clips, and reports loudness, peaks and gaps. Read the report and fix the cue sheet when a check fails. Do not tell the user the mix is good because the script ran; tell them which checks passed and which listening checks are pending.

### 23.4 Targets and thresholds

| Check | Pass |
|---|---|
| Integrated loudness | Within 1 LU of the target (default -14 LUFS) |
| True peak | At or below -1 dBTP |
| Clipping | None |
| Functional effect peaks vs nearby voice peaks | Design target 12 dB under; the check passes at 10 dB or more |
| Decorative effect peaks | Design target 18 dB under; passes at 16 dB or more |
| Ambience peaks | Design target 20 dB under the typical (median) voice peak; passes at 18 dB or more |
| `over-speech` cues without ducking | None |
| Unintended silence gaps in the mix | None longer than the planned pauses |

Loudness for sound-effect-only mixes on a quiet narration can push up the noise floor when normalising. Check the noise floor and the narration's own peaks before normalising a quiet recording.

### 23.5 Rendering the audio into the video

Mix first, then place the mixed audio on the final composition as an audio element (or mux it with FFmpeg) so the rendered video carries exactly the checked mix. After rendering, analyse the combined audio of the rendered file, not only the mix file.

### 23.6 Listening

Listen whenever playback is available to you. An agent usually cannot listen. In that case, write "listening review pending" in the QA report and ask the user to listen on headphones and on the speakers they will actually use. Say that laptop speakers hide low frequencies.

---

## 24. Rendering

### 24.1 Always use the wrapper

```text
powershell -File scripts/render/render.ps1 -Project <project-dir> -Output <file.mp4> [-Quality looks|draft|delivery] [-Workers 1]
```

The wrapper renders a HyperFrames project on the CPU with low-memory settings and the installed Chrome. Use it instead of running the renderer by hand so the same safe settings apply every time.

### 24.2 Rules

- **Never render a complete video without asking.** Short drafts the user asked for are allowed.
- **Never overwrite an existing export.** Write a new, versioned file name (`title-draft-v2.mp4`).
- **Make sure the installed Chrome is used** (section 30.2). A render must never download a browser.
- **No GPU flags** unless the audit proved a GPU encoder works.
- **One worker** on computers with 8 GB of RAM or less. Close other applications.
- Use `draft` while iterating, `looks` (CRF 16) for review drafts and `delivery` for finals.
- Render to `exports/drafts` or `exports/final` inside the project.

### 24.3 After rendering

1. List the output and note its size.
2. Run `check_video.py` (section 25).
3. Extract frames and a contact sheet.
4. Analyse the combined audio.
5. Write the render record: command, settings, time taken, warnings.

### 24.4 If a render fails or is slow

Read the error in full. See section 30. Do not retry the same command repeatedly.

---

## 25. Verifying output quality

### 25.1 Automated checks

```text
python scripts/quality-control/check_video.py <video.mp4> --width 1920 --height 1080 --fps 30 --report <report.json>
```

It verifies size, frame rate, codec, audio presence, black frames and frozen frames.

Also run: the HyperFrames lint and check before rendering; `check_mix.py` for audio; `check_repo.py` before sharing anything publicly.

### 25.2 Inspection by frames

- Take a snapshot or extract a frame at every scene boundary, at the moment text is fully visible, at maps and charts, at the first and last frames, and at the end of the fade.
- Build a contact sheet with true timestamps (put the time label on frames before selecting them, so labels show source time).
- View the frames. For Telugu, check shaping and clipping. For charts, check numbers against the claim ledger.

### 25.3 Pass/fail table

| Check | Pass |
|---|---|
| Width and height | Exactly the target |
| Frame rate | Within 0.01 of the target |
| Duration | Within one frame of the expected duration |
| Video codec and pixel format | H.264 and yuv420p |
| Audio | One AAC stereo stream, 48 kHz, matches the video duration |
| Black frames | None, except an intentional first or last fade |
| Frozen frames | None longer than 0.5 s, except an intentional hold that you list |
| Text | Fully inside the safe area, readable, no clipping, contrast as in section 20.4 |
| Telugu | No missing-glyph boxes; vowel signs and conjuncts intact in output frames |
| Facts | Every spoken or shown number matches the claim ledger |
| Sources | Every third-party asset has a register row and the credits are ready |
| Audio | Passes the table in section 23.4 |
| Sync | Visual events line up with the voice and effects within one frame in the checked frames |

### 25.4 What automated checks cannot do

They cannot tell you the video feels right, that the voice sounds natural, that the Telugu is correct, that the pacing is good or that a joke lands. A person must watch and listen.

### 25.5 The QA report

Write `documentation/qa-report.md` with two lists:

- **Automated checks run** (each with the result and the evidence).
- **Human review pending** (watching the full video, listening on headphones and speakers, Telugu spelling and meaning, fact review).

Include issues found, fixes, and caveats. Fix critical defects and re-render, producing a new version.

---

## 26. Subtitles

1. Deliver subtitles as `.srt` and `.vtt` files in `subtitles/`, one set per language. Burn them into the video only when the user asks.
2. Timing comes from the voice map and, where available, a transcript with word times. If only the script text exists, align subtitles to the segments and have the user confirm.
3. Rules: at most two lines per caption; about 42 characters per line for English is a good limit; break at clauses; keep captions inside safe margins; never cover key graphics.
4. Telugu subtitles: break only at word boundaries; use the Telugu font; check shaping in a test frame; use shorter lines because Telugu characters are wider.
5. Reading speed: aim for no more than about 17 characters per second; split or shorten captions that exceed it.
6. Keep subtitle files per language in separate folders when you make several versions.
7. Check the final caption list against the script for spelling and numbers.

---

## 27. Thumbnails

Make thumbnails only when the user asks.

1. Ask what the thumbnail should say or show, and whether to use a frame from the video or a designed image.
2. Use 1280x720 (16:9), keep the text to a few large words, keep key content away from the edges and the bottom-right corner where the video length badge sits.
3. Use only assets whose licence allows it, and record them in the asset register.
4. Do not use misleading images, fake screenshots or logos that imply endorsement.
5. Produce two or three options and let the user choose. Save them to `exports/final` with clear names. Do not upload them.
6. Say which checks you made (size, legibility at small size by looking at a reduced copy) and that visual judgement is the user's.

---

## 28. Language versions

### 28.1 Principle

Each language version is its own deliverable. Never overwrite one language with another. A Telugu version and an English version of the same topic share the research (claim ledger, sources, dossier) but not the script, voice, captions, graphics or exports.

### 28.2 Folder layout for several languages

```text
Projects/004-<name>/
  research/            shared
  scripts/en/   scripts/te/
  voice/en/     voice/te/
  subtitles/en/ subtitles/te/
  assets/graphics/en/   assets/graphics/te/      (language-specific graphics)
  assets/footage/       shared (same visual footage)
  compositions/en/      compositions/te/         (or one composition with a language variable)
  exports/drafts/en/  exports/drafts/te/  exports/final/en/  exports/final/te/
```

### 28.3 Making a second language

1. Finish and approve the first language.
2. Write the second script from the same dossier, keeping the same facts and claim IDs. Do not translate word for word; keep the meaning.
3. Mark machine-drafted text as unverified until a fluent reader reviews it.
4. Record or create a new voice track. A different language needs a different voice. Do not use a voice that lacks the language.
5. Re-time the visuals to the new narration. Use the new voice map to rebuild the cue sheet.
6. Rebuild language-specific graphics (titles, labels, captions, chart labels).
7. Test the new language's typography in output frames (section 20).
8. Export separately, with language in the file name.

### 28.4 Voices for each language

Check what voices are installed for the language. If none exist for Telugu or another language, say so, and offer the user's own recording or an approved cloud voice (permission matrix, section 2). Never fake a voice by using an English voice to read Telugu.

### 28.5 Bilingual video

A bilingual video (for example Telugu narration with English on-screen text or the reverse) is one project with a clear rule: which language the narration uses, which language the on-screen text uses, and which language the captions use. Confirm it in the brief.

---

## 29. Vertical and landscape formats

### 29.1 Formats

| Format | Size | Use |
|---|---|---|
| Landscape 16:9 | 1920x1080 | Standard YouTube videos (default) |
| Vertical 9:16 | 1080x1920 | Shorts and reels |
| Square 1:1 | 1080x1080 | Optional |

### 29.2 Rules

- Decide the format at the start. Changing it later is a rebuild of the layout.
- A vertical version is a re-composition, not a crop. Rebuild the layout for the tall frame: stack headline and subline, use larger text relative to the frame, keep key content in the central safe zone, and keep captions away from the bottom edge and the sides where platform interface elements sit.
- Footage that is landscape needs a deliberate crop or a blurred or graphic background plus the clip; do not just stretch.
- For Shorts, aim for 60 seconds or less, a hook in the first two seconds and one idea.
- Keep a separate composition file and separate exports for each format.
- Re-check safe margins, contrast and Telugu shaping in the tall layout.

### 29.3 Cutdowns

A short version cut from a long video is a new edit: new script, new voice-map analysis, new cue sheet, new checks.

---

## 30. Error handling and recovery

General method: read the whole error; identify the cause; fix the cause; verify; record. Never hide a failure. Never retry the same command in a loop.

### 30.1 NVENC (GPU encoder) fails

Symptom:

```text
Driver does not support the required nvenc API version. Required: 13.1 Found: 13.0
```

Cause: the installed FFmpeg build needs a newer graphics driver than the one installed. Fix: use CPU encoding (software H.264, `libx264`). Do not update the driver. Do not pass a GPU option to the renderer. Record that CPU encoding is in use.

### 30.2 The first render downloads a browser

Symptom in the render log: "Still getting Chrome ready; the first use downloads it" and "Browser: download". The renderer then fetches its own Chrome Headless Shell (about 284 MB) into a cache folder in the user's profile.

Prevention: point the renderer at the installed Chrome before the first render by setting the `HYPERFRAMES_BROWSER_PATH` environment variable to the Chrome executable (found by the audit, for example under `Program Files\Google\Chrome\Application\chrome.exe`). Ask before setting a user-level variable. Programs that were already running do not see a new variable; in the current session set it inline for the render command. `scripts/render/render.ps1` finds and sets the path for you.

Verification without rendering: the health check reports the browser source ("env" means the variable is being used).

Recovery if it already downloaded: tell the user what happened; do not delete the downloaded cache unless asked; if asked, delete only that cache folder and nothing else, and verify.

### 30.3 FFmpeg 9 removed `-vsync`

Symptom: `Unrecognized option 'vsync'`. Cause: newer FFmpeg builds removed it. Fix: use `-fps_mode` (for example `-fps_mode passthrough`).

### 30.4 A drive letter breaks FFmpeg filter options

Symptom: a filter option with an absolute Windows path (`result=C:/Users/...`) fails with "No option name near". Cause: the colon after the drive letter is read as an option separator. Fix: run FFmpeg from the output folder and use a relative path for the filter option, or escape the colon properly; use relative paths whenever a path sits inside a filter string. (Font files in `drawtext` need the colon escaped, for example `C\:/Windows/Fonts/arial.ttf`.)

### 30.5 PowerShell treats square brackets as wildcards

Symptom: `Copy-Item` silently copies nothing for a file whose name contains `[` or `]`. Fix: use `-LiteralPath` for source paths (and `-Destination` normally). Always verify the destination exists after copying and compare sizes or hashes.

### 30.6 Other failures seen in practice

| Symptom | Cause and fix |
|---|---|
| Render produces one extra frame (for example 241 frames for an 8 s clip) | Rounding at the cut point. Re-encode with an explicit frame limit (`-frames:v 240`) and verify the frame count |
| `lint` warns `media_variable_src_no_fallback` | A video bound to a variable also needs a normal fallback `src` |
| `lint` warns `first_frame_empty` | The first frame is covered by an opaque layer (for example an opening fade). Start the fade slightly below fully opaque or accept it as intentional and note it |
| `check` warns `container_overflow` on an intentionally oversized camera wrapper | Mark the wrapper with `data-layout-allow-overflow` |
| `check` warns `sweep_static` on a still test scene | Expected for static scenes. Ignore for a test scene, fix for real content |
| Telugu text looks cramped | A leftover negative letter-spacing rule from a template is applied. Remove it |
| A tiny file or empty frame at the first second | The opening fade is at full black. Check the animation start values |
| Audio sounds absent in a render | Check that each audio element has an `id`, a start time and a duration, and that the file path exists |
| Memory errors or very slow renders | Close applications, use one worker, low-memory mode, reduce layers, render shorter drafts |
| FFmpeg filter errors for paths | See section 30.4 |
| Python script fails to start | Confirm a real Python 3 (not the Store stub); the scripts use only the standard library |

### 30.7 Recovery habits

- Before any risky change, back up the file (section 32).
- Keep prior versions of scripts, cue sheets and exports. Never overwrite them.
- If an operation fails halfway, list what changed, say what is safe, and ask before cleaning up.
- If you cannot fix something, say exactly what blocks it, preserve completed work, and ask the user what they prefer.

---

## 31. Project documentation

Every project keeps a paper trail in `documentation/`. Write it as you go, not at the end.

| File | Contents |
|---|---|
| `00-brief.md` | The agreed brief and defaults used |
| `01-inventory.md` | Supplied files, classes, limits |
| `voice-analysis.md` | Voice map summary and limits |
| `reference-notes.md` | Reference findings with status |
| `asset-register.csv` | Every external asset with licence and credit |
| `credits.md` | Final credit lines and source list |
| `qa-report.md` | Automated checks run, human review pending, issues and fixes |
| `render-log.md` | Each render: command, settings, time, warnings, output hash |
| `decisions.md` | Choices the user made and the date |
| `changelog.md` | What changed between versions |

Rules:

- Use dates in the form `YYYY-MM-DD`.
- Record versions of tools you used.
- Record SHA-256 hashes for originals, prepared footage and final exports.
- Never put secrets or personal data in these files if the project will be shared.

---

## 32. Protecting user files

1. **Never modify, move, rename or delete the user's originals.** Work on copies in the project.
2. **Backups before modifying anything that already exists.** Copy it to a backup folder first. Record where.
3. **Hash what matters.** Record SHA-256 for originals, copies, prepared files and exports. Compare after every copy.
4. **Never overwrite an export or a script version.** Increment the version in the file name.
5. **Do not touch other projects.** One project per video; work only in the current one.
6. **Stay inside the agreed folders.** If you need to look elsewhere on the computer, ask.
7. **Delete only what you created in this session, and only when it is clearly temporary** (for example a scratch folder). Never delete anything the user made.
8. **Treat the user's recordings as private.** Do not copy them into the public repository, do not send them to a cloud service without permission and say what would be sent.
9. **Report every change you make to existing files** with before and after.
10. **Before publishing anything, scan it** (section 33.5 and `check_repo.py`).

---

## 33. Licences and sources

### 33.1 The asset register

`templates/asset-register.csv` is the single source of truth for external media:

```text
asset_id,scene_id,filename,source_url,creator,license,commercial_use,attribution,download_date,local_path
```

Fill it in the moment an asset is approved, and again after download. Never use an asset that is not in the register.

### 33.2 Credits

Create `documentation/credits.md` with one line per asset that needs or deserves credit, in the licence's required form, and a list of data sources. Put credits in the video description or end card as the licence requires.

### 33.3 Fonts and effects

- Inter and Noto Sans Telugu: SIL Open Font License; keep the licence text next to the font files.
- The sound effects generated by `make_sfx.py` are original synthetic sounds. Record the generator and the date.
- Any other font or sound needs a recorded licence and approval.

### 33.4 Third-party tools and skills

Tools, fonts and media remain under their own licences. Do not copy third-party code or text into this repository unless its licence allows redistribution; prefer calling the upstream tool. Keep a notice file for what was used.

### 33.5 Public safety scan

Before sharing a repository or a package publicly, run `python scripts/quality-control/check_repo.py --root .` and read the result. It looks for secrets, personal paths, large files and binaries. Then check by hand for: private recordings, copyrighted footage or frames, reference video files, browser binaries, caches, personal data, and third-party text without a licence.

### 33.6 Reference material

Keep links and your own analysis. Do not store reference videos, their frames or their contact sheets in a public repository.

---

## 34. Production stages table

Each stage ends with its deliverables saved. Stop at a gate and show the user.

| # | Stage | Input | Output | Gate |
|---|---|---|---|---|
| 0 | Bootstrap and system audit | Clone, computer | `system-report.json`, recommended settings, install record | Approval for installs |
| 1 | Project creation and requirements | Topic, preferences | New project folder, `00-brief.md` | Brief confirmed |
| 2 | Inventory | Supplied files | `01-inventory.md`, hashes | None |
| 3 | Research and fact-check | Topic | `claim-ledger.csv`, `dossier.md`, sources | Review of key claims |
| 4 | Story design | Dossier | `01-story-outline.md` | Outline approved |
| 5 | Script (or script analysis) | Outline, user text | `script-v1.md`, `voiceover-clean.txt`, `pronunciation.md`, `chapters.md` | Script approved |
| 6 | Voice | Recording or approved voice option | Voice files, `voice-map.json`, `voice-analysis.md` | Narration approved |
| 7 | Reference learning | Reference videos | Reference notes, style rules | None (or approval of style) |
| 8 | Storyboard and shot list | Script, voice map | `storyboard.md`, `shotlist.csv` | Storyboard and asset list approved |
| 9 | Asset acquisition | Approved list | Files, hashes, asset register | Per-item approval, downloads only after yes |
| 10 | Asset preparation | Raw assets | Prepared clips and images | None |
| 11 | Build scenes | Storyboard, assets | HyperFrames compositions, lint and check clean, snapshots | Review of snapshots |
| 12 | Sound events and cue sheet | Voice map, timeline | `events.csv`, `cue-sheet.csv` | Cue sheet reviewed |
| 13 | Mix | Voice, cue sheet | `sfx-bus.wav`, `mix.wav`, `check_mix` report | Mix checks pass |
| 14 | Draft render | Compositions, mix | Short draft MP4, `check_video` report, contact sheet | Review of the draft |
| 15 | Subtitles | Voice map, script | `.srt`, `.vtt` | Spelling check |
| 16 | Full render | Approved draft | Final MP4 | Explicit approval to render |
| 17 | Final QA | Final MP4 | `qa-report.md` (automated and pending human review) | Human review |
| 18 | Delivery | Everything | Delivery package (section 37) | Never publish without explicit approval |

---

## 35. Quality-control criteria

### 35.1 Video

| Criterion | Threshold |
|---|---|
| Resolution | Exactly 1920x1080 (or the chosen format) |
| Frame rate | 30 fps within 0.01 |
| Duration | Matches the plan within one frame |
| Codec | H.264, yuv420p, progressive |
| Black frames | None except intentional edge fades |
| Frozen frames | None over 0.5 s unless listed |
| Missing media | None; every referenced file exists |
| Text safe area | At least 96 px margin at 1080p |
| Text size | At least 28 px for reading text |
| Contrast | 4.5:1 small text, 3:1 large text |
| Telugu shaping | No tofu, no broken conjuncts in output frames |
| Scene continuity | Palette, type, motion and levels consistent across scenes |

### 35.2 Audio

| Criterion | Threshold |
|---|---|
| Integrated loudness | Target -14 LUFS, within 1 LU |
| True peak | At or below -1 dBTP |
| Clipping | None |
| Effects under voice | 12 dB (functional), 18 dB (decorative), 20 dB (ambience) under nearby voice peaks |
| Effects over speech | Each marked `over-speech` and ducked |
| Gaps and glitches | None unintended |
| Sync | Cues land on their events |

### 35.3 Content

| Criterion | Threshold |
|---|---|
| Facts | Each spoken or shown fact is in the claim ledger as verified, or is labelled |
| Sources | Each chart, map and document card shows its source |
| Rights | Each external asset is in the register with credits ready |
| Honesty | Illustrations are labelled; location claims are attributed |

### 35.4 Process

| Criterion | Threshold |
|---|---|
| Hashes recorded | Originals and finals |
| Backups made | Before modifying existing files |
| Reports | `qa-report.md` lists automated checks and pending human review |

A check "passes" only with evidence you can quote. If you did not run it, it is "not run", never "passed".

---

## 36. Reject-the-first-draft quality bar

Do not show or deliver a first draft that shows any of these. Fix them first.

- Generic-sounding narration or sentences that could fit any topic.
- Random stock footage unrelated to the sentence.
- Repeated zooms, particles, glows or glitch effects used as decoration.
- Every sentence shown as giant on-screen text.
- Charts without source, units or context.
- Maps with inaccurate geography.
- A hook that promises something the video never delivers.
- A montage that looks polished but explains nothing.
- Sound effects on every cut, or effects that compete with the voice.
- Telugu that is cramped, clipped, split by character or unreviewed.
- Inconsistent type, colour or motion between scenes.
- Facts you have not traced to a source.

Prefer fewer, more meaningful visual moments. One well-built map, chart or document card beats ten decorative transitions.

---

## 37. Delivery checklist

Before telling the user a video is delivered, confirm each item exists (list the files, with size) or state why not:

- [ ] Final MP4, with path, size, resolution, frame rate, duration, codec and SHA-256.
- [ ] Project sources: compositions, fonts used, prepared assets (or how to rebuild them).
- [ ] Script, storyboard and shot list.
- [ ] Voice map and the cue sheet used for the mix.
- [ ] Subtitle files (`.srt`, `.vtt`) per language.
- [ ] Credits and sources text for the description.
- [ ] Asset register with licences.
- [ ] Claim ledger and dossier.
- [ ] QA report with automated checks and pending human reviews listed.
- [ ] Render settings and the render record.
- [ ] Thumbnails, titles and descriptions if the user asked.
- [ ] Optional vertical or alternate-language versions if requested.
- [ ] A short list of limitations that remain.

Never upload or publish. Say clearly that nothing was published.

---

## 38. Appendices

### 38.1 Command cheat sheet

```text
# System
powershell -File scripts/system-audit/audit.ps1 -OutFile system-report.json

# Voice
python scripts/audio-analysis/analyze_voice.py <audio> --out <dir>

# Sound effects
python scripts/audio-analysis/make_sfx.py --out assets/sfx
python scripts/voice-timing/build_cue_sheet.py --voice-map <voice-map.json> --events <events.csv> \
       --sfx-manifest assets/sfx/manifest.json --out <cue-sheet.csv>
python scripts/audio-analysis/mix_audio.py --voice <voice.wav> --cues <cue-sheet.csv> --sfx-dir assets/sfx --out-dir <dir>
python scripts/quality-control/check_mix.py --voice <voice-norm.wav> --sfx-bus <sfx-bus.wav> --mix <mix.wav> \
       --cues <cue-sheet.csv> --voice-map <voice-map.json> --report <report.json>

# Render and checks
powershell -File scripts/render/render.ps1 -Project <project-dir> -Output <file.mp4> -Quality looks -Workers 1
python scripts/quality-control/check_video.py <video.mp4> --width 1920 --height 1080 --fps 30 --report <report.json>

# Repository hygiene
python scripts/quality-control/check_repo.py --root .
python scripts/quality-control/validate_skills.py --root .
```

### 38.2 Templates

`templates/` holds CSV and JSON starting files: shot list, claim ledger, asset register, audio cue sheet, install manifest, and the project template folder.

### 38.3 File formats at a glance

- `events.csv`: `scene_id,event_id,visual_event,event_time_s,event_type,importance,anchor_hint`
- `cue-sheet.csv`: `cue_id,scene_id,event_id,visual_event,event_time_s,cue_time_s,duration_s,effect_file,fade_in_ms,fade_out_ms,gain_db,nearby_voice_dbfs,voice_state,ducking,snap_note`
- `claim-ledger.csv`: `claim_id,claim,evidence,source_url,source_date,confidence,script_line,status`
- `asset-register.csv`: `asset_id,scene_id,filename,source_url,creator,license,commercial_use,attribution,download_date,local_path`
- `shotlist.csv`: `scene_id,in_time,out_time,narration_anchor,visual_goal,asset_type,search_query,composition,camera_movement,graphic_treatment,sfx,source_url,license,status`

### 38.4 Glossary

- **LUFS**: a loudness unit; integrated loudness is the average over the whole programme.
- **True peak (dBTP)**: the highest level the signal can reach after conversion, measured in decibels relative to full scale.
- **Ducking**: lowering one sound (effects) while another (voice) is present.
- **Voice map**: the analysis of the narration (speech, pauses, segments, levels).
- **Cue sheet**: the list of sound effects with their timing, gain and ducking.
- **Conjunct (Telugu)**: a joined consonant cluster drawn as one shape; splitting it breaks the text.
- **Safe area**: the inner part of the frame where text and key graphics stay readable on every device.
- **Scrim**: a darkening layer between footage and text that keeps text legible.

### 38.5 A short opening script for Claude

When a session begins in a fresh repository:

1. Say what you found (repository present, system report present or missing).
2. If setup is missing, run the audit and propose the plan (section 5).
3. If setup is done, ask for the topic.
4. State the defaults you will use.
5. Never start downloading, installing, rendering a full video or publishing without the approval the permission matrix requires.
