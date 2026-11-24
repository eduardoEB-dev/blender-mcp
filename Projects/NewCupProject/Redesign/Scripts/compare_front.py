"""Cup_v3 front render beside NewCupFront.png at the same scale (system python).

Scale: jug body width at the recess (184 px in the photo) = cup OD 82 mm.
Render: ortho 150 mm over 1200 px (8 px/mm), target z = H/2 -> bed at y 1098.
Photo bed is below the crop: y 309, from the recess top (y 217.7) at the
side photo's height ratio (0.496 x OD = z 40.7).
"""
import sys
from PIL import Image, ImageDraw

render, photo, out = sys.argv[1:4]
PX_MM, BED_Y, CX = 8.0, 1098, 600
JUG_W, JUG_BED, JUG_CX = 184.0, 309.0, 106.5
k = 82.0 * PX_MM / JUG_W

r = Image.open(render).convert("RGB")
p = Image.open(photo).convert("RGB")
p = p.resize((round(p.width * k), round(p.height * k)), Image.LANCZOS)
pw = 900
canvas = Image.new("RGB", (pw * 2, r.height), "white")
canvas.paste(p, (round(pw / 2 - JUG_CX * k), round(BED_Y - JUG_BED * k)))
canvas.paste(r.crop((CX - pw // 2, 0, CX + pw // 2, r.height)), (pw, 0))
d = ImageDraw.Draw(canvas)
for z, txt, col in ((0, "bed", (200, 0, 0)), (15.5, "socket z15.5", (0, 140, 0)),
                    (40.0, "recess top z40", (200, 0, 0))):
    y = BED_Y - z * PX_MM
    d.line([(0, y), (canvas.width, y)], fill=col, width=2)
    d.text((pw + 8, y - 14), txt, fill=col)
d.text((10, 10), "NewCupFront.png (scaled: body 184 px = 82 mm)", fill=(0, 0, 0))
d.text((pw + 10, 10), "Cup_v3 front (Ø82)", fill=(0, 0, 0))
canvas.save(out)
