"""Build "NLS 1968 Screen": glyphs traced from the demo film itself.

For every character with enough clean samples (selected.json from select_crops.py) the font
gets the median of all samples as its main glyph plus up to 3 real single samples as
alternates; a contextual-alternates feature (calt) cycles through them so neighbouring letters
differ the way they did on the screen (weight, sitting high or low, ragged edges). Characters
seen too rarely are drawn from the stroke design (../glyphs.py), blurred like the screen, and
traced the same way, so the whole set has one look.

Two colour layers (COLR/CPAL) give the screen's glow: a soft wide halo traced at a low ink
level, and the core traced at a high level. Apps without colour-font support show the core.

Usage: python build_screen.py cropsdir outdir   (needs potrace on PATH)
"""
import json
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

import numpy as np
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.svgLib.path import parse_path
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import glyphs as G  # noqa: E402

UPM, CAP_UNITS = 1000, 600
# DVD frames are 720x480 shown at 4:3, and were extracted at 1440x960 (3:2): pixels are
# 1.125 too wide. Undo that so letters have the proportions the audience saw.
ASPECT = 1 / 1.125
ADV = 470  # replaced in main() by the measured character pitch
PX_CAP = 80                  # samples are resampled so cap height is this many pixels
CELL_W, CELL_H = 140, 200    # working canvas; baseline at y=150 from top, centre at x=70
BASE_Y, MID_X = 150, 70
CORE = 0.55                # ink level traced for the core (after sharpening)
SHARPEN = 1.5
GLOW = (0.22,)    # stepped ink levels for the soft glow layers (outermost first)
# Video "emboss" measured on frames t543/t1530/t1605 (cap ~ 28 px there): a bright overshoot rim
# just right of each stroke, a faint dark pre-shoot left of it, and a pale trailing streak along
# the scan lines. In canvas pixels (PX_CAP = 80).
RIM_DX, RIM_LEVEL = 7, 0.18          # light copy shifted right, minus the ink itself
SHADOW_DX, SHADOW_LEVEL = -3, 0.35   # dark copy shifted left, minus the ink itself
STREAK_DECAY, STREAK_LEVEL = 0.97, 0.12
MIN_SAMPLES = 2
VARIANTS = 3
FAMILY = "NLS 1968 Screen"


def load(rec, root):
    """Sample as ink 0..1 on the working canvas, cap height PX_CAP, baseline/centre aligned."""
    im = Image.open(root / rec["file"]).convert("L")
    s = PX_CAP / rec["cap"]
    im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    canvas = Image.new("L", (CELL_W, CELL_H), 255)
    canvas.paste(im, (round(MID_X - rec["cx"] * s), round(BASE_Y - rec["base"] * s)))
    ink = 1 - np.asarray(canvas, float) / 255
    ink = ink / max(ink.max(), 1e-6)
    # undo some of the video blur: unsharp mask so the traced edge sits on the stroke, not the haze
    ink = np.clip(ink + SHARPEN * (ink - ndimage.gaussian_filter(ink, 4)), 0, 1)
    return ink


