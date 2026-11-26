# Checks FIT vs approved RC (and source): topology, local crossings (+locations), slivers, pocket orientation (eps-offset parity), eye interference (2-ray parity), exposure diff, eye poses. Read-only.
import sys, io; _buf=io.StringIO(); _o=sys.stdout; sys.stdout=_buf
import bpy, bmesh, math, numpy as np, os, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
FIT=os.environ.get('FIT','_TMP_Head_V5SmoothEyes_EyeRFit'); RC='_TMP_Head_V5SmoothEyes_EyeRRecut'; SRC='_TMP_Head_V5SmoothEyes_UpperFace'
EYES=['_TMP_V5_EyeR_SmoothJoin','V5_EyeR_dome','_TMP_V5_EyeL_SmoothJoin','V5_EyeL_dome']
C0=Vector((479.07,-53.40,245.14)); AX=Vector((0.371,-0.863,0.344)).normalized(); B1=Vector((0.919,0.395,0)).normalized(); B2=AX.cross(B1)
def pol(p): y=p-C0; return round(math.degrees(math.atan2(y.dot(B2),y.dot(B1)))),round(y.dot(AX),1)
def region(t): return 'bridge' if (t>110 or t<-150) else ('lower' if -150<=t<=-30 else 'upper')
fit,rc,src=[bpy.data.objects[n] for n in (FIT,RC,SRC)]; J,Dm=bpy.data.objects[EYES[0]],bpy.data.objects[EYES[1]]
def bvh(o,rad=None):
    M=o.matrix_world; vs=[M@v.co for v in o.data.vertices]; fl=[tuple(p.vertices) for p in o.data.polygons]
    if rad: fl=[f for f in fl if (vs[f[0]]-C0).length<rad]
    return BVHTree.FromPolygons(vs,fl),vs,fl
bm=bmesh.new(); bm.from_mesh(fit.data)
nm=sum(1 for e in bm.edges if not e.is_manifold); op=sum(1 for e in bm.edges if e.is_boundary); wn=sum(1 for e in bm.edges if len(e.link_faces)==2 and not e.is_contiguous)
Mw=fit.matrix_world
def sliver(f):
    a=f.calc_area(); L=max(e.calc_length() for e in f.edges); return a<1e-7 or (L>0 and 4*a/(math.sqrt(3)*L*L)<0.02)
sl=[f for f in bm.faces if (Mw@f.calc_center_median()-C0).length<26 and sliver(f)]
print('TOPO nonmanifold %d open %d winding %d | slivers local (area<1e-7 or quality<0.02) %d'%(nm,op,wn,len(sl)))
bm.free()
TR,VR,FR=bvh(fit,28)
sr=[(i,j) for i,j in TR.overlap(TR) if i<j and not set(FR[i])&set(FR[j])]
def cen(f): return sum((VR[k] for k in FR[f]),Vector())/len(FR[f])
inner=[p for p in sr if (cen(p[0])-C0).length<24]
print('CROSSINGS <28mm %d (inside 24mm: %d) at:'%(len(sr),len(inner)),sorted(set(pol(cen(p[0])) for p in inner)))
TB,_,_=bvh(fit)
def par(T,p,d):
    c=0;o=p.copy()
    for _ in range(80):
        h=T.ray_cast(o+d*1e-5,d,500)
        if h[0] is None: break
        c+=1;o=h[0]
    return c%2==1
D1=Vector((0.31,-0.8,0.51)).normalized(); D2=Vector((-0.6,-0.3,0.74)).normalized()
def inside2(T,p): return par(T,p,D1) and par(T,p,D2)
# pocket orientation: faces lying on grown cutter (<0.01) must face into cutter (n . cutter_normal < 0)
TE=[bvh(o)[0] for o in (J,Dm)]; TG=[bvh(bpy.data.objects[n])[0] for n in ('_CUT_EyeR_JoinG','_CUT_EyeR_DomeG')]
R3=Mw.to_3x3(); bad=0; tot=0; badloc=set()
for p in fit.data.polygons:
    c=Mw@p.center
    if (c-C0).length>24: continue
    best=None
    for T in TG:
        h=T.find_nearest(c,0.01)
        if h[0] is not None and (best is None or h[3]<best[3]): best=h
    if best is None: continue
    tot+=1; n=(R3@p.normal).normalized()
    if n.dot(best[1])>0: bad+=1; badloc.add(pol(c))
