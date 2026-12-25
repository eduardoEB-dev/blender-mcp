# Read-only dry run of export_chubbybeagle_current.py mapping in the live file: source resolution + destination paths. Writes nothing.
import bpy, re, os
from pathlib import Path
src = Path(r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\export_chubbybeagle_current.py").read_text()
g = src[src.index("groups={"):src.index("exec((P.parent")]
ns = {}; exec(g, ns); groups = ns["groups"]
OUT = Path(r"G:\Blender\blender-mcp\Projects\SnoopyCandle\STL\ChubbyBeagle\Current_Parts")
print("current file:", bpy.data.filepath, "| exporter asserts SnoopyCandle_V4.blend")
print("default OUT:", OUT, "| drive D: exists:", os.path.exists("G:\\"), "| OUT exists:", OUT.exists())
for grp, parts in groups.items():
    for label, name in parts.items():
        o = bpy.data.objects.get(name)
        dst = OUT / grp / (label + ".stl")
        info = "MISSING" if o is None else "v%d %s colls=%s loc=(%.1f,%.1f,%.1f) scale=%.3f" % (len(o.data.vertices) if o.type == 'MESH' else -1, "hidden" if o.hide_get() else "shown", [c.name for c in o.users_collection], *o.matrix_world.translation, o.matrix_world.to_scale()[0])
        v5 = bpy.data.objects.get("V5_" + label)
        print("%-11s %-14s <- %-38s %s | exists=%s%s" % (grp, label, name, info, dst.exists(), (" | V5_%s also present (v%d)" % (label, len(v5.data.vertices))) if v5 and v5.type == 'MESH' and name != v5.name else ""))
for extra in ["export_manifest.json", "README.txt"]:
    print("meta", OUT / extra, "exists=", (OUT / extra).exists())
