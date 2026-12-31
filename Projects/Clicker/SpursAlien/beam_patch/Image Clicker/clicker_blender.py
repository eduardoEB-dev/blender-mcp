"""Blender half of clicker.py (flat face from an SVG set). Called by clicker.py, never by hand.

Builds: Face (plate + one part per color, keycap socket in the back) + Body (cup, switch hole, loop, logo).
Writes: Work/<name>_mesh.json (print orientation), STL/, Images/preview_*.png, <Base>.blend (unless dry run).
"""
import bpy, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clicker_bl as B
from mathutils import Vector

J = json.load(open(sys.argv[sys.argv.index("--") + 1]))
NAME, BASE, OUT = J["name"], J["base"], J["out"]
HEX, FIL, OUTL = J["hex"], J["filaments"], J["outline"]
z = J["z"]; T = J["face_t"]; DOWN = J["face_dir"] == "down"
B.reset()
asm = B.coll("Assembled")

# ---------- face (local frame: z 0 = back) ----------
ti = T - J["inlay"] if DOWN else T
base = B.slab("Face", J["core"], 0.0, ti, HEX[OUTL])
face = [base]; COL = {"Face": OUTL}
for c in FIL:
    if c not in J["colors"]: continue
    cj = J["colors"][c]; nm = f"{c} art" if c == OUTL else c
    o = B.slab(nm, cj["tris"], ti, T if DOWN else T + cj["h"], HEX[c]); face.append(o); COL[o.name] = c
B.socket_cut(base, J, 0.0)
for o in face: o.location.z = z["back_rest"]; B.link(o, asm)
body = B.build_body(J, HEX[J["body_color"]]); B.link(body, asm)
bpy.context.view_layer.update()

# ---------- checks ----------
ok = B.body_probes(J, body) & B.socket_probes(base, J, z["back_rest"])
for o in face[1:]:
    lo = min((o.matrix_world @ v.co).z for v in o.data.vertices)
    print(f"@@ probe {o.name} on the face plate: z0 {lo - z['back_rest']:.3f} {'OK' if abs(lo - z['back_rest'] - ti) < 1e-3 else 'FAIL'}")
recs = []
for o in face + [body]:
    B.finalize(o)
    nm, vol, sh = B.bm_stats(o); dg = B.degenerate(o)
    print(f"@@ part {o.name}: tris {len(o.data.polygons)} vol {vol:.1f} mm3 shells {sh} nonmanifold {nm} degenerate {dg}")
    if vol <= 0: print(f"@@ probe {o.name} volume: {vol:.1f} FAIL")
    recs.append(B.part_record(o, "Body" if o is body else "Face", J["body_color"] if o is body else COL[o.name], flip=(o is not body and DOWN)))
B.place_print(recs)
for r in recs:
    r["nonmanifold"] = 0
json.dump({"parts": recs}, open(os.path.join(OUT, "Work", f"{NAME}_mesh.json"), "w"))

# ---------- print copies (hidden in renders) + STLs ----------
prc = B.coll("Print")          # objects hidden one by one (run_blend skips hide_render parts)
prints = []
gap = 6.0
fw = max(v[0] for r in recs if r["object"] == "Face" for v in r["vertices"])
for r in recs:
    me = bpy.data.meshes.new("P " + r["name"]); me.from_pydata([Vector(v) for v in r["vertices"]], [], r["triangles"]); me.update()
    o = bpy.data.objects.new("Print " + r["name"], me); B.link(o, prc); o.hide_render = True
    o.location.x = -fw - gap / 2 if r["object"] == "Face" else fw * 0 + gap / 2 + max(v[0] for v in r["vertices"])
    B.set_mat(o, r["name"], HEX[r["color"]]); prints.append((r["object"], o))

def export(objs, fn):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.wm.stl_export(filepath=os.path.join(OUT, "STL", fn), export_selected_objects=True, apply_modifiers=True)
fo = [o for k, o in prints if k == "Face"]; bo = [o for k, o in prints if k == "Body"]
for o in fo: export([o], f"{BASE} - Face {o.name[6:]}.stl")
export(fo, f"{BASE} - Face All.stl"); export(bo, f"{BASE} - Body.stl")

# ---------- previews ----------
cam = B.setup_render(); img = os.path.join(OUT, "Images")
prox = B.switch_proxy(J, asm)
for o in prox: o.hide_render = True
asmo = face + [body]
B.shot(cam, asmo, os.path.join(img, "preview_front.png"), (0, 0, -1), 1.15)
B.shot(cam, asmo, os.path.join(img, "preview_angle.png"), (0.45, 0.65, -0.6), 1.35)
B.shot(cam, [body], os.path.join(img, "preview_bottom.png"), (0, 0, 1), 1.2)
for o in prox: o.hide_render = False
cut = B.section_copy(asmo + prox, J["center"][1])
B.shot(cam, cut, os.path.join(img, "preview_section.png"), (0.25, 1, -0.12), 1.25)
for o in cut: bpy.data.objects.remove(o, do_unlink=True)
for o in prox: o.hide_render = True
for _, o in prints: o.hide_render = False
B.shot(cam, [o for _, o in prints], os.path.join(img, "preview_print.png"), (0.3, 0.5, -0.8), 1.3)
for _, o in prints: o.hide_render = True
print("  previews: " + ", ".join(sorted(f for f in os.listdir(img) if f.startswith("preview_"))))

if J.get("save_blend"):
    for o in list(bpy.data.objects):
        if o.name == "Cam": bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{BASE}.blend"))
    print(f"  Saved {os.path.join(OUT, BASE + '.blend')}")
print("BL DONE" if ok else "BL DONE (probe FAIL above)")
