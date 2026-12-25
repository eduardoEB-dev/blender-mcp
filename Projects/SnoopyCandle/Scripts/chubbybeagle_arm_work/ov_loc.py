import bpy, bmesh, math
from mathutils.bvhtree import BVHTree
o=bpy.data.objects['PlushDog']; bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
arms=[]
for n in ('PlushArmR','PlushArmL'):
    a=bpy.data.objects[n]; b=bmesh.new(); b.from_mesh(a.data); b.transform(a.matrix_world); arms.append(BVHTree.FromBMesh(b)); b.free()
s=math.sin(math.radians(60)); tot={}
for f in bm.faces:
    c=f.calc_center_median()
    if f.normal.z<-s and 45.3<c.z<120:
        k='arm glue face' if min(t.find_nearest(c)[3] for t in arms)<0.3 else f'skin x{int(c.x//20*20)} y{int(c.y//20*20)} z{int(c.z//20*20)}'
        tot[k]=tot.get(k,0)+f.calc_area()
for k,v in sorted(tot.items(),key=lambda x:-x[1])[:8]: print(k,round(v))
