"""areas that start in air, and overhang left without support under it"""
import sys,re,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as ni
k=sys.argv[1]; S=.2; L={}; x=y=z=0.; ty=""; h=.2
for l in open(f"o_{k}/plate_1.gcode",errors="ignore"):
    if l[0]==";":
        if l.startswith("; FEATURE:"): ty=l[10:].strip()
        elif l.startswith("; Z_HEIGHT:"): z=float(l[11:])
        elif l.startswith("; LAYER_HEIGHT:"): h=float(l[15:])
        continue
    if l[:3] in("G1 ","G2 ","G3 ","G0 "):
        q=dict((m[0],float(m[1:])) for m in re.findall(r"[XYE]-?\d*\.?\d+",l.split(";")[0])); nx,ny=q.get("X",x),q.get("Y",y)
        if q.get("E",0)>0 and (nx,ny)!=(x,y) and ty not in("Brim","Custom","Flush"): L.setdefault(round(z,3),[h,[],[]])[2 if "upport" in ty else 1].append(((x-128,y-128),(nx-128,ny-128)))
        x,y=nx,ny
d=np.load(k+"_p.npz"); c,t=d["c"],d["t"]; T=c[t]; lo=T[:,:,2].min(1); hi=T[:,:,2].max(1); mn=c.min(0)[:2]-3; W=np.ceil((c.max(0)[:2]+3-mn)/S).astype(int)
def sec(zc):
    v=T[(lo<zc)&(hi>zc)]; s=v[:,:,2]>zc; o=np.where(s.sum(1)==1,s.argmax(1),(~s).argmax(1)); r=np.arange(len(v)); A,B,C=v[r,o],v[r,(o+1)%3],v[r,(o+2)%3]; f=lambda B:((A+(B-A)*((zc-A[:,2])/(B[:,2]-A[:,2]))[:,None])[:,:2]-mn)/S; p,q=f(B),f(C); tog=np.zeros((W[1],W[0]+1),int); r0=np.ceil(np.minimum(p[:,1],q[:,1])-.5).astype(int); r1=np.ceil(np.maximum(p[:,1],q[:,1])-.5).astype(int); n=r1-r0; i=np.repeat(np.arange(len(p)),n); rr=np.concatenate([np.arange(a,b) for a,b in zip(r0,r1)]) if n.sum() else np.zeros(0,int)
    xx=p[i,0]+(rr+.5-p[i,1])/(q[i,1]-p[i,1])*(q[i,0]-p[i,0]); np.add.at(tog,(rr,np.clip(np.ceil(xx-.5).astype(int),0,W[0])),1); return (np.cumsum(tog,1)%2==1)[:,:-1]
zs=[u for u in sorted(L) if L[u][1]]; allz=sorted(L); prev=None; sup=[]; res=[]; inv=0
sm={}
for u in allz:
    if L[u][2]:
        im=Image.new("1",tuple(int(v) for v in W)); dr=ImageDraw.Draw(im)
        for a,b in L[u][2]: dr.line([tuple((np.array(a)-mn)/S),tuple((np.array(b)-mn)/S)],fill=1,width=3)
        sm[u]=np.array(im)
for u in zs:
    cur=sec(u-L[u][0]/2+1e-5)
    if prev is not None:
        o=cur&~ni.binary_dilation(prev,iterations=2)     # reaches >0.4 mm past the layer below
        near=[sm[w] for w in sm if u-1.2<w<u-.05]; s=np.any(near,0) if near else np.zeros_like(cur); s=ni.binary_dilation(s,iterations=8)
        lab,n=ni.label(cur); 
        for j,sl in enumerate(ni.find_objects(lab)):
            m=lab[sl]==j+1
            if m.sum()*S*S>.3 and not (m&ni.binary_dilation(prev,iterations=1)[sl]).any(): res.append(("STARTS IN AIR" if not (m&s[sl]).any() else "starts on support",m.sum()*S*S,(sl[1].start+sl[1].stop)/2*S+mn[0],(sl[0].start+sl[0].stop)/2*S+mn[1],u))
        lab,n=ni.label(o&~s)
        for j,sl in enumerate(ni.find_objects(lab)):
            m=lab[sl]==j+1; a=m.sum()*S*S
            if a>3: res.append(("overhang no support",a,(sl[1].start+sl[1].stop)/2*S+mn[0],(sl[0].start+sl[0].stop)/2*S+mn[1],u))
    prev=cur
print("[",k)
for kind in("STARTS IN AIR","overhang no support","starts on support"):
    q=sorted([r for r in res if r[0]==kind],key=lambda r:-r[1]); print("[  ",kind,len(q)); 
    for r in q[:8]: print("[      mm2 %.1f  print xyz %.1f %.1f %.2f"%r[1:])
