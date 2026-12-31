# Shared Bambu Studio 3mf reading: settings, plates, objects/parts, world-space meshes.
import zipfile, json, re, os
import numpy as np

def load(path):
    z = zipfile.ZipFile(path)
    return z, {i.filename: i for i in z.infolist()}

def project_settings(z):
    return json.loads(z.read("Metadata/project_settings.config"))

def model_settings(z):
    return z.read("Metadata/model_settings.config").decode("utf-8")

def _meta(block):
    return dict(re.findall(r'<metadata key="([^"]+)" value="([^"]*)"/>', block))

def cooler_cup_body(path, name):
    """Cooler Cup body (user rule 2026-12-01): file name has 'Cooler Cup', object name has 'cup', not a '* Insert' logo.
    It keeps the profile's layer/walls/infill (0.16 HQ, 3 walls, 10%): 0.12 + 4 walls + 15% took 10h vs 6h."""
    return "cooler cup" in os.path.basename(path).lower() and "cup" in name.lower() and not name.endswith("Insert")

X2D_AUX_FAN = ("first_x_layer_fan_speed", "first_x_layer_optional_fan_speed",
               "additional_cooling_fan_speed", "optional_cooling_fan_speed")

def x2d_fan_off(cfg):
    """X2D aux/side fans OFF (user rule 2026-12-04: aux cooling causes too many issues; on only if really needed, user says).
    Returns plan-global per-filament lists of '0' for the keys not already 0. Part (toolhead) fan untouched. {} if not X2D."""
    if "X2D" not in str(cfg.get("printer_model", "")): return {}
    return {k: ["0"] * len(cfg[k]) for k in X2D_AUX_FAN
            if isinstance(cfg.get(k), list) and any(str(v) != "0" for v in cfg[k])}

def snapin_skip(objs):
    """Object ids the art/lid direction rules skip in a Snap-In Logo cup (cup_insert.py): the flat '* Insert' logos
    (art on top, no front) and the pocketed cup (its art is the pocket, always made at the front; side paint misleads)."""
    nm = {o: v["meta"].get("name", "") for o, v in objs.items()}
    if not any(n.endswith("Insert") for n in nm.values()): return set()
    return {o for o, n in nm.items() if n.endswith("Insert") or "cup" in n.lower()}

def objects_cfg(ms):
    """{object id: {'meta': {...} incl. overrides, 'parts': [{'id','subtype','meta'}]}} from model_settings.config"""
    out = {}
    for m in re.finditer(r'<object id="(\d+)">(.*?)</object>', ms, re.S):
        oid, body = m.group(1), m.group(2)
        head = body.split("<part", 1)[0]
        parts = [{"id": p.group(1), "subtype": p.group(2), "meta": _meta(p.group(3))}
                 for p in re.finditer(r'<part id="(\d+)" subtype="([^"]+)"[^>]*>(.*?)</part>', body, re.S)]
        out[oid] = {"meta": _meta(head), "parts": parts}
    return out

def bad_plate_names(ms):
    """Plate names Bambu Studio rejects on load ("Invalid name" popup, one per plate). [(plate number, name)]"""
    import html
    return [(pn, html.unescape(nm)) for pn, nm, _ in plates(ms) if re.search(r'[<>:/\\|?*"]', html.unescape(nm))]

def plates(ms):
    """[(plate number, plate name, [object ids])]"""
    out = []
    for m in re.finditer(r'<plate>(.*?)</plate>', ms, re.S):
        b = m.group(1); meta = _meta(b.split("<model_instance>", 1)[0])
        ids = re.findall(r'<metadata key="object_id" value="(\d+)"/>', b)
        out.append((int(meta.get("plater_id", 0)), meta.get("plater_name", ""), list(dict.fromkeys(ids))))
    return out

def _mat(t):
    v = [float(x) for x in t.split()]
    m = np.eye(4); m[:3, :3] = np.array(v[:9]).reshape(3, 3).T; m[:3, 3] = v[9:12]   # 3mf row-vector -> column
    return m

def _mesh(xml, oid):
    m = re.search(r'<object id="%s"[^>]*>(.*?)</object>' % oid, xml, re.S)
    body = m.group(1) if m else ""
    v = np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', body), float).reshape(-1, 3)
    t = np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', body), int).reshape(-1, 3)
    paint = {k: body.count(k + '="') for k in ("paint_color", "paint_supports", "paint_seam")}
    return v, t, paint

