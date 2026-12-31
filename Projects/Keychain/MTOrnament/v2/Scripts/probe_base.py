import bpy, numpy as np, sys
o = bpy.data.objects["Base"]; m = o.data
co = np.empty(len(m.vertices)*3); m.vertices.foreach_get("co", co); co = co.reshape(-1,3)
n = np.empty(len(m.vertices)*3); m.vertices.foreach_get("normal", n); n = n.reshape(-1,3)
print("@@ y range", co[:,1].min(), co[:,1].max())
r = np.hypot(co[:,0], co[:,2]-50)
for lo,hi in [(0,10),(10,20),(20,30),(30,40),(40,44),(44,46),(46,48),(48,50),(50,52)]:
    s = (r>=lo)&(r<hi)&(n[:,1]<-0.7)
    if s.any(): print(f"@@ front r {lo}-{hi}: y p5 {np.percentile(co[s,1],5):.3f} p50 {np.median(co[s,1]):.3f} p95 {np.percentile(co[s,1],95):.3f} n {s.sum()}")
    s = (r>=lo)&(r<hi)&(n[:,1]>0.7)
    if s.any(): print(f"@@ back  r {lo}-{hi}: y p5 {np.percentile(co[s,1],5):.3f} p50 {np.median(co[s,1]):.3f} p95 {np.percentile(co[s,1],95):.3f}")
# disc centre: fit circle to outer silhouette below loop
z = co[:,2]; s = z < 95
print("@@ x range disc", co[s,0].min(), co[s,0].max(), "z min", z.min(), "z max disc-ish", z[np.abs(co[:,0])>20].max())