def from_strokes(ch, seed):
    """Stroke design drawn the way the screen showed it: thick beam, bloom, a little wobble."""
    rng = np.random.default_rng(seed)
    k = PX_CAP / CAP_UNITS * G.UNIT
    big = 4
    im = Image.new("L", (CELL_W * big, CELL_H * big), 0)
    d = ImageDraw.Draw(im)
    w = int(0.13 * PX_CAP * big)
    dx, dy = rng.normal(0, 0.6, 2) if seed else (0, 0)
    for stroke in G.GLYPHS[ch]:
        pts = [((MID_X + (x - 2) * k * G.XSCALE / ASPECT + dx) * big, (BASE_Y - y * k + dy) * big) for x, y in stroke]
        if len(pts) == 1:
            pts = pts * 2
        d.line(pts, fill=255, width=w, joint="curve")
        for p in (pts[0], pts[-1]):
            d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=255)
    im = im.resize((CELL_W, CELL_H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(2.2))
    ink = np.asarray(im, float) / 255
    return ink / max(ink.max(), 1e-6)


def trace(ink, level):
    """Potrace the region ink >= level; return SVG path strings in canvas pixels (y down)."""
    up = 4
    big = ndimage.zoom(ink, up, order=3) >= level
    with tempfile.TemporaryDirectory() as td:
        pbm = Path(td) / "g.pbm"
        Image.fromarray(((~big) * 255).astype(np.uint8)).convert("1").save(pbm)
        svg = subprocess.run(["potrace", "-s", "-o", "-", "--flat", "-t", "8", "-a", "1.1", str(pbm)],
                             capture_output=True, text=True, check=True).stdout
    # potrace writes a group transform: translate(0,H) scale(0.1,-0.1) on the path coordinates
    import re
    paths = re.findall(r' d="([^"]+)"', svg)
    return paths, up


def draw_paths(pen, paths, up):
    """Potrace path units (0.1 px of the zoomed bitmap, y up from bottom) -> font units."""
    s = CAP_UNITS / PX_CAP / up / 10
    sx = s * ASPECT
    height_px = CELL_H * up
    # x: canvas px -> font units, centre MID_X at ADV/2; y: from bitmap bottom -> baseline 0
    t = (sx, 0, 0, s, ADV / 2 - MID_X * CAP_UNITS / PX_CAP * ASPECT,
         -(height_px - BASE_Y * up) * 10 * s)
    tp = TransformPen(pen, t)
    for d in paths:
        parse_path(d, tp)


def glyph_from(paths, up):
    pen = TTGlyphPen(None)
    draw_paths(Cu2QuPen(pen, max_err=2, reverse_direction=True), paths, up)
    return pen.glyph()


def main(root, outdir):
    global ADV
    root, outdir = Path(root), Path(outdir)
    index = json.load(open(root / "index.json"))
    ADV = round(CAP_UNITS * float(np.median([r["pitch"] / r["cap"] for r in index])) * ASPECT)
    sel = json.load(open(root / "selected.json"))
    names = {c: (G.NAMES.get(c) or "uni%04X" % ord(c)) for c in G.GLYPHS if c != " "}
    inks = {}       # glyph name -> ink canvas
    variants = defaultdict(list)
    source = {}
    for ch, name in names.items():
        recs = sel.get(ch, [])
        if len(recs) >= MIN_SAMPLES + (0 if ch.isalnum() else 1):  # punctuation is easy to mislabel
            arr = [load(r, root) for r in recs]
            inks[name] = np.median(np.stack(arr), 0)
            inks[name] /= max(inks[name].max(), 1e-6)
            for i in range(VARIANTS):
                a = arr[i % len(arr)]  # fewer samples than variants: reuse them in turn
                variants[name].append(f"{name}.v{i + 1}")
                inks[f"{name}.v{i + 1}"] = a
            source[ch] = f"film ({len(recs)} samples)"
        else:
            inks[name] = from_strokes(ch, 0)
            for i in range(VARIANTS):
                variants[name].append(f"{name}.v{i + 1}")
                inks[f"{name}.v{i + 1}"] = from_strokes(ch, i + 1)
            source[ch] = "stroke design, screen-rendered"

    order = [".notdef", "space"]
    for name in names.values():
        order += [name] + variants[name]
    layer_names = []
    glyf, colr = {}, {}
    glyf[".notdef"] = TTGlyphPen(None).glyph()
    glyf["space"] = TTGlyphPen(None).glyph()
    for g in order[2:]:
        glyf[g] = glyph_from(*trace(inks[g], CORE))
        soft = ndimage.gaussian_filter(inks[g], 2.5)
        colr[g] = []
        ink = inks[g]
        core = ndimage.gaussian_filter(ink, 1.0)
        streak = np.zeros_like(ink)
        run = np.zeros(ink.shape[0])
        for x in range(ink.shape[1]):
            run = np.maximum(run * STREAK_DECAY, ndimage.gaussian_filter1d(ink[:, x], 3))
            streak[:, x] = run
        streak = np.clip(streak - core * 2, 0, 1)
        rim = np.clip(np.roll(core, RIM_DX, axis=1) - core * 1.5, 0, 1)
        shadow = np.clip(np.roll(core, SHADOW_DX, axis=1) - core * 1.5, 0, 1)
        for n, img, lv, pal in ((f"{g}.streak", streak, STREAK_LEVEL, 3),
                                (f"{g}.shadow", shadow, SHADOW_LEVEL, 3),
                                (f"{g}.rim", rim, RIM_LEVEL, 2)):
            glyf[n] = glyph_from(*trace(img, lv))
            layer_names.append(n)
            colr[g].append((n, pal))
        for i, lv in enumerate(GLOW):
            n = f"{g}.glow{i}"
            glyf[n] = glyph_from(*trace(soft, lv))
            layer_names.append(n)
            colr[g].append((n, 1))
        colr[g].append((g, 0xFFFF))  # core in the text colour
    order += layer_names

    zero = {names[c] for c in G.ZERO_ADVANCE}
    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(order)
    cmap = {32: "space"}
    for c, n in names.items():
        cmap[ord(c)] = n
    for a, t in G.ALIASES.items():
        cmap[ord(a)] = names[t]
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyf)
    metrics = {}
    for g in order:
        base = g.split(".")[0] if not g.startswith(".") else g
        adv = 0 if base in zero else ADV
        metrics[g] = (adv, glyf[g].xMin if hasattr(glyf[g], "xMin") and glyf[g].numberOfContours else 0)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=800, descent=-300)
    fb.setupNameTable({"familyName": FAMILY, "styleName": "Regular",
                       "uniqueFontIdentifier": "NLS1968Screen-Regular-0.2",
                       "fullName": f"{FAMILY} Regular", "psName": "NLS1968Screen-Regular",
                       "version": "Version 0.2",
                       "copyright": "Traced from the SRI ARC 1968 NLS demonstration film. OFL-1.1.",
                       "licenseDescription": "SIL Open Font License 1.1"})
    fb.setupOS2(sTypoAscender=800, sTypoDescender=-300, usWinAscent=900, usWinDescent=350,
                sCapHeight=CAP_UNITS, sxHeight=CAP_UNITS)
    fb.setupPost(isFixedPitch=1)
    fb.setupHead(unitsPerEm=UPM, fontRevision=0.2)
    fb.font["COLR"] = buildCOLR(colr)
    # palette: 1 = glow, a faint mid grey that reads on light and dark grounds
    fb.font["CPAL"] = buildCPAL([[(0.07, 0.09, 0.09, 1.0), (0.45, 0.5, 0.48, 0.2),
                                     (1.0, 1.0, 0.98, 0.95),     # 2 = overshoot rim
                                     (0.2, 0.22, 0.22, 0.10)]])  # 3 = shadow and streak

    # calt: cycle base -> v1 -> v2 -> v3 -> base along a run of letters
    bases = list(names.values())
    cls = {0: bases, **{i: [variants[b][i - 1] for b in bases] for i in range(1, VARIANTS + 1)}}
    fea = "".join(f"@c{i} = [{' '.join(v)}];\n" for i, v in cls.items())
    fea += "lookup cyc {\n"
    for i in range(1, VARIANTS):
        fea += f"  sub @c{i} @c0' by @c{i + 1};\n"
    fea += f"  sub @c0 @c0' by @c1;\n}} cyc;\nfeature calt {{ lookup cyc; }} calt;\n"
    addOpenTypeFeaturesFromString(fb.font, fea)

    outdir.mkdir(parents=True, exist_ok=True)
    path = outdir / "NLS1968Screen-Regular.ttf"
    fb.save(str(path))
    json.dump(source, open(outdir / "screen-sources.json", "w"), indent=1, ensure_ascii=False)
    print(path, sum(1 for v in source.values() if v.startswith("film")), "glyphs from film")


if __name__ == "__main__":
    main(*sys.argv[1:3])
