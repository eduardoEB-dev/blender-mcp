"""read the sliced gcode back: 6_check.py <X2D|P1S> <plate>: position, things starting in air, solid zone, fuzzy where painted"""
import sys,re,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as ni
from scipy.spatial import cKDTree
pr,pl=sys.argv[1],sys.argv[2]; Z=np.load("placed.npz"); names=sorted({k.split("__")[1] for k in Z if k.startswith(pl+"__")}); S=.2
Vs=[];Ts=[];Ms=[];Id=[];n0=0
for i,n in enumerate(names): v=Z[f"{pl}__{n}__v"].astype(float); t=Z[f"{pl}__{n}__t"]; m=Z[f"{pl}__{n}__m"]; Vs.append(v); Ts.append(t+n0); Ms.append(m if len(m) else np.zeros(len(t),bool)); Id.append(np.full(len(t),i)); n0+=len(v)
c=np.concatenate(Vs); t=np.concatenate(Ts); msk=np.concatenate(Ms); idd=np.concatenate(Id); T=c[t]
num=re.compile(r"([XYEIJ])(-?\d*\.?\d+)"); L={}; x=y=z=0.; ty=""; h=.2; ow=[]; kind={}
for l in open(f"sl/{pr}_{pl}/plate_{pl}.gcode",errors="ignore"):
    a=l[0]
    if a==";":
        if l.startswith("; FEATURE:"): ty=l[10:].strip()
        elif l.startswith("; Z_HEIGHT:"): z=float(l[11:])
        elif l.startswith("; LAYER_HEIGHT:"): h=float(l[15:])
    elif a=="G" and l[1] in "0123" and l[2]==" ":
        q={k:float(v) for k,v in num.findall(l.split(";")[0])}; nx,ny=q.get("X",x),q.get("Y",y)
        if q.get("E",0)>0 and (nx!=x or ny!=y) and ty not in("Brim","Custom","Flush"):
            L.setdefault(round(z,3),[h,[],[]])[2 if "upport" in ty else 1].append((x,y,nx,ny)); d=((nx-x)**2+(ny-y)**2)**.5; kind.setdefault(ty,{}); kind[ty][round(z,3)]=kind[ty].get(round(z,3),0)+d
            if ty=="Outer wall": ow.append((x,y,nx,ny,z-h/2,d,l[1]=="1"))
        x,y=nx,ny
ow=np.array(ow); w=ow[:,2:4]; print(f"== {pr} plate {pl}",names); print("  outer wall x/y",w.min(0).round(1),w.max(0).round(1),"mesh",c.min(0)[:2].round(1),c.max(0)[:2].round(1),"top z",max(L),"mesh",c[:,2].max().round(2),"support mm",round(sum(sum(v.values()) for k,v in kind.items() if "upport" in k)))
if pl=="1":
    sp=kind.get("Sparse infill",{}); so=kind.get("Internal solid infill",{}); print("  sparse infill z",min(sp),"..",max(sp),"| solid infill below 45: layers",sum(u<=45.05 for u in so),"of",sum(u<=45.05 for u in L if L[u][1]),"| sparse mm below 44.9:",round(sum(v for u,v in sp.items() if u<44.9)))
if msk.any():
    kt=cKDTree(T.mean(1)); r=np.random.default_rng(0).permutation(len(ow))[:200000]; mid=np.c_[(ow[r,0]+ow[r,2])/2,(ow[r,1]+ow[r,3])/2,ow[r,4]]; dd,j=kt.query(mid,workers=-1); ok=dd<1.5; f=msk[j]; ln=ow[r,5]
    for i,n in enumerate(names):
        for lab,q in(("painted",f),("not painted",~f)):
            e=ok&q&(idd[j]==i)
            if e.sum()>50: a=ln[e]; print("  ",n,lab,"wall mm share in fuzzy-size steps (.2-.9 mm):",round(float(a[(a>.2)&(a<.9)].sum()/a.sum()),2),"n",int(e.sum()))
mn=c.min(0)[:2]-3; W=np.ceil((c.max(0)[:2]+3-mn)/S).astype(int); lo=T[:,:,2].min(1); hi=T[:,:,2].max(1); od=np.argsort(lo); los=lo[od]; mh=(hi-lo).max()
def sec(zc):
    ix=od[np.searchsorted(los,zc-mh-1e-6):np.searchsorted(los,zc)]; ix=ix[hi[ix]>zc]; v=T[ix]; s=v[:,:,2]>zc; o=np.where(s.sum(1)==1,s.argmax(1),(~s).argmax(1)); r=np.arange(len(v)); A,B,C=v[r,o],v[r,(o+1)%3],v[r,(o+2)%3]; f=lambda B:((A+(B-A)*((zc-A[:,2])/(B[:,2]-A[:,2]))[:,None])[:,:2]-mn)/S; p,q=f(B),f(C); tog=np.zeros((W[1],W[0]+1),int); r0=np.ceil(np.minimum(p[:,1],q[:,1])-.5).astype(int); r1=np.ceil(np.maximum(p[:,1],q[:,1])-.5).astype(int); n=r1-r0; i=np.repeat(np.arange(len(p)),n); rr=np.concatenate([np.arange(a,b) for a,b in zip(r0,r1)]) if n.sum() else np.zeros(0,int)
    xx=p[i,0]+(rr+.5-p[i,1])/(q[i,1]-p[i,1])*(q[i,0]-p[i,0]); np.add.at(tog,(rr,np.clip(np.ceil(xx-.5).astype(int),0,W[0])),1); return (np.cumsum(tog,1)%2==1)[:,:-1]
sm={}
for u in L:
    if L[u][2]:
        im=Image.new("1",tuple(int(v) for v in W)); dr=ImageDraw.Draw(im)
        for a in L[u][2]: dr.line([((a[0]-mn[0])/S,(a[1]-mn[1])/S),((a[2]-mn[0])/S,(a[3]-mn[1])/S)],fill=1,width=3)
        sm[u]=np.array(im)
prev=None; res=[]; hs={}
su=np.array(sorted(sm))
for u in [u for u in sorted(L) if L[u][1]]:
    cur=sec(u-L[u][0]/2+1e-5)
    if prev is not None:
        o=cur&~ni.binary_dilation(prev,iterations=2); near=[sm[w] for w in su[(su>u-1.2)&(su<u-.05)]]; s=ni.binary_dilation(np.any(near,0),iterations=8) if near else np.zeros_like(cur)
        for A,tst in((cur,1),(o&~s,0)):
            lab,n=ni.label(A)
            for j,q in enumerate(ni.find_objects(lab)):
                m=lab[q]==j+1; a=m.sum()*S*S; P=(a,(q[1].start+q[1].stop)/2*S+mn[0],(q[0].start+q[0].stop)/2*S+mn[1],u)
                if tst and a>.3 and not (m&ni.binary_dilation(prev,iterations=1)[q]).any(): res.append(("STARTS IN AIR" if not (m&s[q]).any() else "starts on support",*P))
                if not tst and a>3: res.append(("overhang >.4 mm, no support",*P))
    prev=cur
nm=lambda r:names[int(idd[np.argmin(((T.mean(1)-np.array(r[2:5]))**2).sum(1))])]
for k in("STARTS IN AIR","overhang >.4 mm, no support","starts on support"):
    q=sorted([r for r in res if r[0]==k],key=lambda r:-r[1]); print("  ",k,len(q),"|"," ; ".join("%s %.1f mm2 @ %.0f,%.0f,%.2f"%(nm(r),*r[1:]) for r in q[:6]))
