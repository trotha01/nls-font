import sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
font, out = sys.argv[1], sys.argv[2]
src = Image.open("fr2/t1605.png").convert("L")
box = (280, 680, 1210, 900)
c = ImageOps.autocontrast(src.crop(box), cutoff=1).resize((round((box[2]-box[0])*2/1.125), (box[3]-box[1])*2), Image.LANCZOS)
lines = ["BOOTSTRAPPING: THE SPECIFIC EXPERIMENTAL", "SYSTEM (BEING BUILT, TRIED, AND EVOLVED)",
         "IS FOR THE REAL-LIFE USE OF THE", "SYSTEM-DEVELOPMENT TEAM DOING THE", "EXPLORATION WORK."]
lh = c.height / len(lines)
f = ImageFont.truetype(font, int(lh * 0.95), layout_engine=ImageFont.Layout.RAQM)
r = Image.new("RGB", c.size, (200, 208, 205)); d = ImageDraw.Draw(r)
for i, l in enumerate(lines):
    d.text((40, i * lh + lh * 0.1), l, font=f, fill=(20, 24, 24), embedded_color=True)
o = Image.new("RGB", (c.width, c.height * 2 + 12), "white")
o.paste(c.convert("RGB"), (0, 0)); o.paste(r, (0, c.height + 12)); o.save(out)
