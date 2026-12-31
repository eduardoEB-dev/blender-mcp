"""Front (= top on the plate) colour: base | candidate | changes in magenta (only above the pocket). python -I Scripts/s55_frontdiff.py <out.png> <pocket> <base_top.npz> <base.3mf> <cand_top.npz> <cand.3mf> ..."""
import sys, json, zipfile, numpy as np
from PIL import Image, ImageDraw
def load(n, f):
    q = np.load(n); c = json.loads(zipfile.ZipFile(f).read("Metadata/project_settings.config"))["filament_colour"]; P = np.array([(40, 40, 40)] + [tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in c], np.uint8)
    return q["z"], P[q["t"]], q["t"] > 0
a = sys.argv[1:]; out, pk = a[0], float(a[1]); z0, im0, m0 = load(a[2], a[3]); rows = []
for n, f in zip(a[4::2], a[5::2]):
    z, im, m = load(n, f); d = m0 & m & (abs(im0.astype(int) - im).sum(2) > 30) & (z0 > pk + .01); g = (im0.mean(2) * .35 + 100).astype(np.uint8); dm = np.stack([g] * 3, 2); dm[d] = (255, 0, 255)
    rows.append((n.split("/")[-1][:-8], np.concatenate([im0, np.full((im0.shape[0], 8, 3), 255, np.uint8), im, np.full((im0.shape[0], 8, 3), 255, np.uint8), dm], 1)))
H = rows[0][1].shape[0]; S = Image.new("RGB", (rows[0][1].shape[1], len(rows) * (H + 24)), (255, 255, 255)); dr = ImageDraw.Draw(S)
for i, (t, r) in enumerate(rows): S.paste(Image.fromarray(r), (0, i * (H + 24) + 24)); dr.text((4, i * (H + 24) + 6), f"OLD  |  {t}  |  front colour changed (magenta)", fill=(0, 0, 0))
S.save(out); print(out)
