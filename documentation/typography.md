# Typography

English uses Inter. Telugu uses Noto Sans Telugu. Both are bundled as local files under the SIL Open Font License, so videos never depend on a font service at render time.

## Font files
| Font | File | Licence | CSS family name |
|---|---|---|---|
| Inter 4.1 (variable, weights 100 to 900) | `assets/fonts/inter/InterVariable.woff2` | OFL 1.1 (`assets/fonts/inter/OFL.txt`) | `InterLocal` |
| Noto Sans Telugu 2.005 (variable weight) | `assets/fonts/noto-sans-telugu/NotoSansTelugu-VF.ttf` | OFL 1.1 (`assets/fonts/noto-sans-telugu/OFL.txt`) | `NotoTeluguLocal` |

`assets/fonts/FONTS.md` records sources, versions and hashes. Keep each `OFL.txt` beside its font file if you copy the fonts into a project.

## Declaring the fonts
Use distinct family names. A plain `Inter` can be resolved by HyperFrames' own bundle, which may fetch other weights from a font service. The `Local` names always use your files.

```css
@font-face {
  font-family: "InterLocal";
  src: url("assets/fonts/inter/InterVariable.woff2") format("woff2");
  font-weight: 100 900;
  font-style: normal;
  font-display: block;
}
@font-face {
  font-family: "NotoTeluguLocal";
  src: url("assets/fonts/noto-sans-telugu/NotoSansTelugu-VF.ttf") format("truetype");
  font-weight: 100 900;
  font-style: normal;
  font-display: block;
  unicode-range: U+0C00-0C7F, U+200C-200D, U+1CDA, U+A830-A839;
}
:root { --font-display: "InterLocal", "NotoTeluguLocal", sans-serif; }
```

The `unicode-range` makes Telugu characters (and the zero-width joiners Telugu shaping uses) come from the Telugu font and everything else from Inter. Put the `@font-face` rules in the page that mounts scenes, so the file paths are correct. Do not load fonts from a CDN.

## Telugu rules
- Mark Telugu text with `lang="te"`.
- Animate whole words, whole lines or whole text groups. Never split Telugu into individual characters or code points: vowel signs and conjuncts would separate from their base letters.
- Never use letter-spacing on Telugu. Negative letter-spacing collapses the shaping; set it to `0`.
- Give Telugu generous line height (about 1.3 to 1.5). Taller marks above and below the line are clipped by tight boxes.
- If you animate Telugu inside a mask (a slide-up reveal), give the mask vertical padding of roughly 0.28 em above and 0.3 em below, and cancel it with a matching negative margin so layout does not move.
- Keep Telugu to one or two weights. Heavy weights read well on video at large sizes.

## English rules
- Use one or two weights, clear hierarchy and consistent sizes. Use light negative tracking only on large headlines.

## Size and safe margins
| Use | Guideline at 1080p |
|---|---|
| Hero headline | 120 to 160 px (Telugu), 60 to 80 px (English line) |
| Body and labels | 40 to 60 px |
| Smallest text that must be read | never below 28 px (about 2.6 percent of the short side) |
| Side margin | at least 140 px (landscape); wider for vertical |
| Vertical (9:16) | keep key text away from the top 250 px and the bottom 400 px, where apps overlay interface elements |

## Contrast
- White text over footage needs a darkening gradient or scrim. Measure the actual footage rather than assuming.
- Aim for at least 4.5 to 1 for small text and 3 to 1 for large text. Check with HyperFrames' check command, which samples contrast, and by looking at frames.
- Amber or coloured small text needs the strongest scrim.

## Testing Telugu shaping
Always test Telugu in real output frames, not only in a browser preview. Use a test scene that contains:

1. **Vowel signs:** a consonant with every vowel sign, for example the letters followed by the signs for aa, i, ii, u, uu, vocalic r, e, ee, ai, o, oo, au, and the anusvara and visarga.
2. **Conjuncts:** clusters such as ksha, jna, stra, kta, pra, shri, nna, ddha, tva and kryya.
3. **Punctuation:** curly quotes, em and en dashes, commas, semicolons, brackets, question and exclamation marks and digits.
4. **Mixed text:** a line mixing Telugu words, English words, numbers and currency symbols.

Check that:
- no letter appears as an empty box,
- conjuncts form joined shapes rather than showing a visible virama,
- vowel signs sit attached to their consonant and are not clipped,
- spacing looks even.

Take snapshots at several moments (for example `npx hyperframes snapshot --at 1,3,5`), inspect them at full size, and re-test after any change to fonts or CSS. Ask a Telugu reader to review the final captions.

## Subtitles
- Burn subtitles in the same two fonts.
- Two lines at most, one clause per caption, inside the safe area.
- Break Telugu lines only at word boundaries.
