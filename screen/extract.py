"""Cut every character out of demo frames, using a transcription of each frame.

Input: frames.json = [{"png": "t1605.png", "lines": [[y, "TEXT OF LINE", "chars to drop"], ...]}, ...]
y is the line centre at the left of the 1440-wide frame. The display is monospaced, so each
character sits in a slot: slot centres run evenly from the first to the last character of the
line. Dropped chars (under an overbar or the cursor) keep their slot but are not saved.
Each crop is cut around its slot centre and the line's fitted baseline, so the real jitter of
the screen (characters off the line, uneven weight) stays in the crop.

Output: <outdir>/uXXXX/<frame>_<line>_<i>.png (ink dark on white) and <outdir>/index.json.
Usage: python extract.py frames.json framedir outdir
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

SCALE = 4      # crops are upsampled this much before tracing
THRESH = 0.3   # ink threshold for finding characters (ink is 0..1)


def ink_map(gray):
    """Ink in 0..1 (dark text on light ground), with the slow background removed."""
    g = gray.astype(float)
    bg = ndimage.median_filter(g, size=41)
    ink = np.clip(bg - g, 0, None)
    ink[:, :24] = ink[:, -24:] = 0      # dark film-gate edges
    ink[-36:] = 0
    # contrast falls off across the screen, so normalise by the local peak ink
    peak = ndimage.gaussian_filter(ndimage.maximum_filter(ink, size=71), 15)
    return np.clip(ink / np.maximum(peak, 8.0), 0, 1)


def blobs(ink, y0, y1):
    lab, _ = ndimage.label(ink[y0:y1] > THRESH)
    out = []
    for i, b in enumerate(ndimage.find_objects(lab)):
        if (lab[b] == i + 1).sum() < 5:
            continue
        out.append({"x0": b[1].start, "x1": b[1].stop, "y0": b[0].start + y0, "y1": b[0].stop + y0})
    for o in out:
        o["cx"], o["cy"] = (o["x0"] + o["x1"]) / 2, (o["y0"] + o["y1"]) / 2
    return out


def line_blobs(ink, yc):
    """Blobs of one text line: pick near yc, then refit along the line's tilt."""
    cand = [b for b in blobs(ink, max(0, yc - 30), yc + 30) if abs(b["cy"] - yc) < 14]
    if len(cand) < 3:
        return [], None
    k, m = np.polyfit([b["cx"] for b in cand], [b["cy"] for b in cand], 1)
    allb = blobs(ink, max(0, yc - 40), yc + 60)
    near = [b for b in allb if abs(b["cy"] - (k * b["cx"] + m)) < 11]
    return near, (k, m)


def fit_gaps(text, bl, first, last):
    """A '|' in the transcription is a gap of unknown width (columns in a list);
    try 1-6 spaces for each and keep the spacing whose slots best land on ink."""
    best = None
    parts = text.split("|")
    for n in range(1, 7):
        t = (" " * n).join(parts)
        pitch = (last - first) / (len(t) - 1)
        hits = sum(1 for i, ch in enumerate(t) if ch != " " and
                   any(abs(b["cx"] - (first + i * pitch)) < 0.35 * pitch for b in bl))
        if best is None or hits > best[0]:
            best = (hits, t, pitch)
        if len(parts) == 1:
            break
    return best[1], best[2]


def main(spec, framedir, outdir):
    outdir = Path(outdir)
    index = []
    for fr in json.load(open(spec)):
        gray = np.asarray(Image.open(Path(framedir) / fr["png"]).convert("L"))
        ink = ink_map(gray)
        for li, (yc, text, drop) in enumerate(fr["lines"]):
            bl, fit = line_blobs(ink, yc)
            if not bl:
                print(f"{fr['png']} line {li}: nothing near y={yc}")
                continue
            heights = sorted(b["y1"] - b["y0"] for b in bl)
            cap = heights[len(heights) * 3 // 4]
            # ignore specks: slot ends come from blobs of real character size
            big = [b for b in bl if b["y1"] - b["y0"] > 0.5 * cap or b["x1"] - b["x0"] > 0.5 * cap]
            bl = [b for b in bl if (b["y1"] - b["y0"]) * (b["x1"] - b["x0"]) > 6]
            first, last = min(b["cx"] for b in big), max(b["cx"] for b in big)
            text, pitch = fit_gaps(text, bl, first, last)
            if not 0.75 * cap < pitch < 1.6 * cap:
                print(f"{fr['png']} line {li}: pitch {pitch:.1f} vs cap {cap}; check transcription")
                continue
            # baseline: bottoms of letters without descenders, as a line along the tilt
            k = fit[0]
            bottoms = [b["y1"] - k * b["cx"] for b in bl if b["y1"] - b["y0"] > 0.8 * cap]
            m = float(np.median(bottoms))
            for i, ch in enumerate(text):
                if ch == " " or ch in drop:
                    continue
                sx = first + i * pitch
                mine = [b for b in bl if abs(b["cx"] - sx) < 0.45 * pitch]
                if not mine:
                    print(f"{fr['png']} line {li}: no ink for {ch!r} at slot {i}")
                    continue
                # centre on the character's own ink; keep only that ink (no neighbours)
                gx0, gx1 = min(b["x0"] for b in mine), max(b["x1"] for b in mine)
                gy0, gy1 = min(b["y0"] for b in mine), max(b["y1"] for b in mine)
                sx = (gx0 + gx1) / 2
                base = k * sx + m
                x0, x1 = int(round(sx - 0.75 * pitch)), int(round(sx + 0.75 * pitch))
                ya, yb = int(round(base - 1.7 * cap)), int(round(base + 0.7 * cap))
                own = np.zeros_like(ink)
                own[gy0 - 2:gy1 + 2, gx0 - 2:gx1 + 2] = 1
                own = ndimage.gaussian_filter(own, 1.0)
                crop = np.clip(ink[ya:yb, x0:x1] * own[ya:yb, x0:x1], 0, 1)
                img = Image.fromarray((255 - crop * 255).astype(np.uint8))
                img = img.resize((img.width * SCALE, img.height * SCALE), Image.LANCZOS)
                d = outdir / ("u%04X" % ord(ch))
                d.mkdir(parents=True, exist_ok=True)
                name = f"{Path(fr['png']).stem}_{li}_{i}.png"
                img.save(d / name)
                index.append({"char": ch, "file": f"{d.name}/{name}", "cap": cap * SCALE,
                              "pitch": pitch * SCALE, "base": (base - ya) * SCALE,
                              "cx": (sx - x0) * SCALE, "frame": fr["png"]})
    json.dump(index, open(outdir / "index.json", "w"), indent=0)
    print(len(index), "crops,", len({i["char"] for i in index}), "distinct characters")


if __name__ == "__main__":
    main(*sys.argv[1:4])
