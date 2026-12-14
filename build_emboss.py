"""Build NLS 1968 Embossed: the clean stroke design with the film's video "emboss" as colour layers.

The 1968 video adds a bright overshoot rim just right of each stroke, a faint dark pre-shoot
left of it and a pale trail along the scan line (measured in screen/, see NOTES.md). Here the
same effect is made in vector form from the crisp stroke outlines, so edges stay sharp:

  layer 0  trail   core smeared to the right, minus the core     palette 2 (dark, faint)
  layer 1  shade   core shifted left, minus the core             palette 2
  layer 2  rim     core shifted right, minus the core            palette 1 (pale)
  layer 3  core    the letter                                    text colour

Usage: python build_emboss.py [outdir]
Builds three fonts: NLS 1968 Hand (clean strokes, hand-drawn), NLS 1968 Embossed (exact
strokes, emboss) and NLS 1968 Embossed Hand (both).
"""
import sys
from pathlib import Path

from fontTools.colorLib.builder import buildCOLR, buildCPAL
import math
import random

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.tables.O_S_2f_2 import Panose
from shapely.affinity import rotate, scale, translate
from shapely.geometry import LineString, Point
from shapely.ops import unary_union

import glyphs as G
from build import ADVANCE, UNIT, UPM, draw, glyph_name, outline

VERSION = "0.3"
STYLES = {  # file stem: (family, emboss, hand)
    "NLS1968Hand": ("NLS 1968 Hand", False, True),
    "NLS1968Embossed": ("NLS 1968 Embossed", True, False),
    "NLS1968EmbossedHand": ("NLS 1968 Embossed Hand", True, True),
}
WEIGHT = G.WEIGHT * 1.3   # the film letters read bold
CAP = G.CAPHEIGHT * UNIT
RIM_DX = 0.085 * CAP      # film: ~7 px right of an 80 px cap
SHADE_DX = -0.04 * CAP    # film: ~3 px left
TRAIL = (0.45 * ADVANCE, 8)  # length of the scan-line trail, steps

# Hand-drawn look, as seen on the film (see NOTES.md "Why it looks handwritten"):
VARIANTS = 3          # alternates per glyph, cycled by calt so neighbours differ
V_THICK = 1.3         # vertical strokes heavier than horizontal ones (video smears along scan lines)
BLOB = 0.57           # beam dwell: a round blob of radius BLOB*weight at stroke ends and corners
JITTER = 0.12         # wobble of each stroke point, in grid steps
BASE_JIT = 0.05       # baseline shift per letter, fraction of cap height
SIZE_JIT = 0.03       # cap height change per letter
TILT = 2.0            # rotation per letter, degrees
BOW = 0.06            # long straight strokes bow slightly, grid steps


def hand_outline(strokes, weight, seed):
    """Monoline outline with the film's irregularities; seed 0 is the plain design."""
    if seed == 0:
        rnd = None
    else:
        rnd = random.Random(seed * 7919 + sum(len(s) for s in strokes))
    j = (lambda: rnd.uniform(-JITTER, JITTER)) if rnd else (lambda: 0.0)
    parts, blobs = [], []
    k = V_THICK
    for s in strokes:
        pts = [(x + j(), y + j()) for x, y in s]
        if rnd and len(pts) == 2 and math.dist(*pts) > 3:  # bow long straight strokes
            (x0, y0), (x1, y1) = pts
            d = math.dist(pts[0], pts[1]); b = rnd.uniform(-BOW, BOW)
            mx, my = (x0 + x1) / 2 - (y1 - y0) / d * b, (y0 + y1) / 2 + (x1 - x0) / d * b
            pts = [pts[0], (mx, my), pts[1]]
        fu = [(x * UNIT * G.XSCALE + G.LSB, y * UNIT) for x, y in pts]
        if len(fu) == 1:
            x, y = fu[0]
            fu = [(x - weight * 0.25, y), (x + weight * 0.25, y)]
        # draw in a space squeezed in x so verticals come out k times thicker after unsqueezing
        sq = LineString([(x / k, y) for x, y in fu])
        parts.append(scale(sq.buffer(weight / 2, quad_segs=8), xfact=k, yfact=1, origin=(0, 0)))
        ends = [fu[0], fu[-1]] + [p for i, p in enumerate(fu[1:-1], 1)
                                  if _turn(fu[i - 1], p, fu[i + 1]) > 70]
        for x, y in ends:
            r = weight * BLOB * (rnd.uniform(0.85, 1.15) if rnd else 1)
            blobs.append(scale(Point(x / k, y).buffer(r, quad_segs=8), xfact=k, yfact=1, origin=(0, 0)))
    g = unary_union(parts + blobs)
    if rnd:
        cx = (g.bounds[0] + g.bounds[2]) / 2
        g = scale(g, 1 + rnd.uniform(-SIZE_JIT, SIZE_JIT), 1 + rnd.uniform(-SIZE_JIT, SIZE_JIT), origin=(cx, 0))
        g = rotate(g, rnd.uniform(-TILT, TILT), origin=(cx, 0))
        g = translate(g, 0, rnd.uniform(-BASE_JIT, BASE_JIT) * CAP)
    return g


