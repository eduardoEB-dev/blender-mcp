"""Flat colour image from the ORIGINAL elf art (shapes match the original exactly). System Python.
Hue-based classes (shading stays in its base colour); the original's dark outlines kept as thin Black (they split same-colour parts:
hands vs face); shading streaks / glints / specks merged into the colour around them -> SVG/Elf Girl/Images/Elf Girl Flat v2.png (+ side-by-side check).
Then trace with image_to_layers.py as usual.
Run: python -I G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/elf_flat_from_original.py"""
import numpy as np
from PIL import Image
from scipy import ndimage as nd
D = "G:/Blender/blender-mcp/Projects/NPMixUp/SVG/Elf Girl/Images"
SRC, OUT = D + "/Elf Girl GIMP.png", D + "/Elf Girl Flat v2.png"
PAL = {"Green": "#4F8213", "Red": "#ED171B", "HairBrown": "#A4511A", "Skin": "#F9C69D", "White": "#F9F4EF", "Black": "#18120F", "Gold": "#FFCA19"}
NAMES = list(PAL); K = {n: i + 1 for i, n in enumerate(NAMES)}            # 0 = background
UP = 2                                    # work at 2x for smoother edges
SMOOTH = 1.4                              # class-map blur (px at UP scale)
ISLAND = 600                              # merge blobs smaller than this (px at UP scale)
THIN = 5                                  # black parts thinner than ~2*THIN px (UP scale) = outline -> refilled

im = Image.open(SRC).convert("RGBA"); im = im.resize((im.width * UP, im.height * UP), Image.LANCZOS)
a = np.asarray(im).astype(float) / 255; rgb, al = a[..., :3], a[..., 3]
mx, mn = rgb.max(-1), rgb.min(-1); v = mx; s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]; d = np.maximum(mx - mn, 1e-6)
h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
lab = np.zeros(al.shape, np.uint8)
fg = al > 0.5
blk = fg & ((v < 0.12) | ((v < 0.30) & (s < 0.6)))            # near-black ink; dark but saturated crevices keep their hue colour
wht = fg & ~blk & (s < 0.2) & (v > 0.72)                      # cuff shading incl.; skin glints removed later (thin / small)
rest = fg & ~blk & ~wht
lab[rest & ((h < 12) | (h >= 335))] = K["Red"]
lab[rest & (h >= 70) & (h < 170)] = K["Green"]
lab[rest & (h >= 36) & (h < 70)] = K["Gold"]
lab[rest & (h >= 30) & (h < 36) & (s > 0.9)] = K["Gold"]           # dark orange pom-pom shade
warm = rest & (h >= 12) & (h < 36) & ~((h >= 30) & (s > 0.9))
SK = (s < 0.66) & (v > 0.88) | (s < 0.3) & (v > 0.6)
lab[warm & SK] = K["Skin"]
lab[warm & ~SK] = K["HairBrown"]
odd = rest & (lab == 0)                                                     # other hues: by brightness
lab[odd & (v < 0.35)] = K["Black"]; lab[odd & (v >= 0.35) & (s < 0.3)] = K["White"]; lab[odd & (lab == 0)] = K["Skin"]
lab[blk] = K["Black"]; lab[wht] = K["White"]
INK_V = 0.30                              # darker than this = outline ink (any hue)
NEAR = nd.binary_dilation((lab == K["Skin"]) | (lab == K["White"]), iterations=8)
ink = fg & ((v < 0.12) | ((v < INK_V) & (s < 0.6)) | ((h >= 8) & (h < 40) & (v < 0.55) & (s > 0.55) & NEAR))   # saturated dark green/red/brown shading keeps its colour   # dark-brown lines round skin / cuffs
lab[ink] = K["Black"]

def smooth(lab):
    sc = np.stack([nd.gaussian_filter((lab == k).astype(np.float32), SMOOTH) for k in range(len(NAMES) + 1)])
    return sc.argmax(0).astype(np.uint8)
