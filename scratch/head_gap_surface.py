import bpy,bmesh,numpy as np
from mathutils.bvhtree import BVHTree
o=bpy.context.object
bm=bmesh.from_edit_mesh(o.data)
sel=[v for v in bm.verts if v.select]
bm.faces.index_update()
gridx=np.linspace(412,429,171)
gridy=np.linspace(-44,-26,181)
data={}
for name in ['V5_PlushDog_Rebuild','_TMP_Hat_GreenCurve']:
    ob=bpy.data.objects[name]
    t=BVHTree.FromBMesh(bm) if ob==o else BVHTree.FromObject(ob,bpy.context.evaluated_depsgraph_get())
    from_head=ob==o
    xyz=[]
    for y in gridy:
        a=[]
        for x in gridx:
            hit=t.ray_cast((x,y,266.5 if from_head else 250),(0,0,-1 if from_head else 1),25)[0]
            a.append(hit.z if hit else np.nan)
        xyz.append(a)
    data['head' if from_head else 'hat']=np.array(xyz)
np.savez('G:/Blender/blender-mcp/scratch/head_gap_grid.npz',x=gridx,y=gridy,selected=np.array([list(v.co) for v in sel]),**data)
for f in {f for v in sel for f in v.link_faces}:
    if abs(f.normal.z)<.01:
        print('step wall',f.index,tuple(f.normal),[tuple(round(c,3) for c in v.co) for v in f.verts])
top=[f for f in bm.faces if all(abs(v.co.z-259.62)<.0001 for v in f.verts) and any(v in sel for v in f.verts)]
p=np.array([list(v.co) for f in top for v in f.verts])
print('flat patch around selection',len(top),p.min(0),p.max(0))
