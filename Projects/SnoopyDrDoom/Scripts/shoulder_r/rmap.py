# ray map: for each theta (around old arm axis) and height d, outermost body hit r (cast inward from r=30)
import bpy, numpy as np, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
o=bpy.data.objects['TMP_UpperBody']
if bpy.context.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
mw=o.matrix_world
bvh=BVHTree.FromPolygons([mw@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
c=np.array([179.18,21.74,70.53]); n=np.array([0.593,0.12,0.796]); n/=np.linalg.norm(n)
u=np.cross(n,[0,0,1.]);u/=np.linalg.norm(u);w=np.cross(n,u)
TH=np.arange(0,360,5); D=np.arange(-6,20.1,0.5)
R=np.full((len(TH),len(D)),np.nan)
for i,t in enumerate(TH):
    e=np.cos(np.radians(t))*u+np.sin(np.radians(t))*w
    for j,d in enumerate(D):
        st=c+d*n+30*e
        hit=bvh.ray_cast(Vector(st),Vector(-e),30)
        if hit[0] is not None: R[i,j]=30-hit[3]
json.dump({'TH':TH.tolist(),'D':D.tolist(),'R':np.where(np.isnan(R),-1,R).tolist(),'u':u.tolist(),'w':w.tolist()},open(r'D:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts\shoulder_r\rmap.json','w'))
print('ok')
