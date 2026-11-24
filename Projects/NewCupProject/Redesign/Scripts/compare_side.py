"""Cup_v3 side render beside NewCupSide.jpeg at the same scale (system python).

Scale: jug body depth front-to-back (776 px in the photo) = cup OD 82 mm.
Render: ortho 150 mm over 1200 px (8 px/mm), view from +X (front -Y on the
left, like the photo), target z = H/2 -> bed at y 1098, axis at x 600.
Photo: bed y 1235, body front edge x 0 (cropped there), back x 775.
"""
import sys
from PIL import Image, ImageDraw

render, photo, out = sys.argv[1:4]
PX_MM, BED_Y, CX = 8.0, 1098, 600
JUG_D, JUG_BED, JUG_FRONT = 776.0, 1235.0, 0.0
k = 82.0 * PX_MM / JUG_D

r = Image.open(render).convert("RGB")
p = Image.open(photo).convert("RGB")
p = p.resize((round(p.width * k), round(p.height * k)), Image.LANCZOS)
pw = 900
canvas = Image.new("RGB", (pw * 2, r.height), "white")
# jug front edge on the cup's front edge (axis - 41 mm)
canvas.paste(p, (round(pw / 2 - 41 * PX_MM - JUG_FRONT * k), round(BED_Y - JUG_BED * k)))
canvas.paste(r.crop((CX - pw // 2, 0, CX + pw // 2, r.height)), (pw, 0))
d = ImageDraw.Draw(canvas)
for z, txt, col in ((0, "bed", (200, 0, 0)), (15.5, "socket z15.5", (0, 140, 0)),
                    (22.5, "cavity floor z22.5", (0, 90, 220)), (40.0, "recess top z40", (200, 0, 0))):
    y = BED_Y - z * PX_MM
    d.line([(0, y), (canvas.width, y)], fill=col, width=2)
    d.text((pw + 8, y - 14), txt, fill=col)
d.text((10, 10), "NewCupSide.jpeg (scaled: body depth 776 px = 82 mm)", fill=(0, 0, 0))
d.text((pw + 10, 10), "Cup_v3 side from +X (front on the left)", fill=(0, 0, 0))
canvas.save(out)
