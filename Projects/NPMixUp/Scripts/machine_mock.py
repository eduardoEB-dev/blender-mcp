"""2D placement mockup (system Python) from machine_lay_*.png: machine BEHIND the elf (cut by boy + girl union + GAP) and the ribbon, cog stand-in from the reference picture, 4 mm navy border. World x 20..240, z -5..215.
opts: tag, K (world mm per source mm), cx = world x of the source centre, z0 = world z of the source bottom, cog (x, z, width mm), ex = elf shift in x (- = left)."""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt as edt, binary_fill_holes
P = 8; X0, Z1, N = 20, 215, 1760; GAP = .5; OUT = "Renders/2026-12-09_machine/"
L = {n: Image.open(f"Work/machine_lay_{n}.png").convert("RGBA") for n in ("front", "boy", "girl", "src")}
A = lambda i: np.array(i)[:, :, 3] > 100
f = np.array(L["front"]); f[:, :int((34 - X0) * P)] = 0; L["front"] = Image.fromarray(f); fr = A(L["front"]); below = np.cumsum(fr, 0) > 0
s = np.array(L["src"]).astype(float); s[:, :, :3] = np.clip(s[:, :, :3] * 1.25, 0, 255); L["src"] = Image.fromarray(s.astype("u1")); cog = Image.open("Images/Golden Bronze Gear Cog.png").convert("RGBA"); cog = cog.crop(cog.getbbox())
def put(img, w_mm, cx, cz):
    w = int(w_mm * P); im = img.resize((w, int(img.height * w / img.width)), Image.LANCZOS); c = Image.new("RGBA", (N, N)); c.paste(im, (int((cx - X0) * P - im.width / 2), int((Z1 - cz) * P - im.height / 2))); return c
F = ImageFont.truetype("arial.ttf", 44)
def comp(o, who):
    tag, K, cx, z0, cg, ex = o; E = {}
    for q in ("boy", "girl"): E[q] = Image.new("RGBA", (N, N)); E[q].paste(L[q], (int(ex * P), 0))
    for q in E: t_ = np.array(E[q]); t_[below] = 0; E[q] = Image.fromarray(t_)
    far = edt(~(A(E["boy"]) | A(E["girl"]))) / P; m = np.array(put(L["src"], 160 * K, cx, z0 + 75 * K)); m[(far < GAP) | below] = 0
    c = np.array(put(cog, cg[2], cg[0], cg[1])); ma = m[:, :, 3] > 100; c[(edt(~ma) / P < .6) | (far < GAP) | below] = 0
    elf = E[who]; al = ma | (c[:, :, 3] > 100) | A(elf) | fr; bk = binary_fill_holes(edt(~al) / P <= 4); base = np.zeros((N, N), bool); bk[int((Z1 - 24) * P):] = 0
    v = Image.new("RGBA", (N, N), "white"); a = np.array(v); a[bk] = (22, 38, 84, 255); v = Image.fromarray(a)
    for l in (Image.fromarray(c), Image.fromarray(m), elf, L["front"]): v.alpha_composite(l)
    xs = np.where(bk.any(0))[0]; zs = np.where(bk.any(1))[0]; mx = np.where(ma.any(0))[0]; t = f"{tag}: total {(xs[-1] - xs[0]) / P:.0f} wide, top z {Z1 - zs[0] / P:.0f}"
    if who == "boy": print(t, "| machine visible x %.0f..%.0f" % (mx[0] / P + X0, mx[-1] / P + X0), "| visible %.0f%%" % (100 * ma.sum() / (A(put(L["src"], 160 * K, cx, z0 + 75 * K)) & ~below).sum()))
    ImageDraw.Draw(v).text((20, 14), t, fill="black", font=F); return v.convert("RGB")
def sheet(opts, name):
    S = Image.new("RGB", (900 * len(opts), 1800), "white")
    for i, o in enumerate(opts):
        for j, w in enumerate(("boy", "girl")): S.paste(comp(o, w).resize((900, 900), Image.LANCZOS), (900 * i, 900 * j))
    S.save(OUT + name)
if __name__ == "__main__":
    C = (184, 86, 66)                                                      # cog like the NB picture
    sheet([("1 = now", .776, 146.2, 81.6, C, 0), ("2 = elf -8", .776, 146.2, 81.6, C, -8), ("3 = elf -8, machine -5", .776, 141.2, 81.6, C, -8)], "mock_2.png")
