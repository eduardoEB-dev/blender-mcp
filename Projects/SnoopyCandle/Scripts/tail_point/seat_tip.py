"""Step 15 (1/2): crumple under the tail seat's bottom tip. Skin points moved in y only onto a cubic y=f(x,z) fitted to the clean skin round it. in.blend -- out.blend"""
import bpy,bmesh,sys,numpy as np
D=bpy.data; cx,cz=461.,47.6; ss=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1))
def load(n):
    o=D.objects[n]; b=bmesh.new(); b.from_mesh(o.data); off=np.array(o.matrix_world.translation); return o,b,off
def arr(b,off): b.normal_update(); return np.array([v.co[:] for v in b.verts])+off,np.array([v.normal[:] for v in b.verts])
def feat(x,z): x=(x-cx)/8; z=(z-cz)/8; return np.stack([np.ones_like(x),x,z,x*x,x*z,z*z,x**3,x*x*z,x*z*z,z**3],1)
S=[]
for n in("V5_Body","V5_PlushFeet"):
    o,b,off=load(n); p,N=arr(b,off); r=np.hypot(p[:,0]-cx,p[:,2]-cz); k=(r>4.2)&(r<11)&(p[:,1]>50)&(N[:,1]>.3)&(p[:,2]<cz+.5*abs(p[:,0]-cx)-.5)&(abs(p[:,2]-45)>.05); S.append(p[k]); b.free()
S=np.concatenate(S); W=np.ones(len(S))
for _ in range(8): c=np.linalg.lstsq(feat(S[:,0],S[:,2])*W[:,None],S[:,1]*W,rcond=None)[0]; e=S[:,1]-feat(S[:,0],S[:,2])@c; W=1/(1+(e/.05)**2)
print("[ fit pts",len(S),"residual p50/95",np.percentile(abs(e),[50,95]).round(3))
for n in("V5_Body","V5_PlushFeet"):
    o,b,off=load(n)
    def reg():
        p,N=arr(b,off); r=np.hypot(p[:,0]-cx,p[:,2]-cz); dy=feat(p[:,0],p[:,2])@c-p[:,1]; near=(r<6)&(p[:,1]>50)&(abs(dy)<1.2); return p,N,r,dy,near&((N[:,1]>.12))
    nf=len(b.faces)
    if n!="V5_PlushTail":
        p,N,r,dy,k=reg(); b.verts.index_update(); bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>3 and any(k[v.index] for v in f.verts) and abs(f.normal.z)<.99])
        for it in range(8):
            p,N,r,dy,k=reg(); b.verts.index_update(); m0=0
            for L,_,e in sorted([(e.calc_length(),i,e) for i,e in enumerate(b.edges) if k[e.verts[0].index] and k[e.verts[1].index] and e.calc_length()>.5],key=lambda x:-x[0]):
                fs=list(e.link_faces)
                if len(fs)!=2 or any(len(f.verts)!=3 for f in fs) or any(y.calc_length()>L+1e-7 for f in fs for y in f.edges): continue
                op=[next(v for v in f.verts if v not in e.verts) for f in fs]
                if op[0] is op[1]: continue
                m=bmesh.utils.edge_split(e,e.verts[0],.5)[1]; m0+=1
                for f,q in zip(fs,op): bmesh.utils.face_split(f,m,q)
            if not m0: break
    p,N,r,dy,k=reg(); w=k*ss((5.5-r)/2.2)
    # fade out up the seat sides, where the skin bends into the fillet / the tail starts
    w=w*ss((cz+3.2-p[:,2])/1.8)
    if n=="V5_PlushTail": dy=dy-.02
    b.verts.ensure_lookup_table(); m=w*dy
    for i in np.where(w>0)[0]: b.verts[i].co.y+=m[i]
    b.normal_update(); q=w>0
    print("[",n,"faces",nf,"->",len(b.faces),"moved",q.sum(),"p50/95/max",np.percentile(abs(m[q]),[50,95,100]).round(3) if q.any() else 0,"nm",sum(not e.is_manifold for e in b.edges),"folds",sum(e.calc_face_angle(0)>2.6 for e in b.edges)); b.to_mesh(o.data); b.free()
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1],compress=False,copy=True); print("[ WROTE")