def _turn(a, b, c):
    a1 = math.atan2(b[1] - a[1], b[0] - a[0]); a2 = math.atan2(c[1] - b[1], c[0] - b[0])
    d = abs(math.degrees(a2 - a1)) % 360
    return min(d, 360 - d)


def layers(core):
    if core is None or core.is_empty:
        return {}
    rim = translate(core, RIM_DX).difference(core)
    shade = translate(core, SHADE_DX).difference(core)
    length, n = TRAIL
    trail = unary_union([translate(core, length * i / n) for i in range(1, n + 1)])
    trail = trail.difference(core.buffer(2)).difference(rim)
    return {"trail": (trail, 2), "shade": (shade, 2), "rim": (rim, 1)}


def main(outdir, stem):
    FAMILY, emboss, hand = STYLES[stem]
    nvar = VARIANTS if hand else 0
    order = [".notdef", "space"] + [glyph_name(c) for c in G.GLYPHS if c != " "]
    cmap = {32: "space"}
    for c in G.GLYPHS:
        if c != " ":
            cmap[ord(c)] = glyph_name(c)
    for alias, target in G.ALIASES.items():
        cmap[ord(alias)] = glyph_name(target)

    notdef = [[(0, 0), (G.ADVANCE - 2, 0), (G.ADVANCE - 2, 6), (0, 6), (0, 0)]]
    geoms = {".notdef": outline(notdef, WEIGHT), "space": None}
    variants = {}
    for c, strokes in G.GLYPHS.items():
        if c != " ":
            n = glyph_name(c)
            if not hand:
                geoms[n] = outline(strokes, WEIGHT)
                continue
            geoms[n] = hand_outline(strokes, WEIGHT, 0 if c in G.ZERO_ADVANCE else 11)
            variants[n] = []
            for v in range(1, VARIANTS + 1):
                vn = f"{n}.v{v}"
                geoms[vn] = hand_outline(strokes, WEIGHT, 0 if c in G.ZERO_ADVANCE else v)
                variants[n].append(vn)
    order += [vn for vs in variants.values() for vn in vs]

    colr, extra = {}, []
    for n in list(order[2:]) if emboss else []:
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
        "uniqueFontIdentifier": f"{stem}-Regular-{VERSION}",
        "fullName": f"{FAMILY} Regular", "psName": f"{stem}-Regular",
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
    if emboss:
        fb.font["COLR"] = buildCOLR(colr)
    bases = list(variants)
    cls = {0: bases, **{i: [variants[b][i - 1] for b in bases] for i in range(1, VARIANTS + 1)}}
    fea = "".join(f"@c{i} = [{' '.join(v)}];\n" for i, v in cls.items())
    fea += "lookup cyc {\n"
    for i in range(1, VARIANTS):
        fea += f"  sub @c{i} @c0' by @c{i + 1};\n"
    fea += "  sub @c0 @c0' by @c1;\n} cyc;\nfeature calt { lookup cyc; } calt;\n"
    if nvar:
        addOpenTypeFeaturesFromString(fb.font, fea)
    # 0 unused, 1 = pale overshoot rim, 2 = faint dark shade and trail
    if emboss:
        fb.font["CPAL"] = buildCPAL([[(0.07, 0.09, 0.09, 1.0), (1.0, 1.0, 0.98, 0.9), (0.15, 0.17, 0.17, 0.10)]])
    path = Path(outdir) / f"{stem}-Regular.ttf"
    fb.save(str(path))
    return path


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "fonts")
    out.mkdir(parents=True, exist_ok=True)
    for stem in STYLES:
        print(main(out, stem))
