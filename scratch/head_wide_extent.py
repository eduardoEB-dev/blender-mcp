import bpy,bmesh,numpy as np
from mathutils.bvhtree import BVHTree
o=bpy.data.objects['_TMP_Head_HatGap'];b=bmesh.new();b.from_mesh(o.data);t=BVHTree.FromBMesh(b)
h=BVHTree.FromObject(bpy.data.objects['_TMP_Hat_GreenCurve'],bpy.context.evaluated_depsgraph_get())
for x in np.arange(391.,522.,4.):
    # Find the outermost point with solid head at the original top cut.
    z=259.619
    q=t.ray_cast((x,100,z),(0,-1,0),100)[0]
    if not q: continue
    y=q.y
    roofs=[]
    for k in [.04,.4,1.,2.5,5.]:
        p=h.ray_cast((x,y-k,256),(0,0,1),22)[0]
        roofs.append(round(p.z,2) if p else None)
    existing=t.ray_cast((x,y-.05,273),(0,0,-1),17)[0]
    print(round(x,1),round(y,2),round(existing.z,2) if existing else None,roofs)

