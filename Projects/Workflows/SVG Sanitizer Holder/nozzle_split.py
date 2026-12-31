"""X2D nozzle grouping + flush for holder 3MFs. Imported by holder_optimize.py; as a script: finished X2D 3MFs, in place (user 2026-12-27).
Usage: python -I nozzle_split.py "<file.3mf>" [...] [--dry]
Up to 4 colors: all on the main (Direct Drive) nozzle. More: the smallest non-dark face colors go to the aux (Bowden) nozzle, max 4 per nozzle.
The casing color always stays on main (a whole casing would print on the aux nozzle otherwise).
Flush dark > light raised, never below what the file already flushes. Every plate Manual + the same map. Nothing else changes.
Original -> <folder>/_old/Before Nozzle Split/. Refuses files that are not X2D or already done.
Line per file: NOZZLE_SPLIT <file> main: .. | aux: .. PASS|FAIL <reason>"""
import json, os, re, shutil, sys, zipfile
PS, MS, MM = "Metadata/project_settings.config", "Metadata/model_settings.config", "3D/3dmodel.model"
OLD = "Before Nozzle Split"
class Bad(Exception): pass

def lum(h): return sum(w * int(h[i:i + 2], 16) for w, i in ((.299, 1), (.587, 3), (.114, 5)))
def flush(a, b):
    """mm3 (multiplier 1), going from color a to b. Fits the Ya Comio v5 print (clean white / yellow after black)."""
    d = lum(b) - lum(a)
    if lum(b) > 235 and d > 100: return 700 if d > 220 else 600
    return 500 if d > 170 else 400 if d > 70 else 280
