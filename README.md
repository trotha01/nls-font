# NLS 1968

Recreations of the display lettering of Doug Engelbart's NLS as seen in the December 1968 "Mother of All Demos" (SRI ARC, Tasker stroke character generator, filmed off 5-inch CRTs).

## NLS 1968 Screen (traced from the film)

`fonts/NLS1968Screen-Regular.ttf` looks the way the audience saw it: blobby, uneven, glowing. Each letter is traced from real letters cut out of the original film master, not redrawn.

![screen](docs/img/compare-screen.png)

*Top: the 1968 film (frame at 26:45, reel 1). Bottom: NLS 1968 Screen.*

- **Main glyph:** the pixel median of every clean sample of that letter (579 cut out, 2 to 42 per letter after rejecting mislabelled ones).
- **Alternates:** up to three single real samples per letter. The `calt` feature rotates through them, so neighbouring letters differ in weight, height and edges as they did on screen.
- **Glow:** COLR colour layers add a stepped soft halo. Apps without colour-font support show only the core.
- **What it can't do:** an outline font can't be blurred. For the full film softness, add a light blur where you set it, e.g. CSS `filter: blur(0.6px)`.

Traced from the film: - : 1 2 3 4 5 7 A B C D E F G H I K L M N O P R S T U V W X Y
Not seen often enough, drawn from the stroke design and rendered through the same screen look: ! " # $ % & ' ( ) * + , . / ; < = > ? @ [ \ ] ↑ ← 0 6 8 9 J Q Z · ‾ _ ⇥ ↲ ␣ ◇ |

Rebuild: `screen/extract.py` (cut letters from `screen/frames/` using `screen/frames.json`), `screen/select_crops.py`, `screen/build_screen.py` (needs potrace).

## NLS 1968 Regular/Bold (clean stroke design)

`fonts/NLS1968-{Regular,Bold}.{ttf,otf}`: a clean monoline reading of the same shapes, for when you want it crisp. Strokes in `glyphs.py`, built with `build.py`.

![compare](docs/img/compare.png)

Sources and per-glyph confidence: [NOTES.md](NOTES.md). License: SIL OFL 1.1.