def world_parts(z):
    """{object id: [(part id, verts world, tris, paint)]}: build item transform x component transform."""
    main = z.read("3D/3dmodel.model").decode("utf-8")
    cache = {}
    items = {m.group(1): _mat(m.group(2)) for m in
             re.finditer(r'<item objectid="(\d+)"[^>]*?transform="([^"]+)"', main)}
    out = {}
    for m in re.finditer(r'<object id="(\d+)"[^>]*>\s*<components>(.*?)</components>', main, re.S):
        oid, comps = m.group(1), m.group(2)
        T = items.get(oid, np.eye(4)); parts = []
        for c in re.finditer(r'<component([^>]*)/>', comps):
            a = dict(re.findall(r'([\w:]+)="([^"]*)"', c.group(1)))
            path = a.get("p:path", "").lstrip("/")
            xml = main if not path else cache.setdefault(path, z.read(path).decode("utf-8"))
            v, t, paint = _mesh(xml, a["objectid"])
            M = T @ (_mat(a["transform"]) if "transform" in a else np.eye(4))
            vw = v @ M[:3, :3].T + M[:3, 3]
            parts.append((a["objectid"], vw, t, paint))
        out[oid] = parts
    return out

def non_manifold(t):
    e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), axis=1)
    _, cnt = np.unique(e, axis=0, return_counts=True)
    return int((cnt != 2).sum())

def eff(key, obj_meta, cfg):
    """Effective setting: object override, else project value (first entry of list settings)."""
    if key in obj_meta: return obj_meta[key]
    v = cfg.get(key)
    return v[0] if isinstance(v, list) and v else v

# ---------- paint (Bambu TriangleSelector string: hex, read backwards, one nibble per node) ----------
def paint_states(code):
    """Set of filament states in one triangle's paint_color string (0 = object's own filament)."""
    nib = [int(c, 16) for c in reversed(code)]
    out, i = set(), 0
    while i < len(nib):
        n = nib[i]; i += 1
        if n & 3: continue                       # split node: children follow
        s = n >> 2
        if s == 3 and i < len(nib): s = 3 + nib[i]; i += 1
        out.add(s)
    return out

def painted_parts(z):
    """{object id: [(verts world, tris, codes list[str])]} with each triangle's paint_color ('' = unpainted)."""
    main = z.read("3D/3dmodel.model").decode("utf-8")
    items = {m.group(1): _mat(m.group(2)) for m in
             re.finditer(r'<item objectid="(\d+)"[^>]*?transform="([^"]+)"', main)}
    cache, out = {}, {}
    for m in re.finditer(r'<object id="(\d+)"[^>]*>\s*<components>(.*?)</components>', main, re.S):
        oid, comps = m.group(1), m.group(2); T = items.get(oid, np.eye(4)); parts = []
        for c in re.finditer(r'<component([^>]*)/>', comps):
            a = dict(re.findall(r'([\w:]+)="([^"]*)"', c.group(1)))
            path = a.get("p:path", "").lstrip("/")
            xml = main if not path else cache.setdefault(path, z.read(path).decode("utf-8"))
            mm = re.search(r'<object id="%s"[^>]*>(.*?)</object>' % a["objectid"], xml, re.S)
            body = mm.group(1) if mm else ""
            v = np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', body), float).reshape(-1, 3)
            tr = re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"([^>]*)>', body)
            t = np.array([x[:3] for x in tr], int).reshape(-1, 3)
            codes = [(re.search(r'paint_color="([^"]*)"', x[3]) or [None, ""])[1] for x in tr]
            M = T @ (_mat(a["transform"]) if "transform" in a else np.eye(4))
            parts.append((v @ M[:3, :3].T + M[:3, 3], t, codes))
        out[oid] = parts
    return out

def art_direction(parts):
    """Where the painted artwork faces, seen from above. Returns (angle deg, strength 0..1) or None.
    angle: 0 = +X (right), 90 = +Y (BACK of plate), 270 = -Y (FRONT). strength > 0.5 = clearly one-sided.
    Art = fine paint detail (long paint codes = text, faces, logos) + minor colours (< 12% of the area);
    the part of it that runs evenly all the way round (colour bands) is removed (median bin)."""
    V = np.concatenate([p[0] for p in parts]); ctr = (V.min(0) + V.max(0)) / 2
    H = np.zeros((2, 36))
    for v, t, codes in parts:
        if not len(t) or not any(codes): continue
        tri = v[t]; cen = tri.mean(1)
        r = np.hypot(cen[:, 0] - ctr[0], cen[:, 1] - ctr[1])
        va = np.arctan2(tri[:, :, 1] - ctr[1], tri[:, :, 0] - ctr[0])
        span = np.degrees(np.abs(np.angle(np.exp(1j * (va - va[:, :1]))))).max(1)
        ok = (r > 0.6 * r.max()) & (span < 20)                  # outside surface, no wrap-around slivers
        a = np.degrees(np.arctan2(cen[:, 1] - ctr[1], cen[:, 0] - ctr[0])) % 360
        ar = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2
        ln = np.array([len(c) for c in codes], float)
        share = {}
        for c, x in zip(codes, ar): share[c] = share.get(c, 0) + x
        tot = sum(share.values())
        minor = np.array([share[c] < 0.12 * tot and c != "" for c in codes])
        for k, (sel, w) in enumerate((((ln > 2) & ok, ln), (minor & (ln <= 2) & ok, ar))):
            if sel.any(): H[k] += np.histogram(a[sel], bins=36, range=(0, 360), weights=w[sel])[0]
    ex = np.zeros(36)
    for h in H:
        if h.sum() <= 0: continue
        e = np.clip(h - np.median(h), 0, None)
        if e.sum() > 0.15 * h.sum(): ex += e / e.sum()
    if ex.sum() <= 0: return None
    c = np.radians(np.arange(36) * 10 + 5)
    sx, sy = (ex * np.cos(c)).sum(), (ex * np.sin(c)).sum()
    return float(np.degrees(np.arctan2(sy, sx)) % 360), float(np.hypot(sx, sy) / ex.sum())

