# NLS 1968

Monoline recreation of the display character set of Doug Engelbart's NLS as shown in the December 1968 "Mother of All Demos" (SRI ARC, Tasker stroke character generator). 96-code set, monospaced, TTF and OTF, Regular (beam) and Bold (CRT bloom).

![compare](docs/img/compare.png)

*Top of each pair: frame from the 1968 demo; below: this font.*

- Fonts: `fonts/`
- Sources and per-glyph confidence: [NOTES.md](NOTES.md)
- Build: `pip install fonttools shapely && python build.py fonts` (strokes in `glyphs.py`)

License: SIL OFL 1.1.
