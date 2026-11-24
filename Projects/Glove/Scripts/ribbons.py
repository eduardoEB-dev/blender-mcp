"""Option C step 1: swept lace ribbons on clean body -> ../STL/Ribbons_Front_raw.stl. Width = true plan outline; dome top + plumb walls = no undercut."""
import numpy as np
from scipy import ndimage as ni
from scipy.ndimage import map_coordinates as mc, gaussian_filter1d as g1
from lace_paths import TOP, RIGHT, LOWER
G,X0,Z0=.1,-47.,-1.
EMBED=.5; ARCH=.55; P=3.2; NU=17; DS=.2
m=np.load('maps_clean.npz'); Mf=np.load('maps.npz')['Mf']
_r=np.load('ref_warp.npy'); ED=ni.distance_transform_edt(ni.gaussian_filter(_r.mean(2),2)<.3)*G   # half width of dark lace in warped photo
_in=ni.distance_transform_edt(Mf)*G; _ix=ni.distance_transform_edt(_in<1.,return_distances=False,return_indices=True)
def snap(p):
    """pull control points 1 mm inside body outline"""
    o=[]
    for x,z in p:
        c,r_=int((x-X0)/G),int((z-Z0)/G); a,b=_ix[0][r_,c],_ix[1][r_,c]; o.append(((b+.5)*G+X0,(a+.5)*G+Z0))
    return o
S=ni.gaussian_filter(np.where(Mf,m['Hf'],0),6)/(ni.gaussian_filter(Mf*1.,6)+1e-6)
def sample(x,z): return mc(S,[(z-Z0)/G-.5,(x-X0)/G-.5],order=1,mode='nearest')
def spline(p):
    p=np.array(p,float)
    if len(p)==2: q=p
    else:
        p=np.r_[[2*p[0]-p[1]],p,[2*p[-1]-p[-2]]]; o=[]
        for i in range(1,len(p)-2):
            t=np.linspace(0,1,24,endpoint=False)[:,None]; a,b,c,e=p[i-1:i+3]
            o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-e)*t**2+(3*b-a-3*c+e)*t**3))
        q=np.vstack(o+[p[-2][None]])
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
    return q,s
