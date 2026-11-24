# signed gap: green segment vs PREV_Shoulder_R3 (+ = segment outside surface = hollow)
import bpy, numpy as np, json
from mathutils import Vector
G=np.array(json.load(open(r'D:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts\shoulder_r\green_line.json')))
o=bpy.data.objects['PREV_Shoulder_R3']
import bmesh
from mathutils.bvhtree import BVHTree
if o.mode=='EDIT': bm=bmesh.from_edit_mesh(o.data).copy()
else: bm=bmesh.new(); bm.from_mesh(o.data)
bm.transform(o.matrix_world); bvh=BVHTree.FromBMesh(bm)
c=np.array([179.18,21.74,70.53]); n=np.array([0.593,0.12,0.796]); n/=np.linalg.norm(n)
res=[]
for t in np.linspace(0,1,11):
    p=G[0]+t*(G[1]-G[0]); loc,nor,i,dd=bvh.find_nearest(Vector(p))
    q=np.array(loc); out=(q-c)-((q-c)@n)*n; out/=np.linalg.norm(out)  # outward from arm axis
    nn=np.array(nor); nn=nn if nn@out>0 else -nn; nn/=np.linalg.norm(nn); res.append(round(float((p-q)@nn),2))
print('mode',o.mode,'nv',len(bm.verts),'sag',res,'max',max(res))
