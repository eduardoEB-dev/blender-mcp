import bpy, sys, numpy as np
n = sys.argv[sys.argv.index("--") + 2]; m = bpy.data.objects[n].data
co = np.empty(len(m.vertices)*3); m.vertices.foreach_get("co", co); co = co.reshape(-1,3)
x0, x1 = co[:,0].min(), co[:,0].max()
for k in range(8):
    s = (co[:,0] >= x0 + k*(x1-x0)/8) & (co[:,0] < x0 + (k+1)*(x1-x0)/8)
    print(f"@@ {n} x slice {k}: y {co[s,1].min():.1f}..{co[s,1].max():.1f}  z {co[s,2].min():.1f}..{co[s,2].max():.1f}")
