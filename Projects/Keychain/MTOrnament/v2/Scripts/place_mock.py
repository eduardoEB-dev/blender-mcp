"""Apply place.json as object transforms (meshes stay home). Saves only if SAVE=1 arg."""
import bpy, json, os, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]
P = json.load(open(os.path.join(r"G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\v2\Scripts", "place.json")))
for n, d in P.items(): bpy.data.objects[n].location = d["loc"]
o = bpy.data.objects["Bow"]; m = o.data
co = np.empty(len(m.vertices)*3); m.vertices.foreach_get("co", co); co = co.reshape(-1,3)
print("@@ bow y", co[:,1].min(), co[:,1].max())
for xs in [(-140,-125),(-125,-115),(-115,-105),(-105,-95),(-95,-80)]:
    s = (co[:,0]>=xs[0])&(co[:,0]<xs[1])
    print(f"@@ bow x {xs}: y {co[s,1].min():.1f}..{co[s,1].max():.1f}, z {co[s,2].min():.1f}..{co[s,2].max():.1f}")
if "SAVE=1" in a: bpy.ops.wm.save_mainfile(); print("@@ saved")
