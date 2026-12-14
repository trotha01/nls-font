"""Build the NLS 1968 monoline fonts (TTF + OTF) from stroke definitions in glyphs.py.

Each glyph is a list of strokes on a small grid (see glyphs.py). Strokes are
offset to a round-capped monoline outline with shapely, then written with fontTools.

Usage: python build.py [outdir]
"""
import sys
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.tables.O_S_2f_2 import Panose
from shapely.geometry import LineString
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

import glyphs as G

UPM = 1000
UNIT = G.UNIT  # font units per grid step
ADVANCE = round(G.ADVANCE * UNIT * G.XSCALE)
FAMILY = "NLS 1968"
VERSION = "0.1"


def outline(strokes, weight):
    """Union of round-capped buffered strokes, as a shapely (Multi)Polygon in font units."""
    parts = []
    for s in strokes:
        pts = [(x * UNIT * G.XSCALE + G.LSB, y * UNIT) for x, y in s]
        if len(pts) == 1:  # a dot: the CRT dots read as small squares, so give them some length
            x, y = pts[0]
            pts = [(x - weight * 0.25, y), (x + weight * 0.25, y)]
        geom = LineString(pts)
        parts.append(geom.buffer(weight / 2, quad_segs=8, cap_style="round", join_style="round"))
    return unary_union(parts) if parts else None


def polygons(geom):
    if geom is None or geom.is_empty:
        return []
    return list(geom.geoms) if geom.geom_type == "MultiPolygon" else [geom]


def draw(pen, geom, clockwise_outer):
    """Draw polygons; TrueType wants clockwise outers, CFF counter-clockwise."""
    sign = -1.0 if clockwise_outer else 1.0
    for poly in polygons(geom):
        poly = orient(poly.simplify(1.0), sign=sign)
        for ring in [poly.exterior, *poly.interiors]:
            coords = [(round(x), round(y)) for x, y in ring.coords[:-1]]
            dedup = [p for i, p in enumerate(coords) if p != coords[i - 1]]
            if len(dedup) < 3:
                continue
            pen.moveTo(dedup[0])
            for p in dedup[1:]:
                pen.lineTo(p)
            pen.closePath()


def glyph_name(ch):
    return G.NAMES.get(ch) or ("uni%04X" % ord(ch))


def build(fmt, outdir, weight, style):
    order = [".notdef", "space"] + [glyph_name(c) for c in G.GLYPHS if c != " "]
    cmap = {32: "space"}
    for c in G.GLYPHS:
        if c != " ":
            cmap[ord(c)] = glyph_name(c)
    for alias, target in G.ALIASES.items():
        cmap[ord(alias)] = glyph_name(target)

    fb = FontBuilder(UPM, isTTF=(fmt == "ttf"))
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    metrics = {n: (ADVANCE, 0) for n in order}
    notdef = [[(0, 0), (G.ADVANCE - 2, 0), (G.ADVANCE - 2, 6), (0, 6), (0, 0)]]
    geoms = {".notdef": outline(notdef, weight), "space": None}
    for c, strokes in G.GLYPHS.items():
        if c != " ":
            geoms[glyph_name(c)] = outline(strokes, weight)

    if fmt == "ttf":
        out = {}
        for n in order:
            pen = TTGlyphPen(None)
            draw(pen, geoms[n], clockwise_outer=True)
            out[n] = pen.glyph()
        fb.setupGlyf(out)
    else:
        out = {}
        for n in order:
            pen = T2CharStringPen(ADVANCE, None)
            draw(pen, geoms[n], clockwise_outer=False)
            out[n] = pen.getCharString()
        fb.setupCFF(f"NLS1968-{style}", {"FullName": f"{FAMILY} {style}"}, out, {})

    for n in order:
        g = geoms[n]
        lsb = int(g.bounds[0]) if g is not None and not g.is_empty else 0
        zero = any(glyph_name(ch) == n for ch in G.ZERO_ADVANCE)
        metrics[n] = (0 if zero else ADVANCE, lsb)
    fb.setupHorizontalMetrics(metrics)
    asc, desc = 8 * UNIT, -3 * UNIT
    fb.setupHorizontalHeader(ascent=asc, descent=desc)
    fb.setupNameTable({
        "familyName": FAMILY,
        "styleName": style,
        "uniqueFontIdentifier": f"NLS1968-{style}-{VERSION}",
        "fullName": f"{FAMILY} {style}",
        "psName": f"NLS1968-{style}",
        "version": f"Version {VERSION}",
        "copyright": "Recreation of the SRI ARC NLS (1968) display character set. OFL-1.1.",
        "licenseDescription": "SIL Open Font License 1.1",
    })
    fb.setupOS2(sTypoAscender=asc, sTypoDescender=desc, usWinAscent=asc, usWinDescent=-desc,
                sxHeight=G.XHEIGHT * UNIT, sCapHeight=G.CAPHEIGHT * UNIT,
                usWeightClass=400 if style == "Regular" else 700,
                fsSelection=0x40 if style == "Regular" else 0x20)
    pan = Panose(); pan.bFamilyType, pan.bProportion = 2, 9
    fb.font["OS/2"].panose = pan
    fb.setupPost(isFixedPitch=1)
    fb.setupHead(unitsPerEm=UPM, fontRevision=float(VERSION), macStyle=0 if style == "Regular" else 1)
    path = Path(outdir) / f"NLS1968-{style}.{fmt}"
    fb.save(str(path))
    return path


if __name__ == "__main__":
    outdir = Path(sys.argv[1] if len(sys.argv) > 1 else "fonts")
    outdir.mkdir(parents=True, exist_ok=True)
    for style, weight in (("Regular", G.WEIGHT), ("Bold", G.WEIGHT * 1.6)):
        for fmt in ("ttf", "otf"):
            print(build(fmt, outdir, weight, style))
