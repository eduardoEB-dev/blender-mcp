# Eye outline bead: round tube along each PlushDog eye's dome/fur junction (full loop).
# Ring curves (xz front view) from depth-map laplacian -> Scripts/eye_rings.json; raycast onto PlushDog.
# Globals: RIM_R (tube radius mm), RIM_SINK (mm tube centre pushed into surface)
import bpy, json, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
G=globals(); RAD=G.get("RIM_R",0.6); SINK=G.get("RIM_SINK",0.0)  # 1.2 mm bead (user 2026-11-14), centre on surface = half buried -> channel
# GAP: deg arc where loop crosses lid tube (depth bump >0.4 mm); bead stops ~1.5 deg before lid both ends
# top end tapers down into lid/dome crevice at user pick (R), mirrored x about 241.95 for L
TIP_R=np.array([263.88,-32.68,158.58]); MIRX=241.95
TIP={"R":TIP_R,"L":np.array([2*MIRX-TIP_R[0],TIP_R[1],TIP_R[2]])}
TAPER=G.get("RIM_TAPER",0)  # 0 = full width to the ends (user: one piece w/ lid line, no taper)
GAP=G.get("RIM_GAP",{"L":(210,222.5),"R":(318.5,330)})  # bottom start 3 deg off lid so no piece runs under lid overhang (user: same both eyes); top end -> TIP
o=bpy.data.objects["PlushDog"]; M=o.matrix_world; Mi=M.inverted()
rings=json.load(open(r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\eye_rings.json"))
if o.mode=='EDIT':
    import bmesh; bvh=BVHTree.FromBMesh(bmesh.from_edit_mesh(o.data))  # read-only, user may be picking verts
else: bvh=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())
dl=(Mi.to_3x3()@Vector((0,1,0))).normalized()
def F(t): return np.column_stack([np.ones(len(t))]+[f(k*t) for k in range(1,7) for f in (np.cos,np.sin)])
for name,r in rings.items():
    on="EyeRim"+name
    if on in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[on])
    c=r["c"]; th=np.array(r["th"]); co=np.linalg.lstsq(F(th),np.array(r["Rf"]),rcond=None)[0]
    g0,g1=GAP[name]; tt=np.radians(np.arange(g1,g0+360+0.01,0.5)); rr=F(tt)@co
    P=[];Nn=[]
    for t,rad in zip(tt,rr):
        h=bvh.ray_cast(Mi@Vector((c[0]+rad*math.cos(t),-80,c[1]+rad*math.sin(t))),dl)
        if h[0] is None: continue
        P.append(np.array(M@h[0])); Nn.append(np.array((M.to_3x3()@h[1]).normalized()))
    P=np.array(P); Nn=np.array(Nn)
    # smooth y (depth noise from fur) circularly
    def sm(A):
        for _ in range(6): A[1:-1]=(A[:-2]+2*A[1:-1]+A[2:])/4
        return A
    P=sm(P); Nn=sm(Nn)
    Nn/=np.linalg.norm(Nn,axis=1)[:,None]
    P=P-Nn*SINK
    # top end: L = last point (arc runs up to g0), R = first point -> orient so top end is last
    if name=="R": P=P[::-1].copy(); Nn=Nn[::-1].copy()
    NB=Nn[0]
    tip=TIP[name]
    # drop points past the tip, then append tip
    k=int(np.argmin(np.linalg.norm(P-tip,axis=1))); P=P[:k] if k>2 else P
    P=np.vstack([P,tip])
    # trim end points hidden under the lid overhang (front ray from point hits mesh within 4 mm)
    def hidden(q):
        h=bvh.ray_cast(Mi@Vector(q+np.array([0,-(RAD+0.15),0])),Mi.to_3x3()@Vector((0,-1,0)),4.0)
        return h[0] is not None
    i0=0
    while i0<20 and hidden(P[i0]): i0+=1
    i1=len(P)
    while len(P)-i1<20 and hidden(P[i1-1]): i1-=1
    print(name,"trimmed hidden pts start",i0,"end",len(P)-i1)
    P=P[i0:i1]; Nn=Nn[i0:i1]
    # both ends meet inside the lid line: midpoint of the two ends (pushed 0.3 into face) lies within lid tube;
    # eye_rim_cut.py then trims the bead where lid cuts it (one-piece look, nothing under the lid)
    nav=(Nn[0]+Nn[-1]); nav/=np.linalg.norm(nav)
    mid=(P[0]+P[-1])/2-nav*0.3
    P=np.vstack([mid,P])  # cyclic loop closes through mid (no overlapping end caps)
    seg=np.linalg.norm(np.diff(P,axis=0),axis=1); s_end=np.concatenate([np.cumsum(seg[::-1])[::-1],[0]])
    s_start=np.concatenate([[0],np.cumsum(seg)])
    RADS=np.ones(len(P)) if TAPER<=0 else np.clip(np.minimum(s_end,s_start)/TAPER,0.05,1.0)**0.7
    cu=bpy.data.curves.new(on,'CURVE'); cu.dimensions='3D'
    cu.bevel_depth=RAD; cu.bevel_resolution=3; cu.use_fill_caps=True
    sp=cu.splines.new('NURBS'); sp.points.add(len(P)-1)
    for p,q,rd in zip(sp.points,P,RADS): p.co=(*q,1); p.radius=rd
    sp.use_cyclic_u=True; sp.order_u=3; sp.resolution_u=2
    ob=bpy.data.objects.new(on,cu); bpy.context.scene.collection.objects.link(ob)
    print(on,"len %.1f mm"%np.sum(np.linalg.norm(np.diff(P,axis=0),axis=1)))
