# Rebuild hat bottom outer corner strip (plane meets vertical wall) theta T0..T1 about candle ctr. Rerun-safe: starts from hat_BEFORE_UNDERBRIM_SMOOTH.
import bpy, bmesh, numpy as np, json, math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
T0,T1=-107.0,3.0; UW=0.6; VW=0.5; SP=0.3
o=bpy.data.objects['_SC_Rest_Rebuild']; bk=bpy.data.objects['hat_BEFORE_UNDERBRIM_SMOOTH']
assert o.mode=='OBJECT' and bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
m=np.array(o.matrix_world); inv=np.linalg.inv(m); c=np.array([234.30,2.69]); PZ=np.array([0.0196,-0.0021,257.9011])
bm=bmesh.new(); bm.from_mesh(bk.data); bm.verts.ensure_lookup_table(); VV=list(bm.verts)
nm0=sum(1 for e in bm.edges if not e.is_manifold)
n=len(bm.verts); L=np.array([v.co[:] for v in bm.verts]); W=L@m[:3,:3].T+m[:3,3]
d=W[:,:2]-c; th=np.degrees(np.arctan2(d[:,1],d[:,0])); r=np.hypot(*d.T)
zp=lambda X: X[...,0]*PZ[0]+X[...,1]*PZ[1]+PZ[2]
v=W[:,2]-zp(W)
# corner radius per 0.5deg from wall verts (v .6..2.5), then smooth
Z=(th>T0-6)&(th<T1+6)&(r>55)&(v<3)
bins=np.arange(T0-5,T1+5.01,0.5); rcb=[]
for b in bins:
    s=Z&(np.abs(th-b)<0.5)&(v>0.6)&(v<2.5)
    pl=Z&(np.abs(th-b)<0.5)&(np.abs(v)<0.003)
    if pl.sum()==0: rcb.append(np.nan); continue
    s&=r>r[pl].max()-1.5
    rcb.append(np.median(r[s]) if s.sum()>=3 else np.nan)
rcb=np.array(rcb); ok=~np.isnan(rcb); print('bins ok',ok.sum(),'/',len(ok)); bins=bins[ok]; rcb=rcb[ok]; k=np.ones(7)/7; rcs=np.convolve(np.pad(rcb,3,mode='edge'),k,'valid')
rc=lambda t: np.interp(t,bins,rcs)
u=rc(th)-r
inr=(th>=T0)&(th<=T1)
plane=np.abs(v)<0.003
S=inr&Z&(u<UW)&(v<VW)&(v>-0.05)
# faces to delete
dele=[f for f in bm.faces if any(S[x.index] for x in f.verts)]
loopE=set()
for f in dele:
    for e in f.edges: loopE.add(e)
# boundary edges of deleted region = edges with exactly one deleted face
ds=set(dele)
bnd=[e for e in loopE if sum(1 for f in e.link_faces if f in ds)==1]
bm.faces.ensure_lookup_table()
adj={}
for e in bnd:
    a_,b_=e.verts[0].index,e.verts[1].index; adj.setdefault(a_,[]).append(b_); adj.setdefault(b_,[]).append(a_)
bad=[k for k,x in adj.items() if len(x)!=2]
if bad:
    info=[(round(float(th[k]),2),round(float(u[k]),3),round(float(v[k]),3),len(adj[k])) for k in bad[:30]]
    raise ValueError('nonsimple %d of %d: %s'%(len(bad),len(adj),info))
start=next(iter(adj)); loop=[start]; prev=None
while True:
    nx=[x for x in adj[loop[-1]] if x!=prev][0]
    if nx==start: break
    prev=loop[-1]; loop.append(nx)
assert len(loop)==len(adj),'multiple loops'
isP=v[loop]<0.25
tr=np.where(isP!=np.roll(isP,1))[0]
if len(tr)!=2:
    info=[[(round(float(th[loop[j%len(loop)]]),2),round(float(u[loop[j%len(loop)]]),3),round(float(v[loop[j%len(loop)]]),4)) for j in range(t-3,t+3)] for t in tr]
    raise ValueError('transitions %d: %s'%(len(tr),info))
