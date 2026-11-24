# Raycast grids on RemixHead for SVG color parts (same charts as gimp-mcp make_svgs: eyes = ortho along eye normal, up +Z;
# smile = cylinder around Y through (0,*,ZC)). Saves npz to svgparts/. Run in live Blender.
import bpy, numpy as np, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
OUT = bpy.path.abspath("//../Scripts/svgparts")
o = bpy.data.objects["RemixHead"]; dg = bpy.context.evaluated_depsgraph_get()
bvh = BVHTree.FromObject(o, dg)
PX = 0.05
def grid(fn, c, d, hs):
    d = np.array(d) / np.linalg.norm(d); up = np.array([0, 0, 1.]); u = np.cross(up, d); u /= np.linalg.norm(u); w = np.cross(d, u)
    us = np.arange(-hs, hs, PX); P = np.full((len(us), len(us), 3), np.nan); N = P.copy(); dv = Vector(d)
    for i, ww in enumerate(us):
        for j, uu in enumerate(us):
            h = bvh.ray_cast(Vector(c + u * uu + w * ww - d * 40), dv)
            if h[0] is not None: P[i, j] = h[0][:]; N[i, j] = h[1][:]
    np.savez(os.path.join(OUT, fn), P=P, N=N, d=d, u=u, w=w, c=c)
for nm, c in (("eL", (-30.5, -33.0, 179.0)), ("eR", (30.5, -33.0, 179.0))):
    c = np.array(c); h = bvh.find_nearest(Vector(c)); n = np.array(h[1][:])
    sm = Vector()
    for k in range(-6, 7, 2):
        for m in range(-6, 7, 2):
            hh = bvh.find_nearest(Vector(c) + Vector((0, k, m)) * 1.0)
            sm += hh[1]
    grid("z_" + nm, np.array(h[0][:]), -np.array(sm.normalized()[:]), 16.0)
ZC, RR, DS = 135.0, 35.0, 0.1
ys = np.arange(-65, 5, DS); th = np.radians(np.arange(-115, 115, np.degrees(DS / RR)))
P = np.full((len(ys), len(th), 3), np.nan); N = P.copy()
for j, t in enumerate(th):
    r = Vector((np.sin(t), 0, -np.cos(t)))
    for i, y in enumerate(ys):
        h = bvh.ray_cast(Vector((0, y, ZC)) + r * 150, -r)
        if h[0] is not None: P[i, j] = h[0][:]; N[i, j] = h[1][:]
np.savez(os.path.join(OUT, "cyl"), P=P, N=N, ys=ys, th=th, zc=ZC)
print("cast done")
