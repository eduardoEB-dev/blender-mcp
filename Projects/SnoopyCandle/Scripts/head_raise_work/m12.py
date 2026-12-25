import bpy, numpy as np, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=bpy.data.objects
F=D['ChubbyBeagle_FULL_ORIGINAL_Scaled']
def W(o,M=None):
    M=np.array(M if M is not None else o.matrix_world); n=len(o.data.vertices); a=np.empty(n*3); o.data.vertices.foreach_get('co',a); a=a.reshape(-1,3)
    return a@M[:3,:3].T+M[:3,3]
def T(o,M=None):
    v=W(o,M); return BVHTree.FromPolygons([tuple(x) for x in v],[tuple(p.vertices) for p in o.data.polygons])
off=np.array([220+240.71409606933594-F.location.x, 0-F.location.y, -0.0199-F.location.z])
print("offset", np.round(off,3))
tO=BVHTree.FromPolygons([tuple(x) for x in W(F)+off],[tuple(p.vertices) for p in F.data.polygons])
cuff=D['V5_HatCuff']; Mc=cuff.matrix_world.copy(); Mc.translation.y=0.0
new={'D':T(D['V5_PlushDog_Rebuild']),'H':T(D['V5_HatRest']),'B':T(D['V5_Brim']),'C':T(cuff,Mc),'L':T(D['V5_PlushEarL']),'R':T(D['V5_PlushEarR'])}
noc={k:v for k,v in new.items() if k!='C'}
C=Vector((234.3+220,2.69,0))
def r_of(tree,u,z):
    p=C+u*150; p.z=z; loc,n,i,dd=tree.ray_cast(p,-u,200); return 150-dd if loc else None
def r_new(ts,u,z):
    best=None;who='-'
    for k,t in ts.items():
        r=r_of(t,u,z)
        if r is not None and (best is None or r>best): best,who=r,k
    return best,who
# validate on head band z 200..240
errs=[]
for th in range(-180,180,15):
    u=Vector((math.cos(math.radians(th)),math.sin(math.radians(th)),0))
    for z in (205,215,225,235):
        ro=r_of(tO,u,z); rn,_=r_new(noc,u,z)
        if ro and rn: errs.append(rn-ro)
errs=np.array(errs); print(f"validation head z205-235: median {np.median(errs):+.2f} p90|.| {np.percentile(abs(errs),90):.2f}")
for label,ts in (('WITH cuff seated',new),('NO cuff',noc)):
    print("==",label,"(dr = new - orig mm, letter = outermost new part: D head H hat B brim C cuff L/R ear)")
    for th in range(-180,180,15):
        u=Vector((math.cos(math.radians(th)),math.sin(math.radians(th)),0)); s=[]
        for z in range(252,282,2):
            ro=r_of(tO,u,z); rn,w=r_new(ts,u,z)
            s.append(f"{z}:{'%+.1f'%(rn-ro) if (ro and rn) else ('NEW' if rn else ('ORIG' if ro else '.'))}{w}")
        print(f"th{th:4d} | "+" ".join(s))
