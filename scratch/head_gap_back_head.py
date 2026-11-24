import bpy,bmesh
from mathutils.bvhtree import BVHTree
o=bpy.context.object; b=bmesh.from_edit_mesh(o.data); t=BVHTree.FromBMesh(b)
for x in range(475,497):
    row=[]
    for y in [round(57.133-(x-480.84)*.43-k,3) for k in [0,.25,.75,1.5,2.5,4]]:
        hit=t.ray_cast((x,y,270),(0,0,-1),17)[0]
        row.append(round(hit.z,3) if hit else None)
    print(x,row)
for v in [v for v in b.verts if v.select and v.co.x>485.4][:4]:
 for f in v.link_faces:
    print('FACE',f.normal.z,len(f.verts),[tuple(round(a,2) for a in u.co) for u in list(f.verts)[:10]])
