BAND=3.0; BANDW=4.5; GS=0.6; RELAX=8; RING=5.0; H=0.5; LAM=0.5; DRY=False
exec(open("G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/nose_socket_work/seal.py", encoding="utf-8").read())
import bmesh, math
B = bmesh.new(); B.from_mesh(bpy.data.objects[DST].data); B.normal_update()
B0 = bmesh.new(); B0.from_mesh(bpy.data.objects[SRC].data)
from mathutils.kdtree import KDTree
kd0 = KDTree(len(B0.verts))
for v in B0.verts: kd0.insert(v.co, v.index)
kd0.balance()
isnew = {v: kd0.find(v.co)[2] > 1e-6 for v in B.verts}
def pol(p):
    c = fr(p); return "phi %4.0f rho %5.2f z %5.2f" % (math.degrees(math.atan2(c[1], c[0])), math.hypot(c[0], c[1]), c[2])
for e in B.edges:
    if len(e.link_faces) != 2: continue
    a = math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0))
    c = (e.verts[0].co + e.verts[1].co) / 2; cc = fr(c)
    if math.hypot(cc[0], cc[1]) < 22 and abs(cc[2]) < 8 and a > 12:
        kind = sum(isnew[v] for f in e.link_faces for v in f.verts)
        print("EDGE %5.1f deg  %s  newverts %d len %.3f" % (a, pol(c), kind, e.calc_length()))
for f in B.faces:
    if any(isnew[v] for v in f.verts):
        p = [v.co for v in f.verts]; m = min(math.degrees((p[(i+1)%3]-p[i]).angle(p[(i+2)%3]-p[i], 0)) for i in range(3))
        if m < 8: print("SLIVER min angle %.1f %s area %.4f" % (m, pol(f.calc_center_median()), f.calc_area()))
