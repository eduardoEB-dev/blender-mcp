"""Elf Girl v2 (2026-12-09): user's per-part SVG layers (SVG/Elf Girl v2 Layers, layers.json order = back -> front) -> shapely polygons in mm (y up).
Paths: absolute M L H V C Q Z, fill-rule nonzero (subpaths wound against the biggest one = holes)."""
import re, json, numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
P = "G:/Blender/blender-mcp/Projects/NPMixUp"
SVG = P + "/SVG/Elf Girl v2 Layers"
LJ = json.load(open(SVG + "/layers.json")); VW, VH = LJ["viewBox"][2:]; S = LJ["size_mm"][1] / VH   # mm per px

def subpaths(d, n=6):
    tok = re.findall(r"[MLHVCQZ]|-?[\d.]+(?:e-?\d+)?", d); i = 0; cur = []; out = []; cmd = None
    f = lambda k: float(tok[i + k])
    while i < len(tok):
        t = tok[i]
        if t in "MLHVCQZ":
            cmd = t; i += 1
            if t == "Z":
                if len(cur) > 2: out.append(cur)
                cur = []
            elif t == "M" and len(cur) > 2: out.append(cur); cur = []
            continue
        if cmd in ("M", "L"): cur.append((f(0), f(1))); i += 2
        elif cmd == "H": cur.append((f(0), cur[-1][1])); i += 1
        elif cmd == "V": cur.append((cur[-1][0], f(0))); i += 1
        elif cmd == "C":
            p0 = np.array(cur[-1]); p1, p2, p3 = (np.array([f(k), f(k + 1)]) for k in (0, 2, 4)); i += 6
            for u in np.linspace(0, 1, n + 1)[1:]:
                cur.append(tuple((1 - u) ** 3 * p0 + 3 * (1 - u) ** 2 * u * p1 + 3 * (1 - u) * u * u * p2 + u ** 3 * p3))
        elif cmd == "Q":
            p0 = np.array(cur[-1]); p1, p2 = (np.array([f(k), f(k + 1)]) for k in (0, 2)); i += 4
            for u in np.linspace(0, 1, n + 1)[1:]:
                cur.append(tuple((1 - u) ** 2 * p0 + 2 * (1 - u) * u * p1 + u * u * p2))
        else: raise ValueError(f"svg cmd {cmd}")
    if len(cur) > 2: out.append(cur)
    return out

def sarea(pts):
    x, y = np.asarray(pts).T; return 0.5 * float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))

def load(file):
    t = open(f"{SVG}/{file}", encoding="utf-8").read(); acc = []
    for d in re.findall(r' d="([^"]+)"', t):
        sps = sorted(subpaths(d), key=lambda sp: -abs(sarea(sp)))
        sgn = np.sign(sarea(sps[0])); g = Polygon()
        for sp in sps:
            q = Polygon([(x * S, (VH - y) * S) for x, y in sp]).buffer(0)
            g = g.union(q) if np.sign(sarea(sp)) == sgn else g.difference(q)
        acc.append(g)
    return unary_union(acc).buffer(0)

def layers():
    """[(id, label, hex, geom)] back -> front."""
    return [(L["file"][:-4], L["color"], L["hex"], load(L["file"])) for L in LJ["layers"]]

def parts(g): return [q for q in getattr(g, "geoms", [g]) if not q.is_empty and q.geom_type == "Polygon"]
