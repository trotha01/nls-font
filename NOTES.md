# Sources and confidence

## What exists
- **Character set (repertoire, codes, special glyphs):** SRI ARC, *Development of a Multidisplay Time-Shared Computer Facility*, Apr 1968, App. B "Hardware Reference Manual" sec. 9, pp. B-40/B-41 (PDF p.117-118), bitsavers `pdf/sri/arc/1968/`. 96 codes: ASCII-1963-like capitals, digits, punctuation, `↑` (076) and `←` (077), center dot (100), overbar/underline drawn outside the cell with no advance (133/134), plot marks `|` `◇` `␣` (d), tab `⇥` (151) and CR `↲` (155). Sec. 6A1B: "The character generator can produce 128 characters but at present only 96 are implemented. The lower case codes act as nulls." Copies in `docs/img/charset-table-1968-*.png`.
- **No stroke/vector tables were found.** The shapes lived in the Tasker generator hardware; the 1968 reports, NASA CR-1270 (NTRS 19690006808) and the 1969 report give only timings (~8 µs/char, 4 sizes, 32-128 chars/line). DTIC AD0843577/AD0855579 not reachable by direct download (HTML wall); CHM NLS sources not checked (character shapes are in hardware, not software, so unlikely to help).
- **Shapes:** traced by eye from the original DVD master of the FJCC 1968 demo reel 1 (archive.org `XD300-23_68HighlightsAResearchCntAugHumanIntellect`, `.cdr` ISO, MPEG-2 720x480), 20-frame temporal averages at 537-555 s (shopping list) and 1460/1605 s (ARC goals page), plus NASA CR-1270 Figs 3-4 (screen photos). Comparison: `docs/img/compare.png`.

## Per-glyph source
- table: ← _ ⇥ ↲ ␣ ◇ |
- traced: ( ) , - . / : [ ] ↑ 0 1 2 3 4 5 6 7 8 9 A B C D E F G H I K L M N O P R S T U V W X Y · ‾
- guessed: ! " # $ % & ' * + ; < = > ? @ \ J Q Z

table = form given in the 1968 table; traced = seen in demo frames/photos; guessed = in the set but not seen clearly, drawn in the same style.

## Traced features worth knowing
- G is drawn like a 6 (closed lower bowl), visible in GENERAL, ORANGES, BEING.
- T has its stem left of centre and the bar's right end turned down (reads almost as Γ).
- M has a narrow vee to mid height; W has a short centre stroke.
- Glyphs are about 0.8 as wide as tall; CRT bloom and the 875-line rescan make the screen look heavier than the beam, so **Bold** is closest to how the demo looks, **Regular** to the beam itself.
- Exact stroke order/paths of the hardware are unknown; at 720x480 a glyph is ~11x14 px, so curve details (e.g. 2, 3, 5, S terminals) are approximations.

## Choices
- Lower case a-z map to the capitals (the 1968 hardware showed none). `^` maps to `↑`; `_` is the out-of-cell underline. Overbar (U+203E) and `_` have zero advance, so type them before the letter they mark, as on NLS.

## Screen font (added 2026-12-14)
- Frames: 20-frame temporal averages from the reel 1 DVD master at 543 s (grocery list, close CRT shot) and 1530 s / 1605 s (ARC goals and approach pages, projected screen). Saved in `screen/frames/`; transcriptions in `screen/frames.json`.
- Letters are cut out by slot (the display is monospaced), keeping each letter's own vertical offset from the fitted line, so the screen's real jitter stays in the samples. A sample is kept only if it matches the median of its own letter better than any other letter's (`screen/select_crops.py`).
- Aspect: the DVD is 720x480 shown at 4:3, so traced widths are scaled by 1/1.125. Advance is the measured pitch (0.79 x the bloomed cap height).
- Per-glyph source for the Screen font: `screen/screen-sources.json`.

### Video emboss layers (added 2026-12-14)
The film's letters look raised: a bright rim right of strokes and a long darker trail along each
scan line. This is analog video overshoot and tube smear, not lighting. Measured on t543/t1530/t1605
(stroke profiles across 1200-2500 stroke centres per frame), the Screen font now has three more COLR
layers under the glow: a trailing streak (palette 3), a dark pre-shoot copy 3 px left (palette 3)
and a pale overshoot copy 7 px right (palette 2), in 80 px-cap canvas pixels. It is one fixed effect
on every letter; the rim is white, so it shows on light grounds and fades on dark ones.

