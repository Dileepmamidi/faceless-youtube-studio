# Fonts used in this project

Both fonts are licensed under the SIL Open Font License, Version 1.1 (the full text is in each folder's `OFL.txt`, taken from the upstream download). Keep each `OFL.txt` next to its font file if you share or redistribute this project.

Downloaded 2026-11-27 from the official upstream GitHub releases.

## Inter (English)
- Folder: `inter/`
- File: `InterVariable.woff2` (variable, weights 100-900, upright only), copied unmodified from `web/InterVariable.woff2` in the release zip
- Version: Inter 4.1 (released 2024-11-16)
- Source: https://github.com/rsms/inter/releases/tag/v4.1 (`Inter-4.1.zip`)
- Zip SHA-256: 9883FDD4A49D4FB66BD8177BA6625EF9A64AA45899767DDE3D36AA425756B11E
- File SHA-256: 693B77D4F32EE9B8BFC995589B5FAD5E99ADF2832738661F5402F9978429A8E3
- Copyright (c) 2016 The Inter Project Authors. "Inter" is a trademark of Rasmus Andersson.
- CSS family name in this project: `InterLocal`

## Noto Sans Telugu (Telugu)
- Folder: `noto-sans-telugu/`
- File: `NotoSansTelugu-VF.ttf` (variable weight axis, unhinted slim build), copied unmodified from `NotoSansTelugu/unhinted/slim-variable-ttf/NotoSansTelugu[wght].ttf` and renamed only to avoid brackets in the URL
- Version: NotoSansTelugu v2.005 (released 2023-09-28)
- Source: https://github.com/notofonts/telugu/releases/tag/NotoSansTelugu-v2.005 (`NotoSansTelugu-v2.005.zip`)
- Zip SHA-256: 3553E00CA341DC06F4A143C604DD93A1342553169B5A06DC8B0FF50AB6EBA0A2
- File SHA-256: 6C06DE88B2D420D899543724A13765994191CD29860C6226EFCA098B51FEC64B
- Copyright 2022 The Noto Project Authors (https://github.com/notofonts/telugu)
- CSS family name in this project: `NotoTeluguLocal`

## Why custom family names
HyperFrames resolves a bundled "Inter" by name and may fetch other weights from Google Fonts. The `Local` names make the project always use the files in this folder, with no Google Fonts requests.

## Usage rules
- Use 1-2 families and 2-3 weights.
- Animate Telugu by whole words or phrases, never by individual characters, or the conjunct shaping breaks.
- Set `lang="te"` on Telugu text.
