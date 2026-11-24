import bpy, numpy as np, math
from mathutils import Vector
D=bpy.data.objects
for o in [o for o in D if o.name.startswith('_TMP_')]:
    me=o.data; D.remove(o)
    if me and me.users==0: bpy.data.meshes.remove(me)
print("temps left",[o.name for o in D if o.name.startswith('_TMP_')])
C=D['V5_HatCuff']; mw=C.matrix_world; n=len(C.data.vertices); co=np.empty(n*3); C.data.vertices.foreach_get('co',co); co=co.reshape(-1,3)
W=np.array([mw@Vector(c) for c in co]); print("cuff world bbox",W.min(0).round(1),W.max(0).round(1), "verts",n)
H=D['V5_HatRest']; bb=[H.matrix_world@Vector(c) for c in H.bound_box]; hc=np.array([sum(b.x for b in bb)/8,sum(b.y for b in bb)/8]); print("hat center",hc.round(1))
th=np.degrees(np.arctan2(W[:,1]-hc[1],W[:,0]-hc[0])); r=np.hypot(W[:,0]-hc[0],W[:,1]-hc[1])
ec=np.array([402.9,-20.2]); print("ear theta",round(math.degrees(math.atan2(ec[1]-hc[1],ec[0]-hc[0])),1))
for a in range(-180,180,10):
    k=np.abs(((th-a+180)%360)-180)<2.5
    if k.sum(): print(f"th {a:+4d}: n {k.sum():5d} zmin {W[k,2].min():.2f} zmax {W[k,2].max():.2f} r {r[k].min():.1f}..{r[k].max():.1f}")
