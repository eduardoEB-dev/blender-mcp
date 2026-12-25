"""replace the hat skin along the band line by the grid of b6/f.npz and stitch it in (no booleans): blender -b step10d.blend --python 7_stitch.py -- out.blend"""
import bpy,bmesh,sys,numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
out=sys.argv[-1]
if bpy.context.object and bpy.context.object.mode!="OBJECT": bpy.ops.object.mode_set(mode="OBJECT")
g=np.load("b6/f.npz"); th,S,zl,F=(g[k] for k in("th","S","zl","F")); Ht=bpy.data.objects["_TMP_Hat_GreenCurve"]; me=Ht.data; K=1.05
b=bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); b.faces.ensure_lookup_table()
def st(k): print("[",k,"verts",len(b.verts),"faces",len(b.faces),"nonmanifold",sum(not e.is_manifold for e in b.edges))
st("start"); c=np.array([v.co[:] for v in b.verts]); t=np.degrees(np.arctan2(c[:,1],c[:,0]-460))%360; t=np.where(t<100,t+360,t); s=c[:,2]-np.interp(t,th,zl); r=np.hypot(c[:,0]-460,c[:,1])
i=np.clip(np.searchsorted(th,t),0,len(th)-1); j=np.clip(np.searchsorted(S,s),0,len(S)-1); outer=r>F[i,j]-1.3
M=.15; core=outer&(t*K>th[0]*K-M)&(t*K<th[-1]*K+M)&(s>S[0]-M)&(s<S[-1]+M); near=outer&(t*K>th[0]*K-3)&(t*K<th[-1]*K+3)&(s>S[0]-3)&(s<S[-1]+3)
kill=[f for f in b.faces if any(core[v.index] for v in f.verts)]; print("[ old faces out",len(kill),"not on outer skin",sum(not all(near[v.index] for v in f.verts) for f in kill)); sm=kill[0].smooth; mi=kill[0].material_index
bmesh.ops.delete(b,geom=kill,context="FACES")
for _ in range(20):   # no points where the rim touches itself
    bow=[v for v in b.verts if v.link_edges and sum(e.is_boundary for e in v.link_edges)>2]
    if not bow: break
    bmesh.ops.delete(b,geom=list({f for v in bow for f in v.link_faces}),context="FACES")
bmesh.ops.delete(b,geom=[e for e in b.edges if not e.link_faces],context="EDGES"); bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_edges],context="VERTS")
bd={e for e in b.edges if e.is_boundary}; loops=[]
while bd:
    e=bd.pop(); L=[e.verts[0],e.verts[1]]
    while L[-1] is not L[0]:
        n=next(x for x in L[-1].link_edges if x in bd); bd.discard(n); L.append(n.other_vert(L[-1]))
    loops.append(L[:-1])
print("[ rim loops",[len(l) for l in loops]); loops.sort(key=len); 
for l in loops[:-1]:   # loose scraps cut free from the old skin
    seen=set(l); q=list(l)
    while q:
        for e in q.pop().link_edges:
            for y in e.verts:
                if y not in seen: seen.add(y); q.append(y)
    print("[ scrap",len(seen)); assert len(seen)<200; bmesh.ops.delete(b,geom=list(seen),context="VERTS")
L=loops[-1]; lc=np.array([v.co[:] for v in L]); lt=np.degrees(np.arctan2(lc[:,1],lc[:,0]-460))%360; lt=np.where(lt<100,lt+360,lt); lp=np.c_[lt*K,lc[:,2]-np.interp(lt,th,zl)]
nu,nv=F.shape; a=np.radians(th)[:,None]; co=np.stack([460+F*np.cos(a),F*np.sin(a),zl[:,None]+S[None]],-1)
G=np.empty((nu,nv),object)
for x in range(nu):
    for y in range(nv): G[x,y]=b.verts.new(co[x,y])
for x in range(nu-1):
    for y in range(nv-1): f=b.faces.new((G[x,y],G[x+1,y],G[x+1,y+1],G[x,y+1])); f.smooth=sm; f.material_index=mi
rim=[(x,0) for x in range(nu-1)]+[(nu-1,y) for y in range(nv-1)]+[(x,nv-1) for x in range(nu-1,0,-1)]+[(0,y) for y in range(nv-1,0,-1)]
gp=np.array([(th[x]*K,S[y]) for x,y in rim]); ref=np.array([lp[:,0].mean(),0]); P=np.vstack([lp,gp])-ref; V=L+[G[x] for x in rim]; nl,ng=len(L),len(rim); ed=[(k,(k+1)%nl) for k in range(nl)]+[(nl+k,nl+(k+1)%ng) for k in range(ng)]
R=delaunay_2d_cdt([Vector(p) for p in P],ed,[],0,1e-7); print("[ cdt points in/out",len(P),len(R[0])); assert len(R[0])==len(P)
org=[o[0] for o in R[3]]; T=np.array([[org[x] for x in f] for f in R[2]]); ce=P[T].mean(1)
def inside(q,poly):
    n=np.zeros(len(q),bool); p2=np.roll(poly,-1,0)
    for (x1,y1),(x2,y2) in zip(poly,p2):
        k=(y1>q[:,1])!=(y2>q[:,1]); 
        if k.any(): n[k]^=q[k,0]<(x2-x1)*(q[k,1]-y1)/(y2-y1)+x1
    return n
lo,hi=(gp-ref).min(0),(gp-ref).max(0); ingrid=((ce>lo)&(ce<hi)).all(1); T=T[inside(ce,P[:nl])&~ingrid]; print("[ stitch triangles",len(T),"expected",nl+ng)
for f in T: q=b.faces.new([V[k] for k in f]); q.smooth=sm; q.material_index=mi
bmesh.ops.recalc_face_normals(b,faces=b.faces); vol=b.calc_volume(signed=True)
if vol<0: bmesh.ops.reverse_faces(b,faces=b.faces)
st("end"); print("[ volume",round(abs(vol),1)); assert all(e.is_manifold for e in b.edges)
b.to_mesh(me); b.free(); me.update(); bpy.ops.wm.save_as_mainfile(filepath=out,compress=False,copy=True); print("[ WROTE")