bmv=bmesh.new(); bmv.from_mesh(fit.data); vol=bmv.calc_volume(signed=True); bmv.free()
print('POCKET faces on grown cutter %d, facing out of pocket %d at'%(tot,bad),sorted(badloc)[:30],'| head signed volume %.0f (positive=outward normals)'%vol)
samp=[]
for o in (J,Dm):
    Mo=o.matrix_world; vv=[Mo@v.co for v in o.data.vertices]
    samp+=vv+[sum((vv[k] for k in p.vertices),Vector())/len(p.vertices) for p in o.data.polygons]
def interf(T):
    res={}
    for s in samp:
        h=T.find_nearest(s,1.0)
        if h[0] is None or (s-h[0]).dot(h[1])>-0.002: continue
        if inside2(T,s):
            k=res.setdefault(region(pol(s)[0]),[0,0.0]); k[0]+=1; k[1]=round(max(k[1],h[3]),4)
    return res
print('EYE inside head (parity, depth>0.002) FIT:',interf(TB),' approved RC:',interf(bvh(rc)[0]))
# contact/gap stats on FIT
gs=[]
for s in samp:
    h=TB.find_nearest(s,1.0)
    if h[0] is not None: gs.append((s-h[0]).dot(h[1]))
gs=np.array(gs); print('eye->head signed dist: <0.01 %d, 0.01-0.06 %d, 0.06-0.15 %d, >0.15 %d'%((gs<0.01).sum(),((gs>=0.01)&(gs<0.06)).sum(),((gs>=0.06)&(gs<0.15)).sum(),(gs>=0.15).sum()))
TJ_=TE[0]; TD_=TE[1]
def expo(Th,d):
    d=Vector(d).normalized(); u=d.cross(Vector((0,0,1))).normalized(); w=u.cross(d); res=[]
    for a in np.arange(-22,22.01,0.15):
        for b in np.arange(-20,20.01,0.15):
            o=C0+u*a+w*b-d*60; hh=Th.ray_cast(o,d,200); best=(hh[3] if hh[0] else 1e9,False)
            for T in (TJ_,TD_):
                r=T.ray_cast(o,d,200)
                if r[0] and r[3]<best[0]: best=(r[3],True)
            res.append(best[1])
    return np.array(res)
TRC=bvh(rc)[0]
for dv in [(0,0.913,-0.407),tuple(-AX),(0.35,0.9,-0.2),(-0.35,0.9,-0.2)]:
    ea=expo(TRC,dv); eb=expo(TB,dv); print('EXPOSURE %s: approved %d fit %d (gained %d lost %d)'%(dv if len(dv)==3 and isinstance(dv[0],int) else tuple(round(x,2) for x in dv),ea.sum(),eb.sum(),(eb&~ea).sum(),(ea&~eb).sum()))
# outside unchanged vs approved
a=np.empty(len(rc.data.vertices)*3); rc.data.vertices.foreach_get('co',a); b=np.empty(len(fit.data.vertices)*3)
if len(b)==len(a):
    fit.data.vertices.foreach_get('co',b); dd=np.linalg.norm((a-b).reshape(-1,3),axis=1); P=a.reshape(-1,3); r=np.linalg.norm(P-np.array(C0),axis=1)
    print('verts moved vs approved: %d, max %.4f, moved beyond 24mm: %d'%((dd>1e-7).sum(),dd.max(),((dd>1e-7)&(r>24)).sum()))
else: print('vert count differs vs approved: %d vs %d'%(len(b)//3,len(a)//3))
print('EYE poses:',json.dumps({n:[round(x,6) for r in bpy.data.objects[n].matrix_world for x in r] for n in EYES})[:2000])

sys.stdout=_o; open('G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/eyeR_perim_work/check_fit.out','w').write(_buf.getvalue()); print(_buf.getvalue())
