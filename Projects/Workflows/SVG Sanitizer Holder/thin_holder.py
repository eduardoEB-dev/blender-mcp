"""Finished holder 3MF -> thin face + small V bars, in place (user 2026-12-27, Ya Comio v5 test print OK).
Usage: python -I thin_holder.py "<file.3mf>" [...] [--dry] [--slice]
Face plate 4.3 -> 2.2, relief 1.5 -> 1.2, others x 0.8 (0.6 and lower stay), keychain loop as thick as the whole face ("Tab" part).
Old biscuit slots / pin holes -> 90 deg V grooves on the same spots in face + casing; Biscuits part -> 1 bar per groove, no spares.
Outlines, colors, paint, print settings and pictures stay; listing text about the joint is updated. Original -> <folder>/_old/Before Thin Face/.
Line per file: THIN_HOLDER <file> ... PASS|FAIL <reason>"""
import html, json, os, re, shutil, subprocess, sys, uuid, zipfile
import numpy as np, shapely
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "biscuits")]
import bisc
from bisc import parse, loops_from_edges, boundary, check
from swap_casing import is_casing, wall, CHECKS
PLATE, OLD_PLATE, MIN_SOLID, TAB_R = 2.2, 4.3, 0.6, 4.0
DEPTH = bisc.CH + bisc.ROOF
TEXT = [(r"Two small printed biscuits line the casing up with the front: glue them into the slots, then glue the front on\.",
         "Two small printed square bars line the casing up with the front: set them corner-down in the V grooves, then glue the front on."),
        (r"The casing is fixed to the front with 4 short pieces of 1\.75 mm filament as pins and a little glue\.",
         "Two small printed square bars line the casing up with the front: set them corner-down in the V grooves, then glue the front on."),
        (r"\+ 2 alignment biscuits", "+ 2 small alignment bars"),
        (r"single 10 mm alignment biscuit", "single 10 mm alignment bar"),
        (r"Glue the biscuit into the casing slot, then glue on the face with the matching slot behind the lettering\.",
         "Set the bar corner-down in the casing V groove, then glue on the face with the matching groove behind the lettering.")]
class Bad(Exception): pass

def relief(h): return h if h <= 0.6 + 1e-6 else 1.2 if h > 1.4 else round(h * 0.8, 2)