def ribbon(name,pts,W,over,others):
    q,s=spline(pts); Ln=s[-1]; R=W/2; T=np.clip(.36*W,.55,1.2)
    th=np.linspace(0,np.pi/2,14)[1:]; ends=R*(1-np.cos(th))      # stations dense at ends for round caps
    st=np.unique(np.r_[.004,ends,np.arange(R,Ln-R,DS),Ln-R,Ln-ends,Ln-.004])
    st=st[np.r_[True,np.diff(st)>1e-3]]
    c=np.c_[np.interp(st,s,q[:,0]),np.interp(st,s,q[:,1])]
    t=np.gradient(c,st,axis=0); t=np.c_[g1(t[:,0],3,mode='nearest'),g1(t[:,1],3,mode='nearest')]; t/=np.linalg.norm(t,axis=1,keepdims=True); n=np.c_[-t[:,1],t[:,0]]
    e=np.minimum(st,Ln-st); hw=R*np.sqrt(np.clip(1-(1-np.clip(e/R,0,1))**2,1e-4,1))
    ma=mc(ED,[(c[:,1]-Z0)/G-.5,(c[:,0]-X0)/G-.5],order=1); rel=g1(np.clip(np.where(ma<.3,R,ma)/R,1.,1.15),int(2/DS),mode='nearest'); hw=hw*rel   # width follows art, stays smooth
    l=np.linspace(-1,1,NU); u=np.sign(l)*np.abs(l)**.7           # bunch toward edges
    px=c[:,0,None]+n[:,0,None]*hw[:,None]*u; pz=c[:,1,None]+n[:,1,None]*hw[:,None]*u
    sf=sample(px,pz)
    # rigid-ish base: smooth center + cross tilt, lifted so no edge is buried
    b0=sf[:,NU//2]; sg=max(3,int(1.2/DS)); bc=g1(b0,sg,mode='nearest')
    tilt=g1((sample(c[:,0]+n[:,0]*R,c[:,1]+n[:,1]*R)-sample(c[:,0]-n[:,0]*R,c[:,1]-n[:,1]*R))/2,sg,mode='nearest')
    lin=bc[:,None]+tilt[:,None]*u*(hw/R)[:,None]
    lift=g1(np.maximum((sf-lin).max(1),0),sg,mode='nearest'); base=lin+lift[:,None]
    Tt=np.full(len(st),T)
    if over:
        for oq in others:
            dd=np.hypot(c[:,None,0]-oq[None,:,0],c[:,None,1]-oq[None,:,1]).min(1)
            if dd.min()<.3:
                i=dd.argmin(); Tt+=over*ARCH*np.exp(-.5*((st-st[i])/2.)**2)
    cap=np.sqrt(np.clip(1-(1-np.clip(e/R,0,1))**2,0,1))
    prof=(1-np.abs(u)**P)**(1/P)
    top=base+.02+(Tt*cap)[:,None]*prof[None,:]
    bot=np.repeat(sf.min(1,keepdims=True)-EMBED,NU,1)
    N=len(st); ring=2*NU
    V=np.zeros((N*ring,3))
    V[:,0]=np.c_[px,px[:,::-1]].ravel(); V[:,2]=np.c_[pz,pz[:,::-1]].ravel()
    V[:,1]=-np.c_[top,bot[:,::-1]].ravel()
    F=[]
    for i in range(N-1):
        for j in range(ring):
            a,b=i*ring+j,i*ring+(j+1)%ring; c2,e2=a+ring,b+ring
            F+=[(a,c2,b),(b,c2,e2)]
    V=np.vstack([V,V[:ring].mean(0),V[-ring:].mean(0)]); c0,c1=len(V)-2,len(V)-1  # end cap fans
    for j in range(ring):
        F.append((c0,j,(j+1)%ring)); F.append((c1,(N-1)*ring+(j+1)%ring,(N-1)*ring+j))
    F=np.array(F)
    Tv=V[F]; vol=np.einsum('ij,ij->i',Tv[:,0],np.cross(Tv[:,1],Tv[:,2])).sum()/6
    if vol<0: F=F[:,[0,2,1]]; vol=-vol
    out=(~mc(Mf.astype(float),[(c[:,1]-Z0)/G-.5,(c[:,0]-X0)/G-.5],order=1).__ge__(.5)).mean()
    print(name,'len',round(Ln,1),'W',W,'rel',round(rel.min(),2),round(rel.max(),2),'off body',round(out,2),'top',round(top.max(),2))
    return V,F,top.max()
def write(path,parts):
    Ts=np.vstack([V[F] for V,F,_ in parts]); nr=np.cross(Ts[:,1]-Ts[:,0],Ts[:,2]-Ts[:,0])
    a=np.zeros(len(Ts),dtype=np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')])); a['n']=nr/(np.linalg.norm(nr,axis=1,keepdims=True)+1e-12); a['v']=Ts.reshape(-1,9)
    with open(path,'wb') as f: f.write(b'\0'*80); f.write(np.uint32(len(Ts)).tobytes()); a.tofile(f)
if __name__=='__main__':
    L=[(n,snap(p),w,o) for n,p,w,o in TOP+RIGHT+LOWER]; Q=[spline(p)[0] for _,p,_,_ in L]; parts=[]
    for i,(nm,p,w,ov) in enumerate(L): parts.append(ribbon(nm,p,w,ov,[Q[j] for j in range(len(L)) if j!=i]))
    write('../STL/Ribbons_Front_raw.stl',parts)
    print('highest ribbon top',round(max(t for *_,t in parts),2))
