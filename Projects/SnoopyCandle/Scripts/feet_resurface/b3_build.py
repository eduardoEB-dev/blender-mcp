"""Step 12 (3/3): move belly points of V5_Body and V5_PlushFeet onto the shared target; joint stays flat at z 45; no booleans.
blender -b in.blend --python b3_build.py -- out.blend"""
import bpy,bmesh,sys,numpy as np
out=sys.argv[-1]; f=np.load("belly_t.npz"); R,T,w,g,C=[f[k] for k in("R","T","w","g","C")]; st=g[1]-g[0]; n=len(g)
def bil(F,u,v):
    a=np.clip((u-g[0])/st,0,n-1.001); b=np.clip((v-g[0])/st,0,n-1.001); i=a.astype(int); j=b.astype(int); a=a-i; b=b-j
    return (F[i,j]*(1-a)+F[i+1,j]*a)*(1-b)+(F[i,j+1]*(1-a)+F[i+1,j+1]*a)*b
def uv(p):
    d=p-C; r=np.linalg.norm(d,axis=1); h=np.hypot(d[:,0],d[:,1]); ph=np.degrees(np.arctan2(h,-d[:,2])); k=ph/np.maximum(h,1e-9); return d[:,0]*k,d[:,1]*k,r,ph
ss=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1))
def weight(p): u,v,r,ph=uv(p); return np.where((ph<53.5)&(np.abs(r-bil(R,u,v))<.6),bil(w,u,v),0.)
def target(p):
    u,v,r,_=uv(p); q1=C+(p-C)*(bil(T,u,v)/r)[:,None]
    q=p.copy(); d=p[:,:2]-C[:2]; rho=np.linalg.norm(d,axis=1); d=d/np.maximum(rho,1e-9)[:,None]; r0=rho.copy()
    def F(x): q[:,:2]=C[:2]+d*x[:,None]; a,b,rr,_=uv(q); return rr-bil(T,a,b)
    for _ in range(6): e=F(rho); de=(F(rho+.05)-e)/.05; rho=np.clip(rho-e/np.where(np.abs(de)<.15,.15,de),r0-1.5,r0+1.5)
    F(rho); h=ss((4-np.abs(p[:,2]-45))/3.5)[:,None]; return q*h+q1*(1-h)
for name in("V5_Body","V5_PlushFeet"):
    o=bpy.data.objects[name]; me=o.data; M=o.matrix_world.copy(); assert np.allclose(np.array(M)[:3,:3],np.eye(3)); off=np.array(M.translation)
    b=bmesh.new(); b.from_mesh(me); vol=b.calc_volume(); st0=lambda k: print("[",name,k,"faces",len(b.faces),"nonmanifold",sum(not e.is_manifold for e in b.edges)); st0("start")
    P=lambda: np.array([v.co[:] for v in b.verts])+off
    ww=weight(P()); b.verts.index_update(); bmesh.ops.triangulate(b,faces=[x for x in b.faces if len(x.verts)>3 and any(ww[v.index]>0 for v in x.verts)])
    cap=lambda x: all(abs(v.co.z+off[2]-45)<2e-3 for v in x.verts)
    for it in range(14):
        ww=weight(P()); b.verts.index_update(); L0=.7; k=0
        es=sorted([(e.calc_length(),i,e) for i,e in enumerate(b.edges) if ww[e.verts[0].index]>0 and ww[e.verts[1].index]>0 and e.calc_length()>L0],key=lambda t:-t[0])
        for L,_,e in es:
            fs=list(e.link_faces)
            if len(fs)!=2 or any(len(x.verts)!=3 for x in fs) or all(cap(x) for x in fs): continue
            if any(y.calc_length()>L+1e-7 for x in fs if not cap(x) for y in x.edges): continue
            op=[next(v for v in x.verts if v not in e.verts) for x in fs]
            if op[0] is op[1]: continue
            m=bmesh.utils.edge_split(e,e.verts[0],.5)[1]; k+=1
            for x,p in zip(fs,op): bmesh.utils.face_split(x,m,p)
        print("[ pass",it,"long",len(es),"split",k)
        if not k: break
    p=P(); ww=weight(p); q=target(p); nw=p+ww[:,None]*(q-p); rim=np.abs(p[:,2]-45)<2e-3; nw[rim,2]=p[rim,2]
    nw[:,2]=np.where(rim,nw[:,2],np.maximum(nw[:,2],45.002) if name=="V5_Body" else np.where(p[:,2]>40,np.minimum(nw[:,2],44.998),nw[:,2]))
    mv=np.linalg.norm(nw-p,axis=1); mv[ww==0]=0; print("[ moved",(mv>1e-4).sum(),"mm p50/99/max",np.percentile(mv[mv>1e-4],[50,99,100]).round(3))
    b.verts.ensure_lookup_table()
    for i in np.where(ww>0)[0]: b.verts[i].co=nw[i]-off
    b.normal_update(); st0("end"); print("[ volume",round(vol,1),round(b.calc_volume(),1)); b.to_mesh(me); b.free()
bpy.ops.wm.save_as_mainfile(filepath=out,compress=False,copy=True); print("[ WROTE")