def ang_diff(a, b):
    return abs((a - b + 180) % 360 - 180)

def lid_hole(parts, step=0.5):
    # parts: list of (verts world, tris, ...)  e.g. painted_parts() rows
    """Round lid lying flat with one off-centre through-hole (straw hole): returns (angle deg, offset/R) or None."""
    V = np.vstack([p[0] for p in parts]); lo, hi = V.min(0), V.max(0); w, h = (hi - lo)[:2]; H = (hi - lo)[2]
    if not (w > 50 and abs(w - h) < 0.05 * w and H < 0.5 * w): return None
    ctr = (lo + hi) / 2; R = w / 2; z0 = lo[2]
    n = int(np.ceil(w / step)) + 1; cov = np.zeros((n, n), bool)
    gx = lo[0] + np.arange(n) * step; gy = lo[1] + np.arange(n) * step
    for p in parts:
        v, t = p[0], p[1]; tri = v[t]
        bed = (tri[:, :, 2].max(1) < z0 + 0.05)
        for a, b, c in tri[bed][:, :, :2]:
            x0, x1 = np.searchsorted(gx, min(a[0], b[0], c[0])), np.searchsorted(gx, max(a[0], b[0], c[0]))
            y0, y1 = np.searchsorted(gy, min(a[1], b[1], c[1])), np.searchsorted(gy, max(a[1], b[1], c[1]))
            if x1 <= x0 or y1 <= y0: continue
            X, Y = np.meshgrid(gx[x0:x1], gy[y0:y1], indexing="ij")
            d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(d) < 1e-12: continue
            l1 = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / d
            l2 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / d
            cov[x0:x1, y0:y1] |= (l1 >= -1e-6) & (l2 >= -1e-6) & (l1 + l2 <= 1 + 1e-6)
    X, Y = np.meshgrid(gx, gy, indexing="ij"); r = np.hypot(X - ctr[0], Y - ctr[1])
    hole = (~cov) & (r < 0.8 * R)
    if hole.sum() * step * step < 5: return None                 # no hole (< 5 mm2)
    if cov[(r < 0.8 * R)].mean() < 0.8: return None              # not a mostly solid disc on the bed
    hx, hy = X[hole].mean() - ctr[0], Y[hole].mean() - ctr[1]
    off = np.hypot(hx, hy) / R
    if off < 0.15: return None                                   # centred hole: no direction
    return float(np.degrees(np.arctan2(hy, hx)) % 360), float(off), float(hole.sum() * step * step)

