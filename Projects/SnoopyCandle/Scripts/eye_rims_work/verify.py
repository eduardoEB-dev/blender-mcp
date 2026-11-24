# World-space fit + mesh checks: checkpoint OLD vs NEW head. Globals: OLD, NEW
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
def wv(o,off=None):
    M=o.matrix_world if off is None else Matrix.Translation(Vector(off))@o.matrix_world
    return [M@v.co for v in o.data.vertices]
def wb(o,off=None): vs=wv(o,off); return BVHTree.FromPolygons(vs,[tuple(p.vertices) for p in o.data.polygons])
A=bpy.data.objects[OLD]; Bo=bpy.data.objects[NEW]
assert A.matrix_world.is_identity and Bo.matrix_world.is_identity
TA=wb(A); TB=wb(Bo)
ca=np.array([v.co[:] for v in A.data.vertices]); cb=np.array([v.co[:] for v in Bo.data.vertices])
kda=KDTree(len(ca))
for i,x in enumerate(ca): kda.insert(x,i)
kda.balance()
kdb=KDTree(len(cb))
for i,x in enumerate(cb): kdb.insert(x,i)
kdb.balance()
changed=np.array([kda.find(Vector(x))[2]>1e-4 for x in cb])
print('verts old %d new %d; new/moved verts %d'%(len(ca),len(cb),changed.sum()))
cc=cb[changed]; print('changed region x %.1f-%.1f y %.1f-%.1f z %.1f-%.1f'%(cc[:,0].min(),cc[:,0].max(),cc[:,1].min(),cc[:,1].max(),cc[:,2].min(),cc[:,2].max()))
# displacement new->old surface
d=np.array([TA.find_nearest(Vector(x))[3] for x in cc]); k=np.argmax(d)
print('surface deviation new->old: max %.3f at %s, p99 %.3f, mean %.3f'%(d.max(),np.round(cc[k],1),np.percentile(d,99),d.mean()))
reg=(ca[:,1]<-20)&(ca[:,2]>220)&(ca[:,0]>410)&(ca[:,0]<515)
d2=np.array([TB.find_nearest(Vector(x))[3] for x in ca[reg]]); k2=np.argmax(d2)
print('surface deviation old->new (face box): max %.3f at %s, n>0.5: %d'%(d2.max(),np.round(ca[reg][k2],1),(d2>0.5).sum()))
# parts
PARTS=[('EyeL black','_TMP_V5_EyeL_SmoothJoin',None,0.2),('EyeL dome','V5_EyeL_dome',None,0.2),('EyeR black','_TMP_V5_EyeR_SmoothJoin',None,0.2),('EyeR dome','V5_EyeR_dome',None,0.2),('Nose','V5_PlushNose',None,1.0),('GlueKey12','V5_GlueKey12',None,1.0),('GlueKey13','V5_GlueKey13',None,1.0),('EarL','V5_PlushEarL',None,1.0),('EarR','V5_PlushEarR',None,1.0),('Hat','_TMP_Hat_GreenCurve',None,1.0),('Tongue*','V5_PlushTongue',(220.08,-305.14,-1.32),1.0)]
oldc={tuple(np.round(np.array(p.center),4)) for p in A.data.polygons}
newflag=np.array([tuple(np.round(np.array(p.center),4)) not in oldc for p in Bo.data.polygons])
print('faces not in checkpoint',newflag.sum())
def sdist(T,P,rad):
    out=np.full(len(P),np.nan)
    for i,x in enumerate(P):
        r=T.find_nearest(Vector(x),rad)
        if r[0] is not None: out[i]=(Vector(x)-r[0]).dot(r[1])
    return out
