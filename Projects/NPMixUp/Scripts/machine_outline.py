"""Machine outlines (system Python), world x/z.
  trim : Work/machine_raw.npz -> Work/machine_trim.wkt + .json = allowed outline: parts + LEDGE mm navy ledge (web between bolts / cloud kept), minus both elves + GAP (same machine for boy and girl)
  final: Work/machine_world.npz -> machine_sil.wkt, machine_foot.wkt, and the unions with each elf: boy_machine_{sil,foot}.wkt, girl_machine_{sil,foot}.wkt for backing.py"""
import sys, json, numpy as np, shapely, shapely.affinity
from shapely import wkt
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
W = "G:/Blender/blender-mcp/Projects/NPMixUp/Work/"; mode = sys.argv[1]; d = np.load(W + ("machine_raw.npz" if mode == "trim" else "machine_world.npz")); V, T = d["V"], d["T"].astype(np.int64)
LEDGE, GAP = 1.2, .5
big = lambda g, a: unary_union([p for p in getattr(g, "geoms", [g]) if p.area > a]); J = json.load(open(W + "../Scripts/placement.json"))
def rd(n):                                                                # elf outlines are stored in home coordinates -> same move + sleeve tuck as elf_shift.py
    g = shapely.affinity.translate(shapely.affinity.rotate(wkt.loads(open(W + n).read()), J["elf_rot"], origin=tuple(J["elf_pivot"])), J["elf_dx"], J["elf_dz"]); S = J["sleeve"]; t = lambda v: np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1))
    return shapely.transform(g, lambda q: np.c_[q[:, 0] - S["boy" if n.startswith("boy") else "girl"] * t((q[:, 0] - S["x0"]) / (S["x1"] - S["x0"])) * t((S["z1"] - q[:, 1]) / (S["z1"] - S["z0"])), q[:, 1]]).buffer(0)
parts_ = lambda g: [round(p.area, 1) for p in getattr(g, "geoms", [g])]
def section(c):
    s = V[:, 1] > c; q = s[T]; n = q.sum(1); tr = T[(n == 1) | (n == 2)]; s = s[tr]
    pts, seg = {}, []
    odd = np.where(s.sum(1) == 1, s.argmax(1), (~s).argmax(1)); r = np.arange(len(tr)); a = tr[r, odd]; b = tr[r, (odd + 1) % 3]; e = tr[r, (odd + 2) % 3]
    def P(i, j): lo, hi = np.minimum(i, j), np.maximum(i, j); t = (c - V[lo, 1]) / (V[hi, 1] - V[lo, 1]); return lo * len(V) + hi, (V[lo] + (V[hi] - V[lo]) * t[:, None])[:, [0, 2]]
    k1, p1 = P(a, b); k2, p2 = P(a, e); adj = {}
    for x, y, p, w in zip(k1, k2, p1, p2): adj.setdefault(x, []).append(y); adj.setdefault(y, []).append(x); pts[x] = p; pts[y] = w
    out, seen = [], set()
    for st in adj:
        if st in seen: continue
        loop, cur = [], st
        while cur is not None: seen.add(cur); loop.append(pts[cur]); cur = next((z for z in adj[cur] if z not in seen), None)
        if len(loop) > 3: out.append(Polygon(loop).buffer(0))
    g = Polygon()
    for p in sorted(out, key=lambda p: -p.area): g = g.symmetric_difference(p)
    return g.buffer(0)