# rotate so loop starts at first plane vertex after a wall run
i0=tr[0] if isP[tr[0]] else tr[1]
loop=loop[i0:]+loop[:i0]; isP=v[loop]<0.25
np_=int(isP.sum()); A=loop[:np_]; B=loop[np_:]   # A plane chain, B wall chain (closing back to A[0])
# corner radius from wall chain (vertical wall): smooth r of B verts with v>=0.4
Bw=[i for i in B if v[i]>=0.4]; tBw=th[Bw]; rBw=r[Bw]; oo=np.argsort(tBw); tBw,rBw=tBw[oo],rBw[oo]
kk=9; rBs=np.convolve(np.pad(rBw,kk//2,mode='edge'),np.ones(kk)/kk,'valid')
print('wall chain n',len(Bw),'raw-smooth max %.3f'%np.abs(rBw-rBs).max())
rc=lambda t: np.interp(t,tBw,rBs); rcs=rBs
u=rc(th)-r
cA,cB=A[0],A[-1]  # plane verts adjacent to wall run = end corners
ta,tb=th[cA],th[cB]
lo,hi=min(ta,tb),max(ta,tb)
Rm=rcs.mean(); dt=math.degrees(SP/Rm)
tg=np.arange(lo+dt,hi-dt*0.5,dt)
# corner verts world
cw=np.c_[c[0]+rc(tg)*np.cos(np.radians(tg)), c[1]+rc(tg)*np.sin(np.radians(tg))]
cw=np.c_[cw, zp(np.c_[cw,np.zeros(len(cw))])]
# order corner from end matching A[-1] side? Plane polygon: A (cA..cB) then corner from cB back to cA
if tb>ta: cseq=list(range(len(tg)))[::-1]
else: cseq=list(range(len(tg)))
s_of=lambda t: np.radians(t)*Rm
# plane polygon coords (s,u)
P2=[(s_of(th[i]),u[i]) for i in A]+[(s_of(tg[j]),0.0) for j in cseq]
res=delaunay_2d_cdt([Vector(p) for p in P2],[],[list(range(len(P2)))],1,1e-9)
assert len(res[0])==len(P2),'plane CDT added verts'
faces_plane=res[2]; omap=[ov[0] for ov in res[3]]
# wall polygon: B chain runs from vertex after cB around to before cA; polygon = cB, B..., cA, corner cA->cB
B_full=[cB]+B+[cA]
cseq2=cseq[::-1]
Q2=[(s_of(th[i]),max(v[i],0.0)) for i in B_full]+[(s_of(tg[j]),0.0) for j in cseq2]
res2=delaunay_2d_cdt([Vector(p) for p in Q2],[],[list(range(len(Q2)))],1,1e-9)
assert len(res2[0])==len(Q2),'wall CDT added verts'
omap2=[ov[0] for ov in res2[3]]
# create corner verts
newV=[]
for p in cw:
    lc=inv[:3,:3]@p+inv[:3,3]; newV.append(bm.verts.new(lc))
bm.verts.index_update()
bmesh.ops.delete(bm,geom=dele,context='FACES_ONLY')
# remove now-loose strip verts
loose=[x for x in bm.verts if not x.link_faces and x not in newV]
bmesh.ops.delete(bm,geom=loose,context='VERTS')
def mk(tris,refs,expect):
    out=[]
    for t in tris:
        vs=[refs[i] for i in t]
        P=np.array([tuple(m[:3,:3]@np.array(x.co)+m[:3,3]) for x in vs])
        nn=np.cross(P[1]-P[0],P[2]-P[0]); ar=np.linalg.norm(nn)/2
        cen=P.mean(0)
        if expect=='down': ok=nn[2]<0
        else:
            rad=np.r_[cen[:2]-c,0]; ok=nn@rad>0
        if not ok: vs=vs[::-1]
        out.append((bm.faces.new(vs),ar))
    return out
refsA=[VV[i] for i in A]+[newV[j] for j in cseq]
refsA=[refsA[i] for i in omap]
fa=mk(faces_plane,refsA,'down')
refsB=[VV[i] for i in B_full]+[newV[j] for j in cseq2]
refsB=[refsB[i] for i in omap2]
fb=mk(res2[2],refsB,'out')
nm1=sum(1 for e in bm.edges if not e.is_manifold)
areas=[a for _,a in fa+fb]
# connected components
bm.verts.ensure_lookup_table(); bm.verts.index_update()
seen=np.zeros(len(bm.verts),bool); comps=0
for sv in bm.verts:
    if seen[sv.index]: continue
    comps+=1; st=[sv]; seen[sv.index]=True
    while st:
        x=st.pop()
        for e in x.link_edges:
            y=e.other_vert(x)
            if not seen[y.index]: seen[y.index]=True; st.append(y)
vol0=bk.data and None
rep={'deleted_faces':len(dele),'removed_verts':len(loose),'corner_verts':len(newV),'new_faces':len(fa)+len(fb),
 'nonmanifold_before':nm0,'nonmanifold_after':nm1,'components':comps,'min_new_area':float(min(areas)),'theta_ends':[float(ta),float(tb)],
 'corner_r_range':[float(rcs.min()),float(rcs.max())],'max_v_deleted':float(v[S].max()),'max_z_deleted':float(W[S,2].max())}
print(json.dumps(rep))
if nm1!=0 or comps!=1 or min(areas)<1e-6: raise ValueError('validation failed '+json.dumps(rep))
me2=bpy.data.meshes.new('_SC_Rest_Rebuild_underbrim'); bm.to_mesh(me2); bm.free()
for mat in o.data.materials: me2.materials.append(mat)
old=o.data; o.data=me2
assert o.data==me2
me2.update()
print('applied; old mesh kept as',old.name)