def islands(lab, n_min):
    out = lab.copy()
    for k in range(1, len(NAMES) + 1):
        L, n = nd.label(out == k)
        if n == 0: continue
        sz = nd.sum(np.ones_like(L), L, range(1, n + 1))
        small = np.isin(L, np.flatnonzero(sz < n_min) + 1)
        out[small] = 255
    hole = out == 255
    if hole.any():                                                          # refill from nearest kept pixel
        idx = nd.distance_transform_edt(hole, return_distances=False, return_indices=True)
        out = out[tuple(idx)]
    return out
lab = smooth(lab)
# thin White = rim glints on skin: removed, refilled from neighbours (cuffs / catchlights are thick)
B = lab == K["White"]; thick = nd.binary_dilation(nd.binary_opening(B, structure=np.ones((3, 3)), iterations=6), iterations=2) & B
lab[B & ~thick] = 255; hole = lab == 255
idx = nd.distance_transform_edt(hole | (lab == 0), return_distances=False, return_indices=True); lab = np.where(hole, lab[tuple(idx)], lab)
lab[~fg] = 0
PATCH = 9000                              # patches smaller than this (UP px) -> colour around them (shading streaks, glints, flecks)
HAIR_ISO = 40000                          # brown patches up to this size that sit in skin = ear / finger shading
BLACK_MIN = 400                           # black specks
def merge_small(lab):
    out = lab.copy()
    for _ in range(3):
        moved = 0
        for k in range(1, len(NAMES) + 1):
            L, n = nd.label(out == k)
            if n == 0: continue
            sz = nd.sum(np.ones_like(L), L, range(1, n + 1)); objs = nd.find_objects(L)
            lim = BLACK_MIN if k == K["Black"] else (HAIR_ISO if k == K["HairBrown"] else PATCH)
            for i in np.flatnonzero(sz < lim):
                sl = tuple(slice(max(0, s_.start - 3), s_.stop + 3) for s_ in objs[i]); m = L[sl] == i + 1
                ring = nd.binary_dilation(m, iterations=3) & ~m; nb = out[sl][ring]; nb = nb[nb != 0]
                if nb.size == 0: continue
                if k != K["Black"]: nb = nb[nb != K["Black"]]                 # outlines don't vote; only-black ring (eye catchlight) -> stays
                if nb.size == 0: continue
                maj = np.bincount(nb, minlength=len(NAMES) + 1).argmax()
                out[sl][m] = maj; moved += 1
        if not moved: break
    return out
lab = merge_small(lab); lab[~fg] = 0
L, n = nd.label(lab == K["White"]); objs = nd.find_objects(L)                # white glints lying on skin (ear rim) -> skin; cuffs are bigger
for i in range(n):
    sl = tuple(slice(max(0, s_.start - 4), s_.stop + 4) for s_ in objs[i]); m = L[sl] == i + 1
    nb = lab[sl][nd.binary_dilation(m, iterations=4) & ~m]; nb = nb[(nb != 0) & (nb != K["Black"])]
    if nb.size and (nb == K["Skin"]).mean() > 0.35 and m.sum() < 30000: lab[sl][m] = K["Skin"]
lab = smooth(lab); lab[~nd.binary_opening(fg, iterations=2)] = 0
counts = {n: int((lab == K[n]).sum()) for n in NAMES}; print("CLASSES px", counts)
col = np.zeros(lab.shape + (4,), np.uint8)
for n, hx in PAL.items(): col[lab == K[n]] = [int(hx[i:i + 2], 16) for i in (1, 3, 5)] + [255]
flat = Image.fromarray(col).resize((col.shape[1] // UP, col.shape[0] // UP), Image.NEAREST)
flat.save(OUT); print("FLAT", OUT, flat.size)
orig = Image.open(SRC).convert("RGBA"); bg = Image.new("RGBA", (orig.width * 2 + 20, orig.height), (120, 160, 200, 255))
bg.alpha_composite(orig, (0, 0)); bg.alpha_composite(flat, (orig.width + 20, 0))
bg.convert("RGB").save(D + "/_flat_v2_vs_original.png"); print("CHECK", D + "/_flat_v2_vs_original.png")
