"""Build NLS 1968 Embossed: the clean stroke design with the film's video "emboss" as colour layers.

The 1968 video adds a bright overshoot rim just right of each stroke, a faint dark pre-shoot
left of it and a pale trail along the scan line (measured in screen/, see NOTES.md). Here the
same effect is made in vector form from the crisp stroke outlines, so edges stay sharp:

  layer 0  trail   core smeared to the right, minus the core     palette 2 (dark, faint)
  layer 1  shade   core shifted left, minus the core             palette 2
  layer 2  rim     core shifted right, minus the core            palette 1 (pale)
  layer 3  core    the letter                                    text colour

Usage: python build_emboss.py [outdir]
"""
import sys
from pathlib import Path

from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.tables.O_S_2f_2 import Panose
from shapely.affinity import translate
from shapely.ops import unary_union

import glyphs as G
from build import ADVANCE, UNIT, UPM, draw, glyph_name, outline

FAMILY = "NLS 1968 Embossed"
VERSION = "0.1"
WEIGHT = G.WEIGHT * 1.6   # the film letters read bold
CAP = G.CAPHEIGHT * UNIT
RIM_DX = 0.085 * CAP      # film: ~7 px right of an 80 px cap
SHADE_DX = -0.04 * CAP    # film: ~3 px left
TRAIL = (0.45 * ADVANCE, 8)  # length of the scan-line trail, steps


def layers(core):
    if core is None or core.is_empty:
        return {}
    rim = translate(core, RIM_DX).difference(core)
    shade = translate(core, SHADE_DX).difference(core)
    length, n = TRAIL
    trail = unary_union([translate(core, length * i / n) for i in range(1, n + 1)])
    trail = trail.difference(core.buffer(2)).difference(rim)
    return {"trail": (trail, 2), "shade": (shade, 2), "rim": (rim, 1)}


def main(outdir):
    order = [".notdef", "space"] + [glyph_name(c) for c in G.GLYPHS if c != " "]
    cmap = {32: "space"}
    for c in G.GLYPHS:
        if c != " ":
            cmap[ord(c)] = glyph_name(c)
    for alias, target in G.ALIASES.items():
        cmap[ord(alias)] = glyph_name(target)

    notdef = [[(0, 0), (G.ADVANCE - 2, 0), (G.ADVANCE - 2, 6), (0, 6), (0, 0)]]
    geoms = {".notdef": outline(notdef, WEIGHT), "space": None}
    for c, strokes in G.GLYPHS.items():
        if c != " ":
            geoms[glyph_name(c)] = outline(strokes, WEIGHT)

    colr, extra = {}, []
    for n in order[2:]:
        lay = layers(geoms[n])
        if not lay:
            continue
        colr[n] = []
        for key, (g, pal) in lay.items():
            if g.is_empty:
                continue
            ln = f"{n}.{key}"
            geoms[ln] = g
            extra.append(ln)
            colr[n].append((ln, pal))
        colr[n].append((n, 0xFFFF))
    order += extra

    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    out = {}
    for n in order:
        pen = TTGlyphPen(None)
        draw(pen, geoms[n], clockwise_outer=True)
        out[n] = pen.glyph()
    fb.setupGlyf(out)
    zero = {glyph_name(ch) for ch in G.ZERO_ADVANCE}
    metrics = {}
    for n in order:
        g = geoms[n]
        lsb = int(g.bounds[0]) if g is not None and not g.is_empty else 0
        metrics[n] = (0 if n.split(".")[0] in zero else ADVANCE, lsb)
    fb.setupHorizontalMetrics(metrics)
    asc, desc = 8 * UNIT, -3 * UNIT
    fb.setupHorizontalHeader(ascent=asc, descent=desc)
    fb.setupNameTable({
        "familyName": FAMILY, "styleName": "Regular",
        "uniqueFontIdentifier": f"NLS1968Embossed-Regular-{VERSION}",
        "fullName": f"{FAMILY} Regular", "psName": "NLS1968Embossed-Regular",
        "version": f"Version {VERSION}",
        "copyright": "Recreation of the SRI ARC NLS (1968) display character set. OFL-1.1.",
        "licenseDescription": "SIL Open Font License 1.1",
    })
    fb.setupOS2(sTypoAscender=asc, sTypoDescender=desc, usWinAscent=asc, usWinDescent=-desc,
                sxHeight=G.XHEIGHT * UNIT, sCapHeight=CAP, usWeightClass=400, fsSelection=0x40)
    pan = Panose(); pan.bFamilyType, pan.bProportion = 2, 9
    fb.font["OS/2"].panose = pan
    fb.setupPost(isFixedPitch=1)
    fb.setupHead(unitsPerEm=UPM, fontRevision=float(VERSION))
    fb.font["COLR"] = buildCOLR(colr)
    # 0 unused, 1 = pale overshoot rim, 2 = faint dark shade and trail
    fb.font["CPAL"] = buildCPAL([[(0.07, 0.09, 0.09, 1.0), (1.0, 1.0, 0.98, 0.9), (0.15, 0.17, 0.17, 0.10)]])
    path = Path(outdir) / "NLS1968Embossed-Regular.ttf"
    fb.save(str(path))
    return path


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "fonts")
    out.mkdir(parents=True, exist_ok=True)
    print(main(out))
