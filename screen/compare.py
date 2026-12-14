import sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
font, out = sys.argv[1], sys.argv[2]
src = Image.open("frames/r1_548.png").convert("L")
box = (40, 80, 700, 540)
c = ImageOps.autocontrast(src.crop(box), cutoff=1).resize((round((box[2]-box[0])*2/1.125), (box[3]-box[1])*2), Image.LANCZOS)
lines = ["10  TOMATO SOUP", "11  PAPER TOWELS", "12  NOODLES (ELBOW KIND)", "13  BEANS", "14  SCOTCH TAPE",
         "15  CHAPSTICK", "16  MILK", "17  FILM", "18  BROOM", "19  CARROTS"]
lh = c.height / len(lines)
f = ImageFont.truetype(font, int(lh * 0.62), layout_engine=ImageFont.Layout.RAQM)
r = Image.new("RGB", c.size, (200, 208, 205)); d = ImageDraw.Draw(r)
for i, l in enumerate(lines):
    d.text((40, i * lh + lh * 0.1), l, font=f, fill=(20, 24, 24), embedded_color=True)
o = Image.new("RGB", (c.width, c.height * 2 + 12), "white")
o.paste(c.convert("RGB"), (0, 0)); o.paste(r, (0, c.height + 12)); o.save(out)