def strip_bottom(V, T):
    """-> triangles without the bottom and without the slots / pin holes that open on it, [(centre xy, dir, length)] of the old pockets."""
    z0 = V[:, 2].min(); bot = np.all(np.abs(V[T][:, :, 2] - z0) < 1e-3, axis=1); R = T[~bot]
    lps = sorted(loops_from_edges([(b, a) for a, b in boundary(T[bot])]), key=lambda l: -Polygon(V[l][:, :2]).area)
    par = np.arange(len(V))
    def find(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for a, b, c in R: ra = find(a); par[find(b)] = ra; par[find(c)] = ra
    root = np.array([find(i) for i in range(len(V))]); outer = root[lps[0][0]]; kill, sl = set(), []
    for l in lps[1:]:
        if root[l[0]] == outer: continue            # keychain hole
        kill.add(root[l[0]]); lo, hi = V[l][:, :2].min(0), V[l][:, :2].max(0); d = hi - lo
        sl.append(((lo + hi) / 2, np.array([0., 1.]) if d[1] >= d[0] else np.array([1., 0.]), max(d), min(d)))
    if len({root[t[0]] for t in R}) != 1 + len(kill): raise Bad("mesh has loose pieces")
    if len(sl) == 4 and all(s[2] < 3 for s in sl):  # 4 pin holes -> 2 pockets along the casing length
        g = {}
        for s in sl: g.setdefault(round(s[0][0], 1), []).append(s[0])
        if sorted(map(len, g.values())) != [2, 2]: raise Bad("pin holes do not pair up")
        sl = [((p[0] + p[1]) / 2, np.array([0., 1.]), bisc.VK_L, 0) for p in g.values()]
    elif any(abs(s[3] - 3.2) > 0.02 for s in sl): raise Bad("unknown pocket shape")
    return R[~np.isin(root[R[:, 0]], list(kill))], sl

def compact(V, T):
    u = np.unique(T); rm = -np.ones(len(V), int); rm[u] = np.arange(len(u)); return V[u], rm[T]

def groove(V, T, sl, tag):
    v, t = bisc.rebuild(V, T, np.zeros((0, 2)), [(c, u, L + 0.4) for c, u, L in sl], bisc.VK_D)
    v, t = compact(v, t); bad, dup, vol = check(v, t)
    if bad or dup or vol <= 0: raise Bad(f"{tag} not watertight (bad {bad}, dup {dup})")
    return v, t

def prism(poly, z0, z1):
    poly = shapely.segmentize(poly.simplify(0.01), 1.0); key, pts, tr = {}, [], []
    def vid(q):
        k = tuple(np.round(q, 7))
        if k not in key: key[k] = len(pts); pts.append(k)
        return key[k]
    for g in shapely.constrained_delaunay_triangles(poly).geoms:
        c = np.array(g.exterior.coords)[:3]; i = [vid(q) for q in c]
        e, f = c[1] - c[0], c[2] - c[0]
        tr.append(i if e[0] * f[1] - e[1] * f[0] > 0 else [i[0], i[2], i[1]])
    n = len(pts); tr = np.array(tr); P = np.array(pts); side = [t for a, b in boundary(tr) for t in ((a, b, b + n), (a, b + n, a + n))]
    return np.vstack([np.c_[P, np.full(n, z0)], np.c_[P, np.full(n, z1)]]), np.vstack([tr[:, ::-1], tr + n, np.array(side)])

def mesh_xml(V, T):
    return ("\n    <vertices>\n" + "".join(f'     <vertex x="{x:.6f}" y="{y:.6f}" z="{q:.6f}"/>\n' for x, y, q in V) + "    </vertices>\n    <triangles>\n"
            + "".join(f'     <triangle v1="{i}" v2="{j}" v3="{k}"/>\n' for i, j, k in T) + "    </triangles>\n   ")

def convert(f, dry=False, slice_=False):
    f = os.path.abspath(f); bak = os.path.join(os.path.dirname(f), "_old", "Before Thin Face", os.path.basename(f))
    if os.path.exists(bak): raise Bad("already done (backup exists)")
    with zipfile.ZipFile(f) as z: infos = z.infolist(); new = {i.filename: z.read(i) for i in infos}
    MM, MS = "3D/3dmodel.model", "Metadata/model_settings.config"
    main, ms = new[MM].decode("utf-8"), new[MS].decode("utf-8")
    subs = {n: b.decode("utf-8") for n, b in new.items() if n.endswith(".model") and n != MM}
    def mesh_of(path, oid):
        m = re.search(rf'<object id="{oid}"[^>]*>\s*<mesh>(.*?)</mesh>', subs[path], re.S)
        if not m: raise Bad(f"mesh {oid} missing")
        return m
    objs = {}      # object id -> [(path, mesh id, offset xyz)]
    for m in re.finditer(r'<object id="(\d+)"[^>]*>\s*<components>(.*?)</components>', main, re.S):
        L = []
        for c in re.findall(r"<component [^>]*>", m.group(2)):
            at = dict(re.findall(r'([\w:]+)="([^"]*)"', c)); tr = [float(x) for x in at["transform"].split()]
            L.append((at["p:path"].lstrip("/"), at["objectid"], np.array(tr[9:]), np.allclose(tr[:9], np.eye(3).ravel())))
        objs[m.group(1)] = L
    M = {o: [parse(mesh_of(p, i).group(1)) for p, i, *_ in L] for o, L in objs.items()}
    cas = [o for o in M if any(is_casing(V) for V, _ in M[o])]; face = [o for o in M if any(abs(np.ptp(V[:, 2]) - OLD_PLATE) < 1e-3 for V, _ in M[o])]
    if len(cas) != 1 or len(face) != 1 or cas == face or len(objs) != 2: raise Bad(f"need 1 face (plate 4.3) + 1 casing object, got {len(face)} + {len(cas)}")
    cas, face = cas[0], face[0]
    def put(path, oid, V, T):
        m = mesh_of(path, oid)
        if re.search(r"<triangle [^>]*(paint|p1=|pid=)", m.group(1)): raise Bad(f"mesh {oid} is painted")
        subs[path] = subs[path][:m.start(1)] + mesh_xml(V, T) + subs[path][m.end(1):]
    def block(o): return re.search(rf'<object id="{o}">.*?</object>', ms, re.S)
    def recount(o, pid, n0, n1):
        nonlocal ms
        b = block(o); s = b.group(0)
        s, k = re.subn(rf'(<part id="{pid}" .*?<mesh_stat face_count=")(\d+)"', rf'\g<1>{n1}"', s, count=1, flags=re.S)
        if k != 1: raise Bad(f"part {pid} not in the settings")
        s = re.sub(r'(<metadata face_count=")(\d+)"', lambda q: f'{q.group(1)}{int(q.group(2)) - n0 + n1}"', s, count=1)
        ms = ms[:b.start()] + s + ms[b.end():]
    # settings part ids are either the mesh ids (Bambu save) or 1..n per object (own build): use the order
    pids = {o: re.findall(r'<part id="(\d+)"', block(o).group(0)) for o in objs}
    if any(len(pids[o]) != len(objs[o]) for o in objs): raise Bad("parts and meshes do not match")
    def add_part(o, like, name, V, T):
        """new part in object o, same file and filament as part `like` (index); V in object coordinates."""
        nonlocal main, ms
        path = objs[o][like][0]; ids = [int(x) for s in [main, *subs.values()] for x in re.findall(r'<object id="(\d+)"', s)]; nid = max(ids) + 1
        head = re.search(rf'<object id="{objs[o][like][1]}"[^>]*>', subs[path]).group(0); uid = lambda s: re.sub(r'p:UUID="[^"]*"', f'p:UUID="{uuid.uuid4()}"', s)
        subs[path] = subs[path].replace(" </resources>", f'  {uid(re.sub(r"id=.[0-9]+.", f"id={chr(34)}{nid}{chr(34)}", head, count=1))}\n   <mesh>{mesh_xml(V, T)}</mesh>\n  </object>\n </resources>', 1)
        if f'<object id="{nid}"' not in subs[path]: raise Bad("could not add a mesh")
        m = re.search(rf'(<object id="{o}"[^>]*>\s*<components>.*?)(\s*</components>)', main, re.S)
        main = main[:m.end(1)] + f'\n    <component p:path="/{path}" objectid="{nid}" p:UUID="{uuid.uuid4()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>' + main[m.start(2):]
        b = block(o); s = b.group(0); pl = re.search(rf'<part id="{pids[o][like]}" .*?</part>', s, re.S).group(0)
        ex = re.search(r'key="extruder" value="(\d+)"', pl) or re.search(r'key="extruder" value="(\d+)"', s)
        own = pids[o] == [str(i + 1) for i in range(len(pids[o]))] and pids[o] != [c[1] for c in objs[o]]; pid = len(pids[o]) + 1 if own else nid
        part = (f'    <part id="{pid}" subtype="normal_part">\n      <metadata key="name" value="{name}"/>\n      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
                f'      <metadata key="extruder" value="{ex.group(1)}"/>\n      <mesh_stat face_count="{len(T)}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n    </part>\n')
        s = s[:s.rindex("  </object>")] + part + "  </object>"
        s = re.sub(r'(<metadata face_count=")(\d+)"', lambda q: f'{q.group(1)}{int(q.group(2)) + len(T)}"', s, count=1); ms = ms[:b.start()] + s + ms[b.end():]
        vol = len(pids[o]); at = list(re.finditer(rf'[ \t]*<assemble_item object_id="{o}" volume_id="\d+"[^>]*/>\n?', ms))
        if at: ms = ms[:at[-1].end()] + f'   <assemble_item object_id="{o}" volume_id="{vol}" transform="1 0 0 0 1 0 0 0 1 0 0 0" />\n' + ms[at[-1].end():]
        pids[o].append(str(pid))
    # ---- face
    bi = next(i for i, (V, _) in enumerate(M[face]) if abs(np.ptp(V[:, 2]) - OLD_PLATE) < 1e-3)
    if not all(c[3] for c in objs[face]): raise Bad("a face part is rotated or scaled")
    V, T = M[face][bi]; off = objs[face][bi][2]; z0 = V[:, 2].min(); z1 = V[:, 2].max()
    if abs(z0 + off[2]) > 0.01: raise Bad("face plate is not on the bed")
    K, sf = strip_bottom(V, T); kz = np.unique(V[np.unique(K)][:, 2]); lo = np.abs(kz - z0) < 1e-3
    if not np.all(lo | (np.abs(kz - z1) < 1e-3)): raise Bad("face plate is not a plain plate")
    V2 = V.copy(); V2[np.abs(V[:, 2] - z1) < 1e-3, 2] = z0 + PLATE; V2[np.abs(V[:, 2] - z0) < 1e-3, 2] = z0
    top = K[np.all(np.abs(V[K][:, :, 2] - z1) < 1e-3, axis=1)]
    lps = sorted((Polygon(V[l][:, :2] + off[:2]) for l in loops_from_edges(boundary(top))), key=lambda p: -p.area)
    keys = [p for p in lps[1:] if abs(np.sqrt(p.area / np.pi) - 2) < 0.05 and abs(p.length / np.pi - 4) < 0.05 and abs(lps[0].exterior.distance(p.centroid) - TAB_R) < 0.1]
    if len(keys) != 1: raise Bad(f"keychain hole (d 4, 4 mm rim) not found ({len(lps) - 1} holes)")      # other holes = art (Providence P)
    body = Polygon(lps[0].exterior, [p.exterior for p in lps[1:]]).buffer(0); hole = keys[0].centroid
    lens = [bisc.VK_L if len(sf) > 1 else 10.0] * len(sf)
    for (c, u, *_), L in zip(sf, lens):
        if not body.buffer(-0.9).contains(Polygon(np.array(bisc.rect(c, u, L + 1.2, 3.2)) + off[:2])): raise Bad("groove too close to the face edge")
    NV, NT = groove(V2, K, [(c, u, L) for (c, u, *_), L in zip(sf, lens)], "face"); put(*objs[face][bi][:2], NV, NT); recount(face, pids[face][bi], len(T), len(NT))
    art, tops, log = [], [], []
    for i, ((A, AT), (path, oid, o3, _)) in enumerate(zip(M[face], objs[face])):
        if i == bi: continue
        a0, a1 = A[:, 2].min(), A[:, 2].max(); h = a1 - a0
        if abs(a0 + o3[2] - OLD_PLATE) > 0.01 or len(np.unique(A[:, 2].round(3))) != 2: raise Bad(f"art part {i + 1} is not flat relief on the plate")
        n0 = PLATE - o3[2]; n1 = n0 + relief(h); mid = (a0 + a1) / 2; m = mesh_of(path, oid)
        s = re.sub(r'(<vertex x="[^"]+" y="[^"]+" z=")([^"]+)"', lambda q: f'{q.group(1)}{(n0 if float(q.group(2)) < mid else n1):.6f}"', m.group(1))
        subs[path] = subs[path][:m.start(1)] + s + subs[path][m.end(1):]; tops.append(PLATE + relief(h)); log.append(f"{h:.2f}>{relief(h):.2f}")
        t = A[AT][np.all(A[AT][:, :, 2] > mid, axis=1)][:, :, :2] + o3[:2]; art.append(unary_union(shapely.polygons(t)))
    zt = max(tops); tab = unary_union([hole.buffer(TAB_R + 0.01, 64), box(hole.x - TAB_R, hole.y - TAB_R - 6, hole.x + TAB_R, hole.y)])
    tab = tab.intersection(body).difference(unary_union(art).buffer(0.01)).buffer(-0.02).buffer(0.02).intersection(body)
    tab = max(getattr(tab, "geoms", [tab]), key=lambda p: p.area)
    if len(tab.interiors) != 1 or tab.area < 25: raise Bad("keychain loop shape looks wrong")
    TV, TT = prism(tab, PLATE, zt); bad, dup, vol = check(TV, TT)
    if bad or dup or abs(vol - tab.area * (zt - PLATE)) > 0.5: raise Bad(f"loop part not watertight ({bad}, {dup})")
    add_part(face, bi, "Tab", TV, TT)
    # ---- casing + bars
    ci = next(i for i, (V, _) in enumerate(M[cas]) if is_casing(V)); C, CT = M[cas][ci]; co = objs[cas][ci][2]; K, sc = strip_bottom(C, CT)
    if len(sc) != len(sf): raise Bad(f"face has {len(sf)} pockets, casing {len(sc)}")
    # casing prints turned over: face point = (x, -y) + shift. The shift must be the same for every pocket, else the two halves would not line up
    fx, cx = sorted((s[0] + off[:2] for s in sf), key=lambda p: p[0]), sorted((s[0] * [1, -1] for s in sc), key=lambda p: p[0])
    d = np.array(fx) - np.array(cx)
    if np.ptp(d, axis=0).max() > 0.02: raise Bad(f"face and casing pockets do not line up {np.ptp(d, axis=0).round(3)}")
    CV, CN = groove(C, K, [(c, u, L) for (c, u, *_), L in zip(sc, lens)], "casing"); w = []
    for (c, u, *_), L in zip(sc, lens):
        for s in np.linspace(-L / 2, L / 2, 9): w.append(bisc.thick_up(CV, CN, *(c + s * u + [0.003, 0.002]), C[:, 2].min() + DEPTH + 0.002))
    if min(w) < MIN_SOLID: raise Bad(f"only {min(w):.2f} mm left over a casing groove")
    put(*objs[cas][ci][:2], CV, CN); recount(cas, pids[cas][ci], len(CT), len(CN))
    bars = [i for i, (V, _) in enumerate(M[cas]) if abs(np.ptp(V[:, 2]) - 2.0) < 1e-3 and i != ci]; floor = C[:, 2].min() + co[2]
    if len(bars) == 1:
        B, BT = M[cas][bars[0]]; c = (B.min(0) + B.max(0)) / 2; BV, BN = bisc.vkey_bars(lens, c[0], c[1]); BV[:, 2] += B[:, 2].min()
        put(*objs[cas][bars[0]][:2], BV, BN); recount(cas, pids[cas][bars[0]], len(BT), len(BN))
    elif not bars:
        c = (C.min(0) + C.max(0)) / 2 + co; BV, BN = bisc.vkey_bars(lens, c[0], C[:, 1].min() + co[1] - 8); BV[:, 2] += floor; add_part(cas, ci, "Biscuits", BV, BN)
    else: raise Bad(f"{len(bars)} biscuit parts")
    # ---- listing text
    left = []
    for a, b in TEXT: main, k = re.subn(a, b, main); left.append(k)
    de = re.search(r'name="Description">(.*?)</metadata>', main, re.S)
    if de and re.search(r"biscuit|filament as pins", de.group(1)): raise Bad("listing text still talks about biscuits / pins")
    new[MM], new[MS] = main.encode("utf-8"), ms.encode("utf-8"); new.update({n: s.encode("utf-8") for n, s in subs.items()})
    info = f"face {OLD_PLATE + max(np.ptp(A[:, 2]) for i, (A, _) in enumerate(M[face]) if i != bi):.1f}>{zt:.1f} relief {','.join(log)} grooves={len(sf)} bars={len(lens)}x{lens[0]:g} casing_left={min(w):.2f} text={sum(left)}"
    tmp = os.path.join(os.path.dirname(f), f"_thin_tmp_{os.getpid()}.3mf")
    try:
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zo:
            for i in infos: zo.writestr(i, new[i.filename], compress_type=i.compress_type)
        for chk in CHECKS:
            ex = ["--slice"] if slice_ and chk.endswith("check_3mf.py") else []
            r = subprocess.run([sys.executable, "-I", "-B", chk, tmp] + ex, capture_output=True, text=True, encoding="utf-8", errors="replace")
            fl = lambda q: sorted(re.sub(r"\d+", "#", x) for x in (q.stdout + q.stderr).splitlines() if "FAIL" in x and "RESULT" not in x)
            if r.returncode:
                r0 = subprocess.run([sys.executable, "-I", "-B", chk, f] + ex, capture_output=True, text=True, encoding="utf-8", errors="replace")
                extra = [x for x in fl(r) if x not in fl(r0)]
                if not r0.returncode or extra: raise Bad(f"{info} {os.path.basename(chk)}: " + (" | ".join(extra) or (r.stdout + r.stderr)[-500:])[:500])
                info += f" [{os.path.basename(chk)}: same FAIL as before: {' | '.join(fl(r))[:200]}]"
            info += "".join(" {" + x.strip()[:150] + "}" for x in r.stdout.splitlines() if "slices clean" in x or "slice warning" in x)
        if dry:
            if os.environ.get("THIN_KEEP"): shutil.copy2(tmp, os.path.join(os.environ["THIN_KEEP"], os.path.basename(f)))
            return info + " dry run, nothing written"
        os.makedirs(os.path.dirname(bak), exist_ok=True); shutil.copy2(f, bak); os.replace(tmp, f)
    finally:
        if os.path.exists(tmp): os.remove(tmp)
    return info

if __name__ == "__main__":
    fl = {"--dry", "--slice"}; fs = [a for a in sys.argv[1:] if a not in fl]; rc = 0
    if not fs or any(a.startswith("-") for a in fs): sys.exit(__doc__)
    for f in fs:
        try: print(f"THIN_HOLDER {os.path.basename(f)} {convert(f, '--dry' in sys.argv, '--slice' in sys.argv)} PASS", flush=True)
        except (Bad, AssertionError) as e: rc = 1; print(f"THIN_HOLDER {os.path.basename(f)} FAIL {e}", flush=True)
    sys.exit(rc)
