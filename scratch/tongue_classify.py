import bpy,bmesh,numpy as np
from mathutils.bvhtree import BVHTree
D=bpy.data.objects['PlushDog']; T=bpy.data.objects['PlushTongue']; bm=bmesh.new();bm.from_mesh(D.data);bm.transform(D.matrix_world);bv=BVHTree.FromBMesh(bm)
b=bmesh.new();b.from_mesh(T.data);b.transform(T.matrix_world);b.normal_update()
g={f: (lambda h:h[3]<0.05 and h[1].dot(f.normal)<0)(bv.find_nearest(f.calc_center_median())) for f in b.faces}
for z in [185,186,187,188]:
 print(z,'skin area',sum(f.calc_area() for f in b.faces if not g[f] and f.calc_center_median().z>z),'glue area',sum(f.calc_area() for f in b.faces if g[f] and f.calc_center_median().z>z))
print('glue',sum(g.values()),'interior',sum(all(g[f] for f in v.link_faces) for v in b.verts))
bm.free();b.free()
