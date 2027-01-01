# weld duplicate seam verts, then relax interior verts in the closing zone (boundary fixed)
import bpy, bmesh, numpy as np
P=globals().get('PRM',{}); IT=P.get('it',30); FAC=P.get('fac',0.5)
o=bpy.data.objects['PREV_Shoulder_R3']; bm=bmesh.new(); bm.from_mesh(o.data)
bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4)
c=np.array([179.18,21.74,70.53]); n=np.array([0.593,0.12,0.796]); n/=np.linalg.norm(n)
# zone: verts with d (height along arm axis) above DZ and within RAD of the B-end region
Bc=np.array(P.get('zc',(187.5,25.5,79.5))); RAD=P.get('rad',9.0); DZ=P.get('dz',6.0)
zone=[v for v in bm.verts if not v.is_boundary and np.linalg.norm(np.array(v.co)-Bc)<RAD and (np.array(v.co)-c)@n>DZ]
w={v:min(1,(RAD-np.linalg.norm(np.array(v.co)-Bc))/3) for v in zone}  # soft falloff at zone rim
for it in range(IT):
    FAC=0.5 if it%2==0 else -0.53
    new={}
    for v in zone:
        avg=sum((e.other_vert(v).co for e in v.link_edges),v.co*0)/len(v.link_edges)
        new[v]=v.co+(avg-v.co)*FAC*w[v]
    for v,co in new.items(): v.co=co
bm.to_mesh(o.data); o.data.update(); print('zone',len(zone),'nv',len(bm.verts)); bm.free()