# ---------- thin lines vs nozzle (RolledOrBowled keychain 2026-12-11: 0.2-wide brown lines broke up on a 0.4 nozzle) ----------
def thin_features(z, objs, nozzle, min_area=2.0):
    """Per object + filament: % of colour area narrower than one extrusion line (nozzle * 1.05).
    Flat art: up-facing tris grouped by (filament, height), seen from above. Painted objects (cups):
    also side tris unwrapped around the object axis. Paint tris split between colours are skipped.
    Returns [(oid, filament, pct_thin, area_mm2, where)]; only multi-filament objects."""
    from shapely import polygons, unary_union, coverage_union_all, area as shapely_area
    main = z.read("3D/3dmodel.model").decode("utf-8")
    items = {m.group(1): _mat(m.group(2)) for m in re.finditer(r'<item objectid="(\d+)"[^>]*?transform="([^"]+)"', main)}
    lw = nozzle * 1.05; cache = {}; out = []
    for m in re.finditer(r'<object id="(\d+)"[^>]*>\s*<components>(.*?)</components>', main, re.S):
        oid = m.group(1); T = items.get(oid, np.eye(4)); o = objs.get(oid, {"meta": {}, "parts": []})
        pfil = {p["id"]: p["meta"].get("extruder") for p in o["parts"]}
        ofil = o["meta"].get("extruder", "1"); groups = {}; painted = False; pieces = []
        for c in re.finditer(r'<component([^>]*)/>', m.group(2)):
            a = dict(re.findall(r'([\w:]+)="([^"]*)"', c.group(1)))
            path = a.get("p:path", "").lstrip("/")
            xml = main if not path else cache.setdefault(path, z.read(path).decode("utf-8"))
            mm = re.search(r'<object id="%s"[^>]*>(.*?)</object>' % a["objectid"], xml, re.S); body = mm.group(1) if mm else ""
            v = np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', body), float).reshape(-1, 3)
            tr = re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"([^>]*)>', body)
            if not tr: continue
            t = np.array([x[:3] for x in tr], int)
            M = T @ (_mat(a["transform"]) if "transform" in a else np.eye(4)); v = v @ M[:3, :3].T + M[:3, 3]
            base = pfil.get(a["objectid"]) or ofil
            fil = []; pt = []
            for x in tr:
                cd = (re.search(r'paint_color="([^"]*)"', x[3]) or [None, ""])[1]
                pt.append(bool(cd))
                if not cd: fil.append(base); continue
                painted = True; s = paint_states(cd)
                fil.append(None if len(s) != 1 else (base if 0 in s else str(next(iter(s)))))
            pieces.append((v[t], np.array(fil, dtype=object), np.array(pt)))
        if len({f for _, F, _ in pieces for f in F if f}) < 2: continue
        allv = np.concatenate([p[0].reshape(-1, 3) for p in pieces]); ctr = (allv.min(0) + allv.max(0)) / 2
        for tri, F, PT in pieces:
            n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); ln = np.linalg.norm(n, axis=1); ok = ln > 1e-9
            nz = np.where(ok, n[:, 2] / np.where(ok, ln, 1), 0)
            for i in np.where(ok & (nz > 0.9))[0]:
                if F[i]: groups.setdefault((F[i], "top z%.1f" % tri[i, :, 2].mean()), []).append(tri[i, :, :2])
            if painted:
                rr = np.hypot(tri[:, :, 0] - ctr[0], tri[:, :, 1] - ctr[1]); R = rr.max() if rr.size else 1
                th = np.unwrap(np.arctan2(tri[:, :, 1] - ctr[1], tri[:, :, 0] - ctr[0]), axis=1)
                for i in np.where(ok & (np.abs(nz) < 0.5) & (rr.mean(1) > 0.6 * R) & PT)[0]:     # painted side art only (relief walls are not art)
                    if F[i]: groups.setdefault((F[i], "side"), []).append(np.c_[th[i] * rr[i].mean(), tri[i, :, 2]])
        res = {}
        for (f, where), tl in groups.items():
            P = polygons(np.array(tl)); P = P[shapely_area(P) > 1e-9]
            try: g = coverage_union_all(P)                       # mesh tris don't overlap: fast
            except Exception: g = unary_union(P)
            g = g.buffer(0.01).buffer(-0.01)
            if g.area < min_area: continue
            kept = g.buffer(-lw / 2, 8).buffer(lw / 2, 8).intersection(g)
            r = res.setdefault(f, [0.0, 0.0, set()]); r[0] += g.area - kept.area; r[1] += g.area; r[2].add(where.split()[0])
        for f, (thin, area, wh) in res.items():
            out.append((oid, f, 100.0 * thin / area, area, "+".join(sorted(wh))))
    return out

def thin_report(path_or_zip, hint="thicken those lines in the art"):
    """[(level, msg)] thin-line verdicts for a 3mf. WARN = ASK the user: thicken or finer nozzle (user decides).
    Used by check_3mf + keychain / holder / can opener / cup builds."""
    z = path_or_zip if isinstance(path_or_zip, zipfile.ZipFile) else zipfile.ZipFile(path_or_zip)
    c = project_settings(z); objs = objects_cfg(model_settings(z)); noz = float(c["nozzle_diameter"][0])
    fix = "0.2" if noz > 0.2 else "finer"; out = []
    for oid, f, pct, ar, wh in thin_features(z, objs, noz):
        msg = "THIN obj %s filament %s: %.0f%% of its %s area (%.0f mm2) narrower than one %.2f mm line (%g nozzle)" % (oid, f, pct, wh, ar, noz * 1.05, noz)
        if pct > 10: out.append(("WARN", msg + ": lines will break up / vanish. ASK the user (they decide): %s, or print with a %s nozzle" % (hint, fix)))
        elif pct > 5: out.append(("WARN", msg + ": some fine detail may drop out. Tell the user: %s or %s nozzle, they decide" % (hint, fix)))
        else: out.append(("PASS", msg))
    return out
