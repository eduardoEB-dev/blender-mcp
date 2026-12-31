import os, sys, time, zipfile
sys.path.insert(0, r"G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize")
import tmf_common as tc
F = r"G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\GB Girl White x11_a1mini_optimized.3mf"
ms = zipfile.ZipFile(F).read("Metadata/model_settings.config").decode("utf-8")
print(F, "| saved", time.strftime("%Y-%m-%d %H:%M", time.localtime(os.path.getmtime(F))))
for n, name, ids in tc.plates(ms): print("plate %d: '%s' (%d parts)" % (n, name, len(ids)))
print("NAMES BAD" if tc.bad_plate_names(ms) else "NAMES OK")
