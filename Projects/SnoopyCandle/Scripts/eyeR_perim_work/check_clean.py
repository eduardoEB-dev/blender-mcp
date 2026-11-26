# Checks _EyesMirror: topology, crossings near both eyes, zipper/sliver quality, plane-seam crease, EyeL fit (parity interference, contact) vs ORIGINAL head (_UpperFace) with original EyeL, EyeL exposure vs original, EyeR side unchanged vs Fit. Read-only; writes check_clean.out.
import sys, io; _buf=io.StringIO(); _o=sys.stdout; sys.stdout=_buf
import bpy, bmesh, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=462.872; C0=Vector((479.07,-53.40,245.14)); C0L=Vector((2*P-C0.x,C0.y,C0.z))
AX=Vector((-0.371,-0.863,0.344)).normalized(); B1=Vector((-0.919,0.395,0)).normalized(); B2=AX.cross(B1)  # mirrored EyeR frame
def pol(p): y=p-C0L; return round(math.degrees(math.atan2(y.dot(B2),y.dot(B1)))),round(y.dot(AX),1)
def region(t): return 'bridge' if (t>110 or t<-150) else ('lower' if -150<=t<=-30 else 'upper')
O=bpy.data.objects; new=O['_TMP_Head_V5SmoothEyes_EyesMirrorClean']; appr=O['_TMP_Head_V5SmoothEyes_EyesMirror']; src=O['_TMP_Head_V5SmoothEyes_UpperFace']; fit=O['_TMP_Head_V5SmoothEyes_EyeRFit']
JL,DL=O['_TMP_V5_EyeL_SmoothJoin'],O['V5_EyeL_dome']
def bvh(o,c=None,rad=None):
    M=o.matrix_world; vs=[M@v.co for v in o.data.vertices]; fl=[tuple(p.vertices) for p in o.data.polygons]
    if rad: fl=[f for f in fl if (vs[f[0]]-c).length<rad]
    return BVHTree.FromPolygons(vs,fl),vs,fl
bm=bmesh.new(); bm.from_mesh(new.data); bm.normal_update()
nm=sum(1 for e in bm.edges if not e.is_manifold); op=sum(1 for e in bm.edges if e.is_boundary); wn=sum(1 for e in bm.edges if len(e.link_faces)==2 and not e.is_contiguous)
def q(f):
    a=f.calc_area(); L=max(e.calc_length() for e in f.edges); return 4*a/(math.sqrt(3)*L*L) if L>0 else 0
for nm_,c in (('EyeL',C0L),('EyeR',C0)):
    LF=[f for f in bm.faces if (f.calc_center_median()-c).length<24]
    print('%s <24mm: faces %d slivers(q<0.02) %d degenerate %d'%(nm_,len(LF),sum(q(f)<0.02 for f in LF),sum(f.calc_area()<1e-7 for f in LF)))
zb=[f for f in bm.faces if 23.8<(f.calc_center_median()-C0L).length<24.8 and f.calc_center_median().x<P]
print('zip band faces %d, min quality %.3f, p05 %.3f'%(len(zb),min(q(f) for f in zb),np.percentile([q(f) for f in zb],5)))
# crease along plane seam within 26 mm of C0L (edges on plane)
cr=[]
for e in bm.edges:
    if abs(e.verts[0].co.x-P)<1e-4 and abs(e.verts[1].co.x-P)<1e-4 and len(e.link_faces)==2 and (e.verts[0].co-C0L).length<26:
        cr.append(math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal)))
cr=np.array(cr); print('plane seam edges %d: dihedral turn p50 %.1f p95 %.1f max %.1f deg'%(len(cr),np.median(cr),np.percentile(cr,95),cr.max()))
# same metric on approved Fit seam region (no seam there; compare edges crossing plane) skipped
bm.free()
print('TOPO nonmanifold %d open %d winding %d'%(nm,op,wn))
for nm_,c in (('EyeL',C0L),('EyeR',C0)):
    T,V,F=bvh(new,c,28); sr=[(i,j) for i,j in T.overlap(T) if i<j and not set(F[i])&set(F[j])]
    print('%s crossings <28mm: %d, inside 24mm: %d'%(nm_,len(sr),sum(1 for i,j in sr if (V[F[i][0]]-c).length<24)))
Ts,Vs,Fs=bvh(src,C0L,28); ss=[(i,j) for i,j in Ts.overlap(Ts) if i<j and not set(Fs[i])&set(Fs[j])]; print('ORIGINAL head EyeL crossings <28mm: %d'%len(ss))
TN=bvh(new)[0]; TS=bvh(src)[0]
def par(T,p,d):
    c=0;o=p.copy()
    for _ in range(80):
        h=T.ray_cast(o+d*1e-5,d,500)
        if h[0] is None: break
        c+=1;o=h[0]
    return c%2==1
