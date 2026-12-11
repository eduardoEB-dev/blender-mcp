"""Elf Girl SVG -> region table + labelled image (for picking per-region heights). System Python.
Run: python -I G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/elf_regions.py"""
import os, re, json, numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import Polygon
from shapely.ops import unary_union
P = "G:/Blender/blender-mcp/Projects/NPMixUp"
DRAFT = os.environ.get("ELF_DRAFT", "ElfGirl_v2")              # v2 = traced from the original (2026-12-09)
SVG = P + "/SVG/Elf Girl/Drafts/" + DRAFT
OUT = P + "/Renders/2026-12-09_elf-girl"; os.makedirs(OUT, exist_ok=True)
LJ = json.load(open(SVG + "/layers.json")); VW, VH = LJ["viewBox"][2:]; S = LJ["size_mm"][1] / VH   # mm per px

def subpaths(d):
    tok = re.findall(r"[MLCZ]|-?[\d.]+(?:e-?\d+)?", d); i = 0; cur = []; out = []; cmd = None
    while i < len(tok):
        t = tok[i]
        if t in "MLCZ":
            cmd = t; i += 1
            if t == "Z":
                if len(cur) > 2: out.append(cur)
                cur = []; continue
            if t == "M" and len(cur) > 2: out.append(cur); cur = []
            continue
        if cmd in ("M", "L"): cur.append((float(tok[i]), float(tok[i + 1]))); i += 2
        elif cmd == "C":
            p0 = np.array(cur[-1]); p1, p2, p3 = (np.array([float(tok[i + k]), float(tok[i + k + 1])]) for k in (0, 2, 4)); i += 6
            for u in (1 / 3, 2 / 3, 1.0):
                cur.append(tuple((1 - u) ** 3 * p0 + 3 * (1 - u) ** 2 * u * p1 + 3 * (1 - u) * u * u * p2 + u ** 3 * p3))
    if len(cur) > 2: out.append(cur)
    return out
def layer(color):
    t = open(f"{SVG}/ElfGirl_{color}.svg").read(); g = []
    for d in re.findall(r' d="([^"]+)"', t):
        acc = Polygon()
        for sp in subpaths(d):
            acc = acc.symmetric_difference(Polygon([(x * S, (VH - y) * S) for x, y in sp]).buffer(0))
        g.append(acc)
    return unary_union(g)
def parts(g): return [q for q in getattr(g, "geoms", [g]) if not q.is_empty and q.geom_type == "Polygon"]

if __name__ == "__main__":
    regs = []
    for L in LJ["layers"]:
        for q in parts(layer(L["color"])):
            if q.area < 0.2: continue
            regs.append(dict(color=L["color"], hex=L["hex"], area=round(q.area, 1), c=[round(v, 1) for v in q.representative_point().coords[0]], bounds=[round(v, 1) for v in q.bounds]))
    for i, r in enumerate(regs): r["id"] = i; print(i, r["color"], r["area"], r["c"])
    RES = 0.04; W, H = int(VW * S / RES) + 1, int(VH * S / RES) + 1
    img = Image.new("RGB", (W, H), (120, 160, 200)); d = ImageDraw.Draw(img)
    tp = lambda xy: [((x) / RES, (VH * S - y) / RES) for x, y in xy]
    for L in LJ["layers"]:
        m = Image.new("L", (W, H), 0); dm = ImageDraw.Draw(m)
        for q in parts(layer(L["color"])):
            dm.polygon(tp(q.exterior.coords), fill=255)
            for h in q.interiors: dm.polygon(tp(h.coords), fill=0)
        img.paste(L["hex"], (0, 0), m)
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype("arialbd.ttf", 34)
    for r in regs:
        x, y = tp([r["c"]])[0]; d.text((x, y), str(r["id"]), fill=(255, 0, 255), font=f, stroke_width=3, stroke_fill=(0, 0, 0), anchor="mm")
    img.save(OUT + f"/regions_{DRAFT}.png"); print("IMG", OUT + f"/regions_{DRAFT}.png", W, H)
