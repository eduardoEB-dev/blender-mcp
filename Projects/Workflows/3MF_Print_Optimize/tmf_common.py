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
