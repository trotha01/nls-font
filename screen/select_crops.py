"""Pick the trustworthy crops of each character and make a contact sheet to check them.

Crops of one character are compared with their pixel median; crops that disagree (a slot that
landed on the wrong letter, a cursor mark) are dropped. Writes <crops>/selected.json and
<crops>/sheet.png (one row per character: median first, then kept crops, rejected ones faded).
Usage: python select_crops.py cropsdir
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

H, W = 96, 64      # common size crops are brought to (cap height ~40 px)
MIN_CORR = 0.78  # second pass, against the median of the first-pass survivors


def norm(rec, root):
    """Crop resampled so cap height is 40 px and slot centre / baseline land at fixed spots."""
    im = Image.open(root / rec["file"]).convert("L")
    s = 40.0 / rec["cap"]
    im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    out = Image.new("L", (W, H), 255)
    out.paste(im, (round(W / 2 - rec["cx"] * s), round(68 - rec["base"] * s)))
    return 1 - np.asarray(out, float) / 255


def corrs_one(a, ref):
    return float(np.corrcoef(a.ravel(), ref.ravel())[0, 1]) if a.std() > 0 else 0


def main(root):
    root = Path(root)
    recs = json.load(open(root / "index.json"))
    by = defaultdict(list)
    for r in recs:
        by[r["char"]].append(r)
    # pass 1: robust median per character
    meds = {}
    for ch in by:
        arr = np.stack([norm(r, root) for r in by[ch]])
        def cc(a, ref):
            return float(np.corrcoef(a.ravel(), ref.ravel())[0, 1]) if a.std() > 0 else 0
        m0 = np.median(arr, 0)
        good = [a for a in arr if cc(a, m0) >= 0.6] or list(arr)
        meds[ch] = np.median(np.stack(good), 0)
    sel, rows = {}, []
    for ch in sorted(by):
        arr = np.stack([norm(r, root) for r in by[ch]])
        def corrs(ref):
            return [float(np.corrcoef(a.ravel(), ref.ravel())[0, 1]) if a.std() > 0 else 0 for a in arr]
        med = meds[ch]
        corr = corrs(med)
        # a crop must look more like its own character than like any other
        # (only characters with several samples have a trustworthy median to compare with)
        rivals = [m for c2, m in meds.items() if c2 != ch and len(by[c2]) >= 3]
        for j, a in enumerate(arr):
            if rivals and max(corrs_one(a, m) for m in rivals) >= corr[j]:
                corr[j] = -1
        keep = [r | {"corr": c} for r, c in zip(by[ch], corr) if c >= MIN_CORR]
        sel[ch] = sorted(keep, key=lambda r: -r["corr"])
        tiles = [med] + [a if c >= MIN_CORR else a * 0.25 for a, c in zip(arr, corr)]
        rows.append(tiles[:20])
    json.dump(sel, open(root / "selected.json", "w"), indent=0)
    sheet = np.zeros((H * len(rows), W * 20))
    for i, row in enumerate(rows):
        for j, t in enumerate(row):
            sheet[i * H:(i + 1) * H, j * W:(j + 1) * W] = t
    Image.fromarray((255 - sheet * 255).clip(0, 255).astype(np.uint8)).save(root / "sheet.png")
    print({ch: len(v) for ch, v in sel.items()})


if __name__ == "__main__":
    main(sys.argv[1])