### Sharper source frames (2026-12-14)
The first Screen build used close-up shots (reel 1 at 9:03, 25:30, 26:45), which are soft. All three
reels were scored for text sharpness at 1 fps and checked by eye; the clearest text is the
full-screen shopping list at reel 1, 9:08-9:12 (screen/frames/r1_548.png, r1_552.png). The font is
now built only from those (screen/frames_sharp.json): 292 letters, 31 characters from film. V was
dropped (its two samples were mislabelled E); V, J, Q, X, Z and most punctuation come from the
stroke design. The old frames.json stays for reference.

### Crisper core (2026-12-14)
Samples are unsharp-masked (SHARPEN 1.5, sigma 4) before tracing, the core is traced at ink 0.55, and the glow is one faint layer. The specimen shows the font dark on a light film-grey ground, blur off by default.

### NLS 1968 Embossed (2026-12-14)
build_emboss.py: the clean stroke design at bold weight with the film emboss as vector COLR layers (rim right 0.085 cap, shade left 0.04 cap, trail 0.45 advance). fonts/NLS1968Embossed-Regular.ttf.

### Why it looks handwritten, and NLS 1968 Embossed v0.2 (2026-12-14)
On the film (reel 1, shopping list) the lettering reads as hand-drawn because:
- upright strokes are heavier than flat ones: the camera smears along the horizontal scan line, so
  a vertical stroke spreads sideways while a horizontal one only gets longer;
- stroke ends and corners swell into round blobs: the beam slowed and dwelt where a stroke started,
  stopped or turned, so those points got more light;
- each letter's baseline and height drift by a few percent, and letters tilt slightly: analog
  deflection noise and the curved, keystoned CRT face seen at an angle by the camera;
- straight strokes bow a little and stroke points wander: the analog stroke generator was not exact;
- no two copies of a letter match, and spacing is not perfectly even;
- small holes in B, 8, 6 and A fill in, and brightness varies from letter to letter.
build_emboss.py now reproduces the first five in vector form: verticals 1.3x as thick as horizontals,
blobs at ends and turns over 70 degrees, per-letter baseline (+-5% cap), size (+-3%) and tilt (+-2 deg)
jitter, point wobble (+-0.12 grid) and bowed long strokes, with three alternates per glyph cycled by calt.

## Emboss measured from the film (2026-12-15)
Frames t543, t1530, t1605 (1440 px wide). Pixels beside each stroke edge, compared with the screen's median background:
- Right side: median 11 to 13 levels *darker* than background at 3 to 6 px; the brightest 10% reach only 0 to +18 levels. There is no bright white rim.
- Left side: about 3 to 7 levels darker again than the right side at 3 to 6 px; the darkest 10% reach -25 to -40.
- The specimen therefore uses a highlight of white at 7% (about +6 to +8 levels on the film's grey) and a shade of black at 10%.

### SHOPLIST shot (Trevor's reference, 2026-12-15)
Edge profiles by how much open screen follows the edge (image 1466 px wide, glyphs about 45 px tall):
- Right of a stroke with 12+ px open after it: a bright bump starting about 3 px out, peaking at +31 levels about 6 to 7 px out, gone by about 11 px.
- Right of a stroke with less than 10 px before the next stroke (counters, between close strokes): no bump, only dark blur.
- Left of a stroke: dark smear only (-35 at 3 px, fading by about 9 px), no highlight.
So the rim is a scan-line overshoot after a dark-to-light change that needs open screen to show. The specimen draws it with an SVG filter: a band 0.04 to 0.17 em past the trailing edge, removed wherever a stroke lies within 0.15 em ahead.

### Scan-line simulation (2026-12-15)
The newest specimen sample draws the letters on a canvas, then runs every row through a simulated video chain in the scan direction: a fast low-pass (tau 0.035 em) plus peaking K*(fast - slow), slow tau 0.06 em, K 6 at 100%, with a 0.05 em smear on the leading side. Measured on the render (32 px): +30 levels right of open edges, matching the SHOPLIST shot (+31). Its narrow-gap suppression is weaker than the film at this size.

## Width and weight against the SHOPLIST shot (2026-12-15)
Rendered APPLES, BANANAS, SOUP, ASPIRIN, blurred to the film, compared at the film word height (half-max boxes).
- Before (XSCALE 1.15, WEIGHT 85): words 10-22% too wide (film/ours 0.78-0.90), ink coverage 0.40-0.48 vs film 0.57-0.66, rms 0.32.
- After (XSCALE 1.05, WEIGHT 130): width film/ours 0.91-1.01, ink 0.58-0.66 vs 0.57-0.66, rms 0.25.
- An earlier reading of 15-25% too wide came from a browser render with extra letter spacing; it was wrong.
- Left over: per-letter placement and shapes (the film letters wander), not width or weight.
