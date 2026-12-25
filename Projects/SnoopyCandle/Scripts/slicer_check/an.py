"""compare gcode with the mesh, layer by layer: skipped thin spots + walls printed inside solid. an.py Part"""
import sys,re,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as ni
k=sys.argv[1]; d=np.load(k+"_p.npz"); c,t=d["c"],d["t"]; S=.08
x=y=z=0.; ty=""; rel=True; w=.42; L={}; hh=.2; ox=oy=0
for l in open(f"o_{k}/plate_1.gcode",errors="ignore"):
    if l[0]==";":
        if l.startswith("; FEATURE:"): ty=l[10:].strip()
        elif l.startswith("; LINE_WIDTH:"): w=float(l[13:])
        elif l.startswith("; Z_HEIGHT:"): z=float(l[11:])
        elif l.startswith("; LAYER_HEIGHT:"): hh=float(l[15:])
        continue
    if l[:3] in("G1 ","G2 ","G3 ","G0 "):
        q=dict((m[0],float(m[1:])) for m in re.findall(r"[XYEIJ]-?\d*\.?\d+",l.split(";")[0])); nx,ny=q.get("X",x),q.get("Y",y)
        if q.get("E",0)>0 and (nx!=x or ny!=y) and z>0 and "upport" not in ty and ty not in("Brim","Skirt","Custom","Prime tower","Flush"):
            pts=[(x,y),(nx,ny)]
            if l[1] in "23" and "I" in q or "J" in q:
                cx,cy=x+q.get("I",0),y+q.get("J",0); r=np.hypot(x-cx,y-cy); a0=np.arctan2(y-cy,x-cx); a1=np.arctan2(ny-cy,nx-cx); da=a1-a0
                if l[1]=="2" and da>=0: da-=2*np.pi
                if l[1]=="3" and da<=0: da+=2*np.pi
                n=max(2,int(abs(da)*r/.2)+1); pts=[(cx+r*np.cos(a0+da*i/n),cy+r*np.sin(a0+da*i/n)) for i in range(n+1)]
            L.setdefault(round(z,3),[hh,[]])[1].append((pts,w,ty=="Outer wall"))
        x,y=nx,ny
zs=sorted(L); allp=np.array([p for u in zs for s in L[u][1][:50] if s[2] for p in s[0]]); mn=c.min(0)[:2]-2; mx=c.max(0)[:2]+2; W=tuple(int(v) for v in np.ceil((mx-mn)/S))
# plate offset between gcode and mesh: match bounds of outer walls (half a line width inside)
aw=np.concatenate([np.array(s[0]) for u in zs for s in L[u][1] if s[2]]); off=(aw.min(0)+aw.max(0))/2-(c.min(0)+c.max(0))[:2]/2; print("[",k,"layers",len(zs),"offset",off.round(2))
tz=c[t][:,:,2]; lo,hi=tz.min(1),tz.max(1); st=max(1,len(zs)//220); miss=[]; deep=[]; ml=0
for u in zs[::st]:
    h,seg=L[u]; zc=u-h/2+1e-5; m=(lo<zc)&(hi>zc); v=c[t[m]]; s=v[:,:,2]>zc; one=np.where(s.sum(1)==1,s.argmax(1),(~s).argmax(1)); r=np.arange(len(v)); A,B,C=v[r,one],v[r,(one+1)%3],v[r,(one+2)%3]
    P=A+(B-A)*((zc-A[:,2])/(B[:,2]-A[:,2]))[:,None]; Q=A+(C-A)*((zc-A[:,2])/(C[:,2]-A[:,2]))[:,None]; p=(P[:,:2]-mn)/S; q=(Q[:,:2]-mn)/S
    # even-odd fill from the raw segments: toggle along x at each pixel-row centre
    tog=np.zeros((W[1],W[0]+1),np.int32); y0=np.minimum(p[:,1],q[:,1]); y1=np.maximum(p[:,1],q[:,1]); r0=np.ceil(y0-.5).astype(int); r1=np.ceil(y1-.5).astype(int); n=r1-r0; i=np.repeat(np.arange(len(p)),n); rr=np.concatenate([np.arange(a,b) for a,b in zip(r0[n>0],r1[n>0])]) if n.any() else np.zeros(0,int)
    xx=p[i,0]+(rr+.5-p[i,1])/(q[i,1]-p[i,1])*(q[i,0]-p[i,0]); np.add.at(tog,(rr,np.clip(np.ceil(xx-.5).astype(int),0,W[0])),1); sec=(np.cumsum(tog,1)%2==1)[:,:-1]
    im=Image.new("1",W); dr=ImageDraw.Draw(im); io=Image.new("1",W); do=ImageDraw.Draw(io)
    for pts,wd,o in seg:
        g=[tuple((np.array(a)-off-mn)/S) for a in pts]; dr.line(g,fill=1,width=max(1,round((wd+.05)/S)),joint="curve")
        if o: do.line(g,fill=1,width=1)
    ex=np.array(im); ow=np.array(io); dist=ni.distance_transform_edt(np.pad(sec,1))[1:-1,1:-1]*S
    mi=sec&(dist<.45)&~ni.binary_dilation(ex,iterations=2); lab,nn=ni.label(mi)
    for j,sl in enumerate(ni.find_objects(lab)):
        ar=(lab[sl]==j+1).sum()*S*S
        if ar>.15: miss.append((ar*st*h,ar,(sl[1].start+sl[1].stop)/2*S+mn[0],(sl[0].start+sl[0].stop)/2*S+mn[1],u))
    dw=ow&(dist>.7); lab,nn=ni.label(dw,np.ones((3,3)))
    for j,sl in enumerate(ni.find_objects(lab)):
        ln=(lab[sl]==j+1).sum()*S
        if ln>1: deep.append((ln,(sl[1].start+sl[1].stop)/2*S+mn[0],(sl[0].start+sl[0].stop)/2*S+mn[1],u))
def groups(a,wi):
    a=np.array(a)
    if not len(a): return []
    X=a[:,-3:]; from_=np.arange(len(a)); 
    from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    e=cKDTree(X).query_pairs(3.,output_type="ndarray"); _,lb=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(a),)*2)); o=[(a[lb==g][:,0].sum(),(lb==g).sum(),X[lb==g].mean(0).round(1),X[lb==g][:,2].min().round(1),X[lb==g][:,2].max().round(1)) for g in range(lb.max()+1)]; return sorted(o,key=lambda q:-q[0])[:8]
print("[",k,"checked every",st,"layers. skipped thin material mm3",round(sum(m[0] for m in miss),2),"spots",len(miss))
for g in groups(miss,0): print("[    skipped mm3 %.2f in %d layers at print xyz %s, z %.1f..%.1f"%(g[0],g[1],g[2],g[3],g[4]))
print("[",k,"walls printed inside solid: mm total",round(sum(m[0] for m in deep)*st))
for g in groups(deep,0): print("[    inner wall mm %.0f in %d layers at print xyz %s, z %.1f..%.1f"%(g[0]*st,g[1],g[2],g[3],g[4]))
