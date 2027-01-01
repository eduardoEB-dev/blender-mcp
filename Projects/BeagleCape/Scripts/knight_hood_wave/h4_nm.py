import bpy,bmesh
from mathutils import Vector
C=Vector((423.5,20.5,96.6))
me=bpy.data.objects['TMP_W2'].data;bm=bmesh.new();bm.from_mesh(me)
es=[e for e in bm.edges if len(e.link_faces)>2 and (e.verts[0].co-C).length<15]
for e in es[:12]:print([round(x,2) for x in e.verts[0].co],round(e.calc_length(),2),len(e.link_faces),[f.select for f in e.link_faces])
dup=0
import collections
k=collections.Counter(tuple(sorted(v.index for v in f.verts)) for f in bm.faces);print('dup faces',sum(c>1 for c in k.values()))