D1=Vector((-0.31,-0.8,0.51)).normalized(); D2=Vector((0.6,-0.3,0.74)).normalized()
def inside2(T,p): return par(T,p,D1) and par(T,p,D2)
samp=[]
for o in (JL,DL):
    Mo=o.matrix_world; vv=[Mo@v.co for v in o.data.vertices]
    samp+=vv+[sum((vv[k] for k in p.vertices),Vector())/len(p.vertices) for p in o.data.polygons]
def fitstats(T):
    res={}; g=[]
    for s in samp:
        h=T.find_nearest(s,1.0)
        if h[0] is None: continue
        sd=(s-h[0]).dot(h[1]); g.append(sd)
        if sd<-0.002 and inside2(T,s):
            k=res.setdefault(region(pol(s)[0]),[0,0.0]); k[0]+=1; k[1]=round(max(k[1],h[3]),4)
    g=np.array(g); return res,((g<0.01).sum(),((g>=0.01)&(g<0.06)).sum(),((g>=0.06)&(g<0.15)).sum(),(g>=0.15).sum())
a=fitstats(TN); b=fitstats(TS)
print('EyeL inside head (parity) NEW:',a[0],' ORIGINAL:',b[0])
print('EyeL->head signed dist bins [<0.01, .01-.06, .06-.15, >.15]: NEW %s ORIGINAL %s'%(a[1],b[1]))
TJ_=bvh(JL)[0]; TD_=bvh(DL)[0]
def expo(Th,d):
    d=Vector(d).normalized(); u=d.cross(Vector((0,0,1))).normalized(); w=u.cross(d); res=[]
    for x in np.arange(-22,22.01,0.15):
        for y in np.arange(-20,20.01,0.15):
            o=C0L+u*x+w*y-d*60; hh=Th.ray_cast(o,d,200); best=(hh[3] if hh[0] else 1e9,False)
            for T in (TJ_,TD_):
                r=T.ray_cast(o,d,200)
                if r[0] and r[3]<best[0]: best=(r[3],True)
            res.append(best[1])
    return np.array(res)
for dv in [(0,0.913,-0.407),tuple(-AX),(-0.35,0.9,-0.2),(0.35,0.9,-0.2)]:
    ea=expo(TS,dv); eb=expo(TN,dv); print('EyeL EXPOSURE %s: original %d new %d (gained %d lost %d)'%(tuple(round(x,2) for x in dv),ea.sum(),eb.sum(),(eb&~ea).sum(),(ea&~eb).sum()))
# EyeR side unchanged vs Fit
TF=bvh(fit)[0]; Mv=[v.co for v in new.data.vertices if v.co.x>P+1e-4]
dd=np.array([TF.find_nearest(v,1)[3] for v in Mv]); print('EyeR side (x>P) verts %d max dist to Fit %.2e'%(len(dd),dd.max()))

JR,DR=O['_TMP_V5_EyeR_SmoothJoin'],O['V5_EyeR_dome']
sampR=[]
for o_ in (JR,DR):
    Mo=o_.matrix_world; vv=[Mo@v.co for v in o_.data.vertices]
    sampR+=vv+[sum((vv[k] for k in p.vertices),Vector())/len(p.vertices) for p in o_.data.polygons]
def fitR(T):
    n=0;mx=0.0;g=[]
    for s_ in sampR:
        h=T.find_nearest(s_,1.0)
        if h[0] is None: continue
        sd=(s_-h[0]).dot(h[1]); g.append(sd)
        if sd<-0.002 and par(T,s_,D1) and par(T,s_,D2): n+=1; mx=max(mx,h[3])
    g=np.array(g); return n,round(mx,4),((g<0.01).sum(),((g>=0.01)&(g<0.06)).sum(),((g>=0.06)&(g<0.15)).sum(),(g>=0.15).sum())
print('EyeR inside head CLEAN:',fitR(TN),' approved Fit:',fitR(TF))
TA_=bvh(appr)[0]; dv_=np.array([TA_.find_nearest(v.co,1)[3] for v in new.data.vertices]); print('CLEAN vs approved EyesMirror: verts %d, max surface deviation %.2e mm'%(len(dv_),dv_.max()))
print('EYE poses (4 objects) translation/scale:',[(n_,tuple(round(x,6) for x in O[n_].matrix_world.translation),round(O[n_].matrix_world.to_scale()[0],6)) for n_ in ('_TMP_V5_EyeR_SmoothJoin','V5_EyeR_dome','_TMP_V5_EyeL_SmoothJoin','V5_EyeL_dome')])
sys.stdout=_o; open('G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/eyeR_perim_work/check_clean.out','w').write(_buf.getvalue()); print(_buf.getvalue())
