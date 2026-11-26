# Shared Bambu Studio 3mf reading: settings, plates, objects/parts, world-space meshes.
import zipfile, json, re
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
