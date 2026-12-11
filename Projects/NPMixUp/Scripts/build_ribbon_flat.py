"""Ribbon flat (2026-12-09, user): front faces replaced by one flat plane at h FRONT_H (panel median), flat back h 19.3 -> uniform 6.1 mm slab.
Outline = Work/ribbon_prism.json. Placed beside scene (+OFFSET_X) like NP_Ribbon. Previous curved version kept hidden as NP_Ribbon_curved. Blender only."""
import bpy, json
from mathutils import Matrix
exec(open(r"G:\Blender\blender-mcp\Projects\NPMixUp\Scripts\build_banner_hf.py").read().split("for n in (\"NP_Banner\",")[0])   # T, prism, report
OFFSET_X, FRONT_H, BACK_H = 480.0, 25.4, 19.3
RP = json.load(open(r"G:\Blender\blender-mcp\Projects\NPMixUp\Work\ribbon_prism.json"))
old = bpy.data.objects.get("NP_Ribbon")
if old and "NP_Ribbon_curved" not in bpy.data.objects: old.name = "NP_Ribbon_curved"; old.hide_set(True)
elif old: bpy.data.objects.remove(old)
rib = prism("NP_Ribbon", RP["polys"], -FRONT_H, -BACK_H)
rib.data.transform(Matrix.Translation((OFFSET_X, 0, 0)))
mat = bpy.data.materials.get("NP_Red") or bpy.data.materials.new("NP_Red"); mat.diffuse_color = (0.78, 0.06, 0.18, 1)
rib.data.materials.clear(); rib.data.materials.append(mat); rib.color = (0.78, 0.06, 0.18, 1)
print(report(rib), "dims", tuple(round(d, 2) for d in rib.dimensions))
