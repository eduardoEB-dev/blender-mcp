import sys,re,numpy as np,matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
def gc(k):
    x=y=z=0; ty=""; L={}; w=.42
    for l in open(f"o_{k}/plate_1.gcode",errors="ignore"):
        if l[0]==";":
            if l.startswith("; FEATURE:"): ty=l[10:].strip()
            elif l.startswith("; Z_HEIGHT:"): z=float(l[11:])
            continue
        if l[:3] in("G1 ","G2 ","G3 ","G0 "):
            q=dict((m[0],float(m[1:])) for m in re.findall(r"[XYE]-?\d*\.?\d+",l.split(";")[0])); nx,ny=q.get("X",x),q.get("Y",y)
            if q.get("E",0)>0 and (nx,ny)!=(x,y): L.setdefault(round(z,2),[]).append(((x-128,y-128),(nx-128,ny-128),ty))
            x,y=nx,ny
    return L
def sec(k,zc):
    d=np.load(k+"_p.npz"); T=d["c"][d["t"]]; m=(T[:,:,2].min(1)<zc)&(T[:,:,2].max(1)>zc); v=T[m]; s=v[:,:,2]>zc; o=np.where(s.sum(1)==1,s.argmax(1),(~s).argmax(1)); r=np.arange(len(v)); A,B,C=v[r,o],v[r,(o+1)%3],v[r,(o+2)%3]; f=lambda B:(A+(B-A)*((zc-A[:,2])/(B[:,2]-A[:,2]))[:,None])[:,:2]; return np.stack([f(B),f(C)],1)
col={"Outer wall":"red","Inner wall":"orange","Sparse infill":"0.75","Internal solid infill":"skyblue","Top surface":"skyblue","Bottom surface":"skyblue","Gap infill":"lime","Overhang wall":"magenta","Bridge":"purple"}
k=sys.argv[1]; L=gc(k); zs=np.array(sorted(L)); V=[tuple(map(float,a.split(","))) for a in sys.argv[2:]]
fig,ax=plt.subplots(2,(len(V)+1)//2,figsize=(20,20 if k!="Brim" else 24)); 
for a,(z0,cx,cy,h) in zip(ax.flat,V):
    u=zs[abs(zs-z0).argmin()]
    for ty in {s[2] for s in L[u]}:
        if "upport" in ty or ty=="Brim": continue
        a.add_collection(LineCollection([s[:2] for s in L[u] if s[2]==ty],colors=col.get(ty,"blue"),lw=1.6))
    a.add_collection(LineCollection(sec(k,u-.08+1e-5),colors="black",lw=.7)); a.set_xlim(cx-h,cx+h); a.set_ylim(cy-h,cy+h); a.set_aspect("equal"); a.set_title(f"{k} z {u}")
plt.tight_layout(); plt.savefig(f"v_{k}.png",dpi=70)