def flush_matrix(col, old=None, mult=None):
    """matrix for both nozzles at multiplier 1. old + mult: the file's own values, never go below what they flush."""
    n = len(col); M = [0 if a == b else flush(col[a], col[b]) for a in range(n) for b in range(n)] * 2
    if old:
        if len(old) != len(M) or len(mult) != 2: raise Bad(f"flush lists sized {len(old)} / {len(mult)} for {n} filaments")
        M = [max(m, round(float(o) * float(mult[i // (n * n)]))) for i, (m, o) in enumerate(zip(M, old))]
    return [str(m) for m in M]

def _obj(ms, end):
    r = [(o, b) for o, b in re.findall(r'<object id="(\d+)">(.*?)</object>', ms, re.S)
         if re.search(r'key="name" value="([^"]* - )?' + end + '"', b.split("<part ", 1)[0])]
    if len(r) != 1: raise Bad(f"need exactly 1 '{end}' object, found {len(r)}")
    return r[0]
def _ext(s, default="1"):
    m = re.search(r'key="extruder" value="(\d+)"', s); return m.group(1) if m else default
def face_areas(z, n):
    """[mm2 of visible top] per filament on the face (the plate's own area includes what the art covers)."""
    mm, ms = z.read(MM).decode("utf-8"), z.read(MS).decode("utf-8"); area = [0.0] * n; o, body = _obj(ms, "Face"); own = _ext(body.split("<part ", 1)[0])
    comps = re.findall(r'<component p:path="/([^"]+)" objectid="(\d+)"', re.search(rf'<object id="{o}"[^>]*>\s*<components>(.*?)</components>', mm, re.S).group(1))
    prts = re.findall(r'<part .*?</part>', body, re.S)
    if len(comps) != len(prts): raise Bad("face parts and meshes do not match")
    for (pth, oid), p in zip(comps, prts):
        b = re.search(rf'<object id="{oid}"[^>]*>\s*<mesh>(.*?)</mesh>', z.read(pth).decode("utf-8"), re.S).group(1)
        V = [tuple(map(float, q)) for q in re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', b)]; top = max(v[2] for v in V); e = int(_ext(p, own)) - 1
        for t in re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', b):
            q = [V[int(i)] for i in t]
            if min(v[2] for v in q) > top - 1e-3: area[e] += abs((q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0])) / 2
    return area
def nozzle_groups(path, col):
    """[1 = main | 2 = aux] per filament. Aux Bowden prints rough and stringy (black, 2026-12-27): only small light face colors go there."""
    n = len(col)
    if n <= 4: return ["1"] * n
    if n > 8: raise Bad(f"{n} filaments: more than 4 per nozzle")
    with zipfile.ZipFile(path) as z:
        area = face_areas(z, n); body = _obj(z.read(MS).decode("utf-8"), "Casing")[1]
        if "paint_color" in "".join(z.read(i).decode("utf-8") for i in z.namelist() if i.endswith(".model")): raise Bad("painted file with more than 4 colors: painted areas are not counted")
    head, *prts = body.split("<part "); cas = {int(_ext(p, _ext(head))) - 1 for p in prts}
    order = sorted(range(n), key=lambda i: (i in cas, lum(col[i]) < 60, area[i])); aux = set(order[:n - 4])
    return ["2" if i in aux else "1" for i in range(n)]

def plate_maps_text(s, mp):
    """model_settings text with the same grouping on every plate (Bambu reads it from the plate, not only from the project)."""
    s, k1 = re.subn(r'(key="filament_map_mode" value=")[^"]*', r"\g<1>Manual", s)
    s = re.sub(r'\s*<metadata key="filament_maps" value="[^"]*"/>', "", s)
    s, k2 = re.subn(r'(\n\s*)(<metadata key="filament_map_mode" value="Manual"/>)', rf'\g<1>\g<2>\g<1><metadata key="filament_maps" value="{" ".join(mp)}"/>', s)
    if not k1 or k1 != k2 or k1 != len(re.findall(r"<plate>", s)): raise Bad("plate nozzle map not set")
    return s
def set_plate_maps(path, mp):
    with zipfile.ZipFile(path) as zi: it = [(i, zi.read(i)) for i in zi.infolist()]
    tmp = path + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zo:
        for i, b in it: zo.writestr(i.filename, plate_maps_text(b.decode("utf-8"), mp).encode("utf-8") if i.filename == MS else b)
    os.replace(tmp, path)

def compare(a, b):
    """only filament map + flush may differ between two 3MFs -> [differences that are not allowed]."""
    ok = {"filament_map", "filament_map_mode", "flush_volumes_matrix", "flush_multiplier"}; out = []
    with zipfile.ZipFile(a) as x, zipfile.ZipFile(b) as y:
        if x.namelist() != y.namelist(): out.append("file list")
        for n in x.namelist():
            p, q = x.read(n), y.read(n)
            if p == q: continue
            if n == PS: p, q = json.loads(p), json.loads(q); out += [f"setting {k}" for k in {*p, *q} if k not in ok and p.get(k) != q.get(k)]
            elif n == MS:
                f = lambda t: re.sub(r'\s*<metadata key="filament_map(s|_mode)" value="[^"]*"/>', "", t.decode("utf-8"))
                if f(p) != f(q): out.append(n)
            else: out.append(n)
    return out

def split(f, dry=False):
    f = os.path.abspath(f); bak = os.path.join(os.path.dirname(f), "_old", OLD, os.path.basename(f))
    if os.path.exists(bak): raise Bad("already done (backup exists)")
    with zipfile.ZipFile(f) as z: infos = z.infolist(); new = {i.filename: z.read(i) for i in infos}
    c = json.loads(new[PS]); col = c["filament_colour"]
    if "X2D" not in str(c.get("printer_model")) or c.get("extruder_type") != ["Direct Drive", "Bowden"]: raise Bad("not an X2D file")
    mp = nozzle_groups(f, col); old, mu = c["flush_volumes_matrix"], c["flush_multiplier"]
    c.update(filament_map=mp, filament_map_mode="Manual", flush_volumes_matrix=flush_matrix(col, old, mu), flush_multiplier=["1"] * len(mu))
    new[PS] = json.dumps(c, indent=4, ensure_ascii=False).encode("utf-8"); new[MS] = plate_maps_text(new[MS].decode("utf-8"), mp).encode("utf-8")
    info = "main: " + " ".join(x for x, m in zip(col, mp) if m == "1") + " | aux: " + (" ".join(x for x, m in zip(col, mp) if m == "2") or "none") + f" | flush max {max(map(int, c['flush_volumes_matrix']))}"
    if len(col) > 4:
        with zipfile.ZipFile(f) as z: info += " | mm2 " + " ".join(f"{x}={a:.0f}" for x, a in zip(col, face_areas(z, len(col))))
    if dry: return info + " dry run, nothing written"
    tmp = os.path.join(os.path.dirname(f), f"_nozzle_tmp_{os.getpid()}.3mf")
    try:
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zo:
            for i in infos: zo.writestr(i, new[i.filename], compress_type=i.compress_type)
        bad = compare(f, tmp)
        if bad: raise Bad(f"more than nozzles + flush changed: {bad[:5]}")
        os.makedirs(os.path.dirname(bak), exist_ok=True); shutil.copy2(f, bak); os.replace(tmp, f)
    finally:
        if os.path.exists(tmp): os.remove(tmp)
    return info

if __name__ == "__main__":
    fs = [a for a in sys.argv[1:] if a != "--dry"]; rc = 0
    if not fs or any(a.startswith("-") for a in fs): sys.exit(__doc__)
    for f in fs:
        try: print(f"NOZZLE_SPLIT {os.path.basename(f)} {split(f, '--dry' in sys.argv)} PASS", flush=True)
        except Bad as e: rc = 1; print(f"NOZZLE_SPLIT {os.path.basename(f)} FAIL {e}", flush=True)
    sys.exit(rc)
