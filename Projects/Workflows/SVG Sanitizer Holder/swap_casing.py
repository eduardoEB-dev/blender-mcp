"""Swap the casing inside a finished holder 3MF for Casing v2 (own design). User 2026-12-25.
Usage: python -I swap_casing.py "<file.3mf>" [...] [--dry]
Only the casing mesh + its face counts change; every other zip entry is copied byte-identical. The biscuit slots / pin holes are the
SAME triangles as in the old casing, so the released face still mates. Original -> <folder>/_old/Before Casing v2/.
Line per file: SWAP_CASING <file> pockets=<n> min_wall=<mm> PASS|FAIL <reason>"""
import json, os, re, shutil, subprocess, sys, zipfile
import numpy as np, shapely
from shapely.geometry import Polygon
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "biscuits"))
from bisc import parse, loops_from_edges, boundary, thick_up, check
V2 = os.path.join(HERE, "..", "..", "SanitizerHolder", "Casing", "v2", "casing_v2.stl")
CHECKS = [os.path.join(HERE, "..", "SVG Can Opener", "validate_3mf.py"), os.path.join(HERE, "..", "3MF_Print_Optimize", "check_3mf.py")]
MIN_WALL = 0.8    # mm of solid between a pocket and the bottle cavity (same limit as biscuits/bisc.py)
class Bad(Exception): pass

def load_v2():
    b = open(V2, "rb").read(); n = int.from_bytes(b[80:84], "little")
    P = np.frombuffer(b[84:84 + 50 * n], dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]))["v"].reshape(-1, 3)
    V, T = np.unique(P, axis=0, return_inverse=True)
    return V.astype(float) * [1, -1, -1], T.reshape(-1, 3)       # turned over: glue plate on the bed (z -13), closed end -Y, like every release

def is_casing(V): return len(V) > 100 and np.allclose(np.ptp(V, axis=0), [46, 51, 26], atol=0.05)

