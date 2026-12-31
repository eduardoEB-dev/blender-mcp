"""Render scenes of a thin-face holder, made from the finished 3MF + the old casing_v2 render scene (Job B, 2026-12-28).
Usage: python -I thin_scene.py "<finished X2D .3mf>" "<Ad Images\\...\\casing_v2>" "<new output folder>"
Face parts (paint split off), Tab and casing come from the 3MF; bottle, cap, position, theme and cameras stay as in the old scene / spec.
Writes render_views.blend, render_pair.blend, spec_views.json, spec_pair.json (refuses to overwrite). Next: run_blend.py on both.
A modifier part on the casing with its own color (Providence cross) becomes a colored mark flush on the glue side.
Only reads the 3MF and the old folder. Lines: PARTS / ASSIGN / FIT / DONE / ERROR."""
import json, os, re, subprocess, sys, tempfile, zipfile
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"; GAP = 14.0   # mm between the pair copies, as prep_holder_render.py
RENDER_ONLY = ("Bottle", "Bottle cap", "Bottle anchor")
try: import bpy
except ImportError: bpy = None

def blender_side():
    import math
    from mathutils import Matrix, Vector
    data, views, pair = sys.argv[sys.argv.index("--") + 1:]; D = json.load(open(data, encoding="utf-8"))
    def bounds(obs):
        p = [o.matrix_world @ v.co for o in obs for v in o.data.vertices]
        return Vector([min(q[i] for q in p) for i in range(3)]), Vector([max(q[i] for q in p) for i in range(3)])
    ob = bpy.data.objects; ol, oh = bounds([ob["Body"]]); cl, ch = bounds([ob["Casing assembly"]])
    for o in list(ob):
        if o.name not in RENDER_ONLY: ob.remove(o, do_unlink=True)
    def add(name, V, T):
        me = bpy.data.meshes.new(name); me.from_pydata(V, [], T); me.validate(); o = ob.new(name, me); bpy.context.scene.collection.objects.link(o); return o
    # face print pose (x, y, z up) -> upright (x, -z, y); casing prints turned over: (x, z, -y)
    B = D["face"]["Body"]["V"]; dx, dz = ol.x - min(v[0] for v in B), ol.z - min(v[1] for v in B)
    face = [add(n, [(v[0] + dx, -v[2], v[1] + dz) for v in p["V"]], p["T"]) for n, p in D["face"].items()]
    C = D["casing"]; ex, ez, z0 = cl.x - min(v[0] for v in C["V"]), ch.z + min(v[1] for v in C["V"]), min(v[2] for v in C["V"])
    cas = add("Casing assembly", [(v[0] + ex, v[2] - z0, -v[1] + ez) for v in C["V"]], C["T"])
    for n, p in D["marks"].items():      # modifier on the casing: 0.02 proud of the glue side so it shows as a printed color
        add(n, [(v[0] + ex, max(v[2] - z0, -0.02), -v[1] + ez) for v in p["V"]], p["T"])
    bpy.context.view_layer.update(); nl, nh = bounds([ob["Body"]]); kl, kh = bounds([cas])
    err = max(abs(a - b) for a, b in ((nl.x, ol.x), (nh.x, oh.x), (nl.z, ol.z), (nh.z, oh.z), *zip(kl, cl), *zip(kh, ch)))
    # grooves of face and casing must sit opposite each other (glue plane y = 0)
    fd = max((-v.co.y for v in ob["Body"].data.vertices if 0.3 < -v.co.y < nh.y - nl.y - 0.05), default=0)      # groove depth
    if not fd: print("ERROR no groove in the face"); return
    g = lambda o, s: sorted({(round(v.co.x, 1), round(v.co.z, 1)) for v in o.data.vertices if abs(s * v.co.y - fd) < 0.02})
    a, b = g(ob["Body"], -1), g(cas, 1); print(f"GROOVE depth {fd:.2f}, bottoms face {a} casing {b}")
    if any(min((abs(p[0] - q[0]) + abs(p[1] - q[1]) for q in b), default=9) > 0.25 for p in a): print("ERROR grooves do not line up"); return
    if err > 0.05: print("ERROR fit"); return
    lo, hi = bounds(list(ob)); print("BOUNDS", [round(x, 1) for x in lo], [round(x, 1) for x in hi], sorted(o.name for o in ob))
    bpy.ops.wm.save_as_mainfile(filepath=views, copy=True)
    cx, cy, w = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2, hi.x - lo.x
    turn = Matrix.Translation((cx + w + GAP, cy, 0)) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation((-cx, -cy, 0))
    for o in list(ob):
        c = o.copy(); c.name = o.name + " back"; bpy.context.scene.collection.objects.link(c); c.matrix_world = turn @ o.matrix_world
    bpy.ops.wm.save_as_mainfile(filepath=pair, copy=True); print("DONE blend")

