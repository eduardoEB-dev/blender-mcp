"""Ribbon only (2026-12-09): clean red ribbon, no text/stars/swoosh, flat back h 19.3. Blender only (no export).
NP_Ribbon = Hrib heightfield solid ∩ ribbon outline prism (Work/ribbon_prism.json), placed beside the scene (+OFFSET_X) to view stand-alone.
Run after banner_masks.py + banner_heightfield.py."""
import bpy, bmesh, math, json, numpy as np
from mathutils import Matrix
W = r"G:\Blender\blender-mcp\Projects\NPMixUp\Work"
exec(open(r"G:\Blender\blender-mcp\Projects\NPMixUp\Scripts\build_banner_hf.py").read().split("for n in (\"NP_Banner\",")[0])   # reuse T, hf_solid, prism, boolean, report
OFFSET_X = 480.0
RP = json.load(open(W + "/ribbon_prism.json"))
for n in [o.name for o in bpy.data.objects if o.name.startswith("_cut") or o.name.startswith("_hf") or o.name == "NP_Ribbon"]:
    bpy.data.objects.remove(bpy.data.objects[n])
cut = prism("_cut_ribbon", RP["polys"], RP["y0"], RP["y1"])
rib = hf_solid("_hf_rib", HF["Hrib"]); boolean(rib, cut, "INTERSECT"); rib.name = "NP_Ribbon"
bpy.data.objects.remove(cut)
rib.data.transform(Matrix.Translation((OFFSET_X, 0, 0)))
rib.color = (0.78, 0.06, 0.18, 1)
mat = bpy.data.materials.get("NP_Red") or bpy.data.materials.new("NP_Red"); mat.diffuse_color = (0.78, 0.06, 0.18, 1)
rib.data.materials.clear(); rib.data.materials.append(mat)
print(report(rib), "dims", tuple(round(d, 1) for d in rib.dimensions))
