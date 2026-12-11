"""Work/tripo_labels.npz -> material slots on NP5_Elf (7 filaments + rim). Geometry untouched, texture material kept in the file. Run via bx.py."""
import bpy, numpy as np
W = "G:/Blender/blender-mcp/Projects/NPMixUp/Work/"; o = bpy.data.objects["NP5_Elf"]; me = o.data
L = np.load(W + "tripo_labels.npz")["L"]; P = np.load(W + "tripo_color_in.npz")["P"]; assert len(P) == len(L) and P.max() + 1 == len(me.polygons)
COL = [("Green", "0E8A34"), ("Red", "D01423"), ("HairBrown", "7A3B18"), ("Skin", "F2BC8C"), ("White", "F5F5F5"), ("Black", "0A0A0A"), ("Gold", "F2B418"), ("Rim", "0A0A0A")]
lin = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
for m in me.materials:
    if m and m.name.startswith("tripo_material"): m.use_fake_user = True
me.materials.clear()
for n, hx in COL:
    m = bpy.data.materials.get("NP5_" + n) or bpy.data.materials.new("NP5_" + n); c = tuple(lin(int(hx[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (1,); c = (.011, .023, .112, 1) if n == "Rim" else c; m.diffuse_color = c   # ledge = navy like the backing (user 2026-12-09)
    if m.node_tree is None: m.use_nodes = True
    for q in m.node_tree.nodes:
        if q.type == "BSDF_PRINCIPLED": q.inputs["Base Color"].default_value = c; q.inputs["Roughness"].default_value = .55
    me.materials.append(m)
mi = np.zeros(len(me.polygons), "i4"); mi[P] = L.astype("i4") - 1; me.polygons.foreach_set("material_index", mi); me.update()
print("APPLIED", np.bincount(mi, minlength=8).tolist())
