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