def pockets(V, T):
    """Slots / pin holes of the old casing = surface pieces that hang on an inner loop of the glue plate. -> [triangles as (n,3,3)]"""
    z0 = V[:, 2].min(); bot = np.all(np.abs(V[T][:, :, 2] - z0) < 1e-3, axis=1)
    lps = sorted(loops_from_edges([(b, a) for a, b in boundary(T[bot])]), key=lambda l: -Polygon(V[l][:, :2]).area)
    par = np.arange(len(V))
    def find(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for a, b, c in T[~bot]:
        ra = find(a); par[find(b)] = ra; par[find(c)] = ra
    root = np.array([find(i) for i in range(len(V))]); outer = root[lps[0][0]]; out = []
    for l in lps[1:]:
        r = root[l[0]]
        if r == outer: raise Bad("a glue plate hole runs into the bottle cavity")
        t = T[~bot][root[T[~bot][:, 0]] == r]; out.append((V[l], V[t]))
    return out

def build(V, T, pk):
    """v2 mesh with the pockets set into its glue plate."""
    z0 = V[:, 2].min(); bot = np.all(np.abs(V[T][:, :, 2] - z0) < 1e-4, axis=1); K = T[~bot]
    ol = loops_from_edges(boundary(K))
    if len(ol) != 1: raise Bad("v2 glue plate is not one clean loop")
    verts = [tuple(p) for p in V]; key = {}
    for i in ol[0]: key[tuple(np.round(V[i][:2], 6))] = i
    tris = [tuple(t) for t in K]; holes = []
    for loop, tr in pk:
        loc = {}
        def vid(p):
            k = tuple(np.round(p, 6))
            if k not in loc:
                q = (p[0], p[1], z0) if abs(p[2] - z0) < 1e-3 else tuple(p)
                loc[k] = len(verts); verts.append(q)
                if q[2] == z0: key[tuple(np.round(q[:2], 6))] = loc[k]
            return loc[k]
        for t in tr: tris.append(tuple(vid(p) for p in t))
        holes.append(loop[:, :2])
    cap = Polygon(V[ol[0]][:, :2], holes)
    if not cap.is_valid: raise Bad("pocket reaches the edge of the glue plate")
    for g in shapely.constrained_delaunay_triangles(cap).geoms:
        c = np.array(g.exterior.coords)[:3]; ids = [key[tuple(np.round(q, 6))] for q in c]
        e, g2 = c[1] - c[0], c[2] - c[0]
        if e[0] * g2[1] - e[1] * g2[0] > 0: ids = [ids[0], ids[2], ids[1]]
        tris.append(tuple(ids))
    verts, tris = np.array(verts), np.array(tris); used = np.unique(tris); rm = -np.ones(len(verts), int); rm[used] = np.arange(len(used))
    return verts[used], rm[tris]

def wall(V, T, pk):
    """thinnest solid above any pocket: ray up from points on the pocket roof."""
    m = 99.0
    for _, tr in pk:
        for t in tr:
            n = np.cross(t[1] - t[0], t[2] - t[0])
            if abs(n[2]) < 0.1 * np.linalg.norm(n) + 1e-12: continue      # pocket side walls
            for w in ((1/3, 1/3, 1/3), (.98, .01, .01), (.01, .98, .01), (.01, .01, .98)):
                p = np.dot(w, t); m = min(m, thick_up(V, T, p[0], p[1], p[2]))
    return m

def swap(f, dry):
    f = os.path.abspath(f); bak = os.path.join(os.path.dirname(f), "_old", "Before Casing v2", os.path.basename(f))
    if os.path.exists(bak): raise Bad("already done (backup exists)")
    with zipfile.ZipFile(f) as z: infos = z.infolist(); data = {i.filename: z.read(i) for i in infos}
    hits = []
    for n, b in data.items():
        if not n.endswith(".model"): continue
        for m in re.finditer(r'<object id="(\d+)"[^>]*>\s*<mesh>(.*?)</mesh>', b.decode("utf-8"), re.S):
            V, T = parse(m.group(2))
            if is_casing(V): hits.append((n, m, V, T))
    if len(hits) != 1: raise Bad(f"{len(hits)} casing meshes (46x51x26) found, need 1")
    n, m, V, T = hits[0]
    if m.group(2).count("<triangle ") != len(T) or re.search(r"<triangle [^>]*(paint|p1=|pid=)", m.group(2)): raise Bad("casing is painted")
    c = (V.min(0) + V.max(0)) / 2; L = V - c
    mid = L[(np.abs(L[:, 2]) < 6) & (np.abs(L[:, 0]) < 10)]
    if not (mid[:, 1].min() < -25 and mid[:, 1].max() < 0): raise Bad("casing is not in the usual print pose")
    pk = pockets(L, T)
    if not pk: raise Bad("no slots / pin holes in the old casing")
    A, B = load_v2(); NV, NT = build(A, B, pk); bad, dup, vol = check(NV, NT)
    if bad or dup or vol <= 0: raise Bad(f"new casing not watertight (bad {bad}, dup {dup})")
    w0, w1 = wall(L, T, pk), wall(NV, NT, pk); info = f"pockets={len(pk)} min_wall={w1:.2f} (old {w0:.2f})"
    if w1 < MIN_WALL: raise Bad(f"{info}: too thin over a pocket")
    NV = NV + c
    mesh = ("\n    <vertices>\n" + "".join(f'     <vertex x="{x:.6f}" y="{y:.6f}" z="{q:.6f}"/>\n' for x, y, q in NV) + "    </vertices>\n    <triangles>\n"
            + "".join(f'     <triangle v1="{i}" v2="{j}" v3="{k}"/>\n' for i, j, k in NT) + "    </triangles>\n   ")
    s = data[n].decode("utf-8"); new = dict(data); new[n] = (s[:m.start(2)] + mesh + s[m.end(2):]).encode("utf-8")
    ms = "Metadata/model_settings.config"; t = data[ms].decode("utf-8")
    ob = [o for o in re.finditer(r'<object id="\d+">.*?</object>', t, re.S) if re.search(r'^\s*<metadata key="name" value="[^"]*Casing"', o.group(0)[o.group(0).index(">") + 1:])]
    if len(ob) != 1: raise Bad("casing object not found in model_settings")
    o = ob[0].group(0); o2, k1 = re.subn(rf'(<mesh_stat face_count="){len(T)}"', rf'\g<1>{len(NT)}"', o)
    o2, k2 = re.subn(r'(<metadata face_count=")(\d+)"', lambda q: f'{q.group(1)}{int(q.group(2)) - len(T) + len(NT)}"', o2)
    if k1 != 1 or k2 > 1: info += f" (face_count: mesh_stat {k1}, object {k2})"
    new[ms] = (t[:ob[0].start()] + o2 + t[ob[0].end():]).encode("utf-8")
    tmp = os.path.join(os.path.dirname(f), "_swap_tmp.3mf")
    try:
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zo:
            for i in infos: zo.writestr(i, new[i.filename], compress_type=i.compress_type)
        for chk in CHECKS:
            r = subprocess.run([sys.executable, "-I", "-B", chk, tmp], capture_output=True, text=True)
            if r.returncode:
                r0 = subprocess.run([sys.executable, "-I", "-B", chk, f], capture_output=True, text=True)
                fl = lambda q: sorted(re.sub(r"\d+", "#", x) for x in (q.stdout + q.stderr).splitlines() if "FAIL" in x)
                if not r0.returncode or fl(r) != fl(r0): raise Bad(f"{info} {os.path.basename(chk)}: " + " | ".join(x for x in (r.stdout + r.stderr).splitlines() if "FAIL" in x or "Error" in x)[:400])
                info += f" [{os.path.basename(chk)}: same FAIL as before the swap: {' | '.join(fl(r))[:200]}]"
        if dry: return info + " dry run, nothing written"
        os.makedirs(os.path.dirname(bak), exist_ok=True); shutil.copy2(f, bak); os.replace(tmp, f)
    finally:
        if os.path.exists(tmp): os.remove(tmp)
    return info

if __name__ == "__main__":
    dry = "--dry" in sys.argv; fs = [a for a in sys.argv[1:] if a != "--dry"]; rc = 0
    if not fs or any(a.startswith("-") for a in fs): sys.exit(__doc__)
    for f in fs:
        try: print(f"SWAP_CASING {os.path.basename(f)} {swap(f, dry)} PASS", flush=True)
        except Bad as e: rc = 1; print(f"SWAP_CASING {os.path.basename(f)} FAIL {e}", flush=True)
    sys.exit(rc)