def main():
    if len(sys.argv) != 4: sys.exit(__doc__)
    sys.path.insert(0, r"G:\gimp-mcp\Scripts"); from prep_holder_render import decode_paint
    f, old, out = map(os.path.abspath, sys.argv[1:]); names = ("render_views.blend", "render_pair.blend", "spec_views.json", "spec_pair.json")
    for n in names:
        if not os.path.isfile(os.path.join(old, n)): sys.exit(f"ERROR: missing {os.path.join(old, n)}")
        if os.path.exists(os.path.join(out, n)): sys.exit(f"ERROR: {os.path.join(out, n)} exists; never overwrite")
    z = zipfile.ZipFile(f); main_ = z.read("3D/3dmodel.model").decode(); ms = z.read("Metadata/model_settings.config").decode()
    face, casing, assign, painted, marks = {}, None, {}, {}, {}
    for m in re.finditer(r'<object id="(\d+)"[^>]*>\s*<components>(.*?)</components>', main_, re.S):
        s = re.search(rf'<object id="{m.group(1)}">.*?</object>', ms, re.S).group(0); own = re.search(r'key="extruder" value="(\d+)"', s.split("<part")[0]).group(1)
        parts = re.findall(r'<part id="\d+".*?</part>', s, re.S); comps = re.findall(r"<component [^>]*>", m.group(2))
        if len(parts) != len(comps): sys.exit("ERROR: parts and meshes do not match")
        isface = any('key="name" value="Body"' in p for p in parts)
        for k, (p, c) in enumerate(zip(parts, comps)):       # settings order = component order (part ids can restart per object)
            name = re.search(r'key="name" value="([^"]+)"', p).group(1); e = int((re.findall(r'key="extruder" value="(\d+)"', p) or [own])[0])
            at = dict(re.findall(r'([\w:]+)="([^"]*)"', c)); t = [float(x) for x in at["transform"].split()]
            mod = 'subtype="modifier_part"' in p
            if t[:9] != [1, 0, 0, 0, 1, 0, 0, 0, 1] and not mod: sys.exit(f"ERROR: {name} is rotated or scaled")
            body = re.search(rf'<object id="{at["objectid"]}"[^>]*>(.*?)</object>', z.read(at["p:path"].lstrip("/")).decode(), re.S).group(1)
            V = [[float(q) + d for q, d in zip(v, t[9:])] for v in re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', body)]
            if mod:
                if isface: sys.exit(f"ERROR: modifier {name} on the face")
                raw = [[float(q) for q in v] for v in re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', body)]
                marks[f"Mark {name}"] = {"V": [[sum(v[i] * t[3 * i + x] for i in range(3)) + t[9 + x] for x in range(3)] for v in raw],
                                         "T": [[int(q) for q in v] for v in re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', body)]}
                assign[f"Mark {name}"] = e; continue
            T, leaf = [], {}
            for tr in re.findall(r"<triangle [^>]*>", body):
                q = dict(re.findall(r'(\w+)="([^"]*)"', tr)); ids = [int(q[x]) for x in ("v1", "v2", "v3")]
                if "paint_color" not in q: T.append(ids); continue
                for bc, st in decode_paint(q["paint_color"]): leaf.setdefault(st, []).append([[sum(w[i] * V[ids[i]][x] for i in range(3)) for x in range(3)] for w in bc])
            if not isface:
                if k == 0: casing = {"V": V, "T": T}; assign["Casing"] = e
                continue                                     # bars are hidden in the glued joint
            face[name] = {"V": V, "T": T}; assign[name] = e
            for st, tris in leaf.items():
                idx, F = {}, []
                for tri in tris:
                    i = [idx.setdefault(tuple(round(x, 4) for x in p), len(idx)) for p in tri]
                    if len(set(i)) == 3: F.append(i)
                face[f"{name} paint{st}"] = {"V": list(idx), "T": F}; painted[f"{name} paint{st}"] = st or e
    if "Tab" not in face or casing is None: sys.exit(f"ERROR: not a thin holder file: {list(face)}")
    nf = len(json.loads(z.read("Metadata/project_settings.config"))["filament_colour"])
    new = {"Bottle cap": nf + 2, "Bottle": nf + 1, **painted, **assign}; print("PARTS", {n: len(p["T"]) for n, p in face.items()})
    os.makedirs(out, exist_ok=True)
    for n in names[2:]:
        sp = json.load(open(os.path.join(old, n))); diff = {k: (v, new.get(k)) for k, v in sp["assign"].items() if new.get(k) != v}
        print("ASSIGN", n, "same colors as before" if not diff else f"CHANGED (old, new) {diff}", "| new parts:", [k for k in new if k not in sp["assign"]])
        sp["assign"] = new; json.dump(sp, open(os.path.join(out, n), "w"), indent=1)
    d = os.path.join(tempfile.mkdtemp(prefix="thin_scene_"), "data.json"); json.dump({"face": face, "casing": casing, "marks": marks}, open(d, "w", encoding="utf-8"))
    r = subprocess.run([BLENDER, "-b", os.path.join(old, names[0]), "--python", os.path.abspath(__file__), "--", d, os.path.join(out, names[0]), os.path.join(out, names[1])], capture_output=True, text=True)
    print("\n".join(x for x in r.stdout.splitlines() if x.startswith(("FIT", "GROOVE", "BOUNDS", "DONE", "ERROR"))))
    if "DONE blend" not in r.stdout: sys.exit(f"ERROR: blender failed\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}")

if bpy: blender_side()
elif __name__ == "__main__": main()