y1 = V[:, 1].max(); y0 = V[:, 1].min()
if mode == "trim":
    sil = unary_union([section(y) for y in np.arange(y1 - .05, y0, -.35)]).buffer(.05).buffer(-.05); core = big(unary_union([section(y) for y in np.arange(y1 - 3.3, y0, -.35)]), .5)
    elves = unary_union([rd("boy_elf_sil.wkt"), rd("tripo_elf_sil.wkt")]); elves = Polygon(max(getattr(elves, "geoms", [elves]), key=lambda p: p.area).exterior).buffer(.8).buffer(-.8)   # no slivers in the little notches of the elf outline
    red = shapely.affinity.translate(shapely.affinity.scale(wkt.loads(open(W + "../Scripts/loop_red.wkt").read()), J["machine_k"], J["machine_k"], origin=(0, 0)), J["machine_cx"], J["machine_z0"])      # red part of the loop pipe taken out (user 2026-12-10), open gold hook like the NB picture
    loc = red.buffer(2); core = core.difference(red); core = big(unary_union([core.difference(loc), core.intersection(loc).buffer(-.3).buffer(.3)]), .5)
    g = core.buffer(LEDGE + 2.2).buffer(-2.2); g = unary_union([Polygon(p.exterior) for p in getattr(g, "geoms", [g])]).intersection(sil.buffer(-.15)); g = g.difference(elves.buffer(GAP)).difference(red)
    K_, cx_, z0_ = J["machine_k"], J["machine_cx"], J["machine_z0"]; noledge = unary_union([box(-56, 10, -31, 89.2), shapely.Point(-37, 89.2).buffer(14.6)]); noledge = shapely.affinity.translate(shapely.affinity.scale(noledge, K_, K_, origin=(0, 0)), cx_, z0_)      # no navy ledge round the hook + lower pipe: only scraps were left there after the red pipe went
    g = unary_union([g.difference(noledge), g.intersection(noledge).intersection(core.buffer(.1))]); print("pieces before opening", parts_(g))
    g = g.buffer(-.5).buffer(.5); print("pieces", parts_(g)); g = big(g, 12).simplify(.01); g = unary_union([Polygon(p.exterior, [i for i in p.interiors if Polygon(i).area > 1.5]) for p in getattr(g, "geoms", [g])]); print("kept", parts_(g), [round(v, 1) for v in g.bounds], "holes", [round(Polygon(i).area, 1) for p in getattr(g, "geoms", [g]) for i in p.interiors])
    P = []
    for p in getattr(g, "geoms", [g]):
        p = shapely.segmentize(p, .5); P.append({"tris": [list(q.exterior.coords)[:3] for q in shapely.constrained_delaunay_triangles(p).geoms], "rings": [list(p.exterior.coords)[:-1]] + [list(i.coords)[:-1] for i in p.interiors]})
    json.dump(P, open(W + "machine_trim.json", "w")); open(W + "machine_trim.wkt", "w").write(g.wkt)
else:
    foot = big(unary_union([section(y) for y in np.linspace(y1 - .02, y1 - 2.0, 9)]).buffer(.02).simplify(.01), .3); sil = unary_union([foot] + [section(y) for y in np.arange(y1 - 2.3, y0, -.35)]).buffer(.1).buffer(-.1)
    print("sil", [round(v, 1) for v in sil.bounds], "foot pieces", parts_(foot), "overhang past foot mm2", round(sil.difference(foot).area, 1))
    open(W + "machine_sil.wkt", "w").write(sil.wkt); open(W + "machine_foot.wkt", "w").write(foot.wkt)
    cog = lambda k: [wkt.loads(open(W + f"cog_{k}.wkt").read())] if __import__("os").path.exists(W + f"cog_{k}.wkt") else []      # same cog for both trophies (cog_outline.py)
    for who, n in (("boy", "boy_elf"), ("girl", "tripo_elf")):
        s_ = unary_union([sil, rd(n + "_sil.wkt")] + cog("sil")); f_ = unary_union([foot, rd(n + "_foot.wkt")] + cog("foot")).buffer(.6).buffer(-.6)      # pocket walls < 1.2 mm between elf and machine closed
        open(W + who + "_machine_sil.wkt", "w").write(s_.wkt); open(W + who + "_machine_foot.wkt", "w").write(f_.wkt); print(who, [round(v, 1) for v in s_.bounds], "foot pieces", parts_(f_))