for lab,n,off,th in PARTS:
    o=bpy.data.objects[n]; Bp=wb(o,off)
    po=TA.overlap(Bp); pn=TB.overlap(Bp); nf=sum(1 for i,_ in pn if newflag[i])
    sa=sdist(Bp,ca,3.0); sb=sdist(Bp,cb,3.0)
    conA=np.abs(sa)<th; conB=np.abs(sb)<th
    ia=np.nan_to_num(sa,nan=9)<-0.02; ib=np.nan_to_num(sb,nan=9)<-0.02
    def cen(m,P): return np.round(P[m].mean(0),1) if m.any() else '-'
    # changed verts deeper inside than checkpoint surface along normal
    worse=0; wmax=0.0
    for i in np.nonzero(changed&ib)[0]:
        r=TA.find_nearest(Vector(cb[i]),1.0)
        if r[0] is None: continue
        q=Bp.find_nearest(r[0],3.0); s0=(r[0]-q[0]).dot(q[1]) if q[0] is not None else 0.0
        if sb[i]<min(0.0,s0)-0.02: worse+=1; wmax=max(wmax,min(0.0,s0)-sb[i])
    print('%-10s overlap pairs old %5d new %5d (new faces %d) | contact verts(<%.1f) old %d new %d, centroid old %s new %s | inside verts old %d (deepest %.3f) new %d (deepest %.3f) | changed verts deeper than checkpoint: %d (max %.3f)'%(
        lab,len(po),len(pn),nf,th,conA.sum(),conB.sum(),cen(conA,ca),cen(conB,cb),ia.sum(),np.nanmin(sa) if np.isfinite(sa).any() else 0,ib.sum(),np.nanmin(sb) if np.isfinite(sb).any() else 0,worse,wmax))
# hat seat faces
nw=Vector((0,-0.913,0.407)); Sv=set()
for p in A.data.polygons:
    c=p.center
    if (p.normal.z>0.97 and c.z>255) or (c.z>259.5 and p.normal.dot(nw)<0.2 and c.y>-42): Sv|=set(p.vertices)
dd=np.array([kdb.find(A.data.vertices[i].co)[2] for i in Sv])
print('hat-seat face verts %d moved>1e-4: %d max %.4f'%(len(dd),(dd>1e-4).sum(),dd.max()))
# exposure: eye-part verts visible from 3 view dirs (not blocked by head)
for eye in ['EyeL','EyeR']:
    P=[]
    for n in ['_TMP_V5_%s_SmoothJoin'%eye,'V5_%s_dome'%eye]: P+=wv(bpy.data.objects[n])
    P=P[::3]
    res=[]
    for dv in [Vector((0,-1,0.12)).normalized(),nw,Vector((0.35,-0.9,0.2)).normalized(),Vector((-0.35,-0.9,0.2)).normalized()]:
        va=sum(1 for p in P if TA.ray_cast(p+dv*0.02,dv,200)[0] is None); vb=sum(1 for p in P if TB.ray_cast(p+dv*0.02,dv,200)[0] is None)
        res.append('%d->%d'%(va,vb))
    print('%s visible eye verts (of %d) per view: %s'%(eye,len(P),' '.join(res)))
# mesh quality in face box
def mq(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
    nm=sum(1 for e in bm.edges if not e.is_manifold); op=sum(1 for e in bm.edges if e.is_boundary)
    F=[f for f in bm.faces if (lambda c: c.y<-20 and c.z>220 and 410<c.x<515)(f.calc_center_median())]
    deg=sum(1 for f in F if f.calc_area()<1e-6)
    inc=sum(1 for e in bm.edges if len(e.link_faces)==2 and not e.is_contiguous)
    vs=[v.co.copy() for v in bm.verts]; fl=[tuple(v.index for v in f.verts) for f in F]
    T=BVHTree.FromPolygons(vs,fl); pairs=T.overlap(T)
    si=sum(1 for i,j in pairs if i<j and not (set(fl[i])&set(fl[j])))
    bm.free(); return nm,op,deg,inc,si,len(F)
for o in [A,Bo]:
    nm,op,deg,inc,si,nf=mq(o); print('%s: nonmanifold %d open %d | face box: faces %d degenerate %d inconsistent-winding edges %d self-intersect pairs %d'%(o.name[-12:],nm,op,nf,deg,inc,si))
print('eye/part transforms untouched (script never edits them)')
