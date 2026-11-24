import bpy, bmesh, numpy as np
from mathutils.bvhtree import BVHTree
D=bpy.data.objects['PlushDog']; MW=D.matrix_world
bm=bmesh.new(); bm.from_mesh(D.data); bm.transform(MW); bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table()
# foot meshes at seated position
tr=[]
for n in ('PlushFootL','PlushFootR'):
    o=bpy.data.objects[n]; M=o.matrix_world.copy(); M.translation=__import__('mathutils').Vector(o['seated_loc'])
    b2=bmesh.new(); b2.from_mesh(o.data); b2.transform(M); tr.append(BVHTree.FromBMesh(b2)); b2.free()
glue=np.array([min(t.find_nearest(f.calc_center_median())[3] for t in tr)<0.05 for f in bm.faces])
zc=np.array([f.calc_center_median().z for f in bm.faces])
print('glue faces',glue.sum(),'glue z',zc[glue].min().round(1),zc[glue].max().round(1))
skin_low=zc[~glue]; print('lowest non-glue body face z',skin_low.min().round(2))
# seam verts: verts touching glue and non-glue faces
sv=[v for v in bm.verts if len({glue[f.index] for f in v.link_faces})==2]
sz=np.array([v.co.z for v in sv]); sx=np.array([v.co.x for v in sv])
for side,m in (('L',sx<240.7),('R',sx>=240.7)): print('seam',side,'z min/p10/p50/max',np.percentile(sz[m],[0,10,50,100]).round(1))
# non-glue skin below z thresholds
for zp in (24.4,26,28,30,32,35,38,40):
    print('z',zp,'skin area below',round(sum(f.calc_area() for f in bm.faces if not glue[f.index] and f.calc_center_median().z<zp)),'mm2')
bm.free()
# section area of full original (body+feet seated) at planes
import bpy
