"""seam paint for the hat parts (user 2026-12-26: seams under the brim / under the hat, not on visible edges).  blender -b --python 3b_seam.py   (cwd = work folder, reads ok/*.npz, writes seam/<Part>.npy, True = put the seam here)
Per layer outline the best place it crosses is taken: 0 hidden joint face, 1 candle pocket wall (behind the jar), 2 faces down (brim underside), 3 least visible bit."""
import bpy,sys,os,glob,re,numpy as np
from mathutils.bvhtree import BVHTree; from mathutils.kdtree import KDTree; from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__)); s4=open(os.path.join(HERE,"4_build.py"),encoding="utf-8").read(); exec(s4[s4.index("W,BR,RD,BK,BG="):s4.index("PLATES=")]); exec(s4[s4.index("def frame("):s4.index("O=[]")])
M={os.path.basename(f)[:-4]:(lambda z:(z["v"],z["t"]))(np.load(f)) for f in glob.glob("ok/*.npz")}; vs=[];ts=[];n0=0
for v,t in M.values(): vs.append(v); ts.append(t+n0); n0+=len(v)
T=BVHTree.FromPolygons(np.concatenate(vs).tolist(),np.concatenate(ts).tolist(),all_triangles=True)
i=np.arange(160)+.5; ph=np.arccos(1-2*i/160); th=np.pi*(1+5**.5)*i; D=np.c_[np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)]
JAR=(454.31,2.69); os.makedirs("seam",exist_ok=True)
for k in("Hat","Brim","Cuff"):
    v,t=M[k]; p=v[t]; cr=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); nn=cr/np.maximum(np.linalg.norm(cr,axis=1),1e-15)[:,None]; c=p.mean(1)
    key=np.c_[np.round(c/1.5).astype(int),np.round(nn*1.5).astype(int)]; _,fi,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); r=np.zeros(len(fi))
    for j,f in enumerate(fi):
        o=Vector(c[f]+nn[f]*.03); w=D@nn[f]
        for d,q in zip(D[w>.05],w[w>.05]):
            if T.ray_cast(o,Vector(d),500)[0] is None: r[j]+=q/40
    vis=r[inv]; hid=vis<.02
    e=c-[*JAR,0]; rad=np.hypot(e[:,0],e[:,1]); pocket=(rad<53.5)&((nn[:,:2]*e[:,:2]).sum(1)<-.8*rad) if k=="Hat" else np.zeros(len(t),bool)
    # keep the hidden zone 1.5 mm away from anything you can see
    sv=np.where(~hid&~pocket)[0]; kd=KDTree(len(sv)); [kd.insert(c[f],q) for q,f in enumerate(sv)]; kd.balance(); hf=np.where(hid)[0]; far=np.zeros(len(t),bool); far[hf]=[kd.find(c[f])[2]>1.5 for f in hf]
    tier=np.full(len(t),3); tier[nn[:,2]<-.55]=2
    if k=="Brim":   # underside: stay 4 mm away from the rim (faces that do not point down)
        up=np.where((nn[:,2]>-.35)&~hid)[0]; k2=KDTree(len(up)); [k2.insert(c[f],q) for q,f in enumerate(up)]; k2.balance(); d=np.where(tier==2)[0]; tier[d]=[2 if k2.find(c[f])[2]>4 else 3 for f in d]
    if k=="Hat": top=np.array([pocket[f] for f in range(len(t))]); tier[pocket]=1
    tier[far]=0
    sp=[q for q in SPEC if q[0]==k][0]; F=frame(sp[3]); z=v@F[2]; z-=z.min(); lay=sp[6]; tz=z[t]; lo,hi=tz.min(1),tz.max(1); H=z.max(); out=np.zeros(len(t),bool); cnt=np.zeros(4,int); worst=[]
    ek=np.sort(np.stack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]],1),2); eid=(ek[...,0].astype(np.int64)*len(v)+ek[...,1]); ln=np.linalg.norm(p.max(1)-p.min(1),axis=1)
    L=[.1]+list(np.arange(.2+lay/2,H,lay)); od=np.argsort(lo); los=lo[od]; mx=(hi-lo).max()
    for u in L:
        u+=1.3e-5; ix=od[np.searchsorted(los,u-mx):np.searchsorted(los,u)]; ix=ix[hi[ix]>u]
        if not len(ix): continue
        a=tz[ix]>u; cross=np.stack([a[:,0]!=a[:,1],a[:,1]!=a[:,2],a[:,2]!=a[:,0]],1); g=eid[ix][cross].reshape(-1,2); q,inv2=np.unique(g,return_inverse=True); g=inv2.reshape(-1,2); par=np.arange(len(q))
        while True:
            m=np.minimum(par[g[:,0]],par[g[:,1]]); b=par.copy(); np.minimum.at(b,g[:,0],m); np.minimum.at(b,g[:,1],m); b=b[b]
            if (b==par).all(): break
            par=b
        lab=par[g[:,0]]
        for l in np.unique(lab):
            f=ix[lab==l]
            if ln[f].sum()<3: continue
            for w in range(4):
                h=f[tier[f]==w]
                if ln[h].sum()>(2.5 if w<3 else 0): break
            if w==3: h=h[vis[h]<=np.quantile(vis[h],.1)+1e-9]; worst.append(round(u,2))
            if w==1: zz=c[h][:,2]; h=h[zz<=np.quantile(zz,.5)]     # deep in the pocket, not at the rim
            out[h]=True; cnt[w]+=1
    np.save("seam/"+k+".npy",out); print("[",k,"outlines per place: hidden",cnt[0],"pocket",cnt[1],"faces down",cnt[2],"visible",cnt[3],"| visible ones at height",worst[:3],"..",worst[-3:],"of",round(H,1),flush=True)
