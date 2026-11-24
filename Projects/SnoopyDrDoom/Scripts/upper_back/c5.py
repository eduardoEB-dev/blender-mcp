import bpy,json,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
o=bpy.data.objects["Original_DogKnight"];M=o.matrix_world
import bmesh
bm=bmesh.new();bm.from_mesh(o.data);bm.transform(M)
bvh=BVHTree.FromBMesh(bm)
Mi=M.inverted()
c=Vector((201.4,4.3));d=Vector((9.3,36.6)).normalized();n=Vector((d.y,-d.x))
out={}
for ti in range(-180,180,1):
    t=math.radians(ti);u=d*math.cos(t)+n*math.sin(t)
    row=[]
    for zi in range(0,80):
        z=56+zi*0.5
        p=Vector((c.x+u.x*60,c.y+u.y*60,z));q=Vector((c.x,c.y,z))
        pl=p;dl=(q-p).normalized()
        h=bvh.ray_cast(pl,dl,60)
        if h[0] is None: row.append(None)
        else:
            w=h[0];nw=h[1]
            row.append([60-(w-p).length, nw.x,nw.y,nw.z])
    out[ti]=row
json.dump(out,open(r"C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/60f3cfc1-8f49-4aaa-8220-d45937c3a35b/scratchpad/rays.json","w"))
print("ok")
