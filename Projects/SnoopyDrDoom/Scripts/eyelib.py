import numpy as np
def load(c,rad):
    d=np.load('ref.npz'); V=d['v']; F=d['f']
    vm=np.linalg.norm(V-c,axis=1)<rad; return V,F,F[vm[F].all(1)]
def frame(ax):
    a=np.cross(ax,[0,0,1.]); a/=np.linalg.norm(a); b=np.cross(ax,a); return a,b
def hmap(V,Fl,O,ax,a,b,us,vs,top=12):
    # rays from O+top*ax going -ax; height (along ax, rel O) of first hit
    T=V[Fl]-O
    Pu=T@a; Pv=T@b; Ph=T@ax
    H=np.full((len(vs),len(us)),np.nan)
    du=us[1]-us[0]
    umin,vmin=us[0],vs[0]
    for k in range(len(T)):
        x=Pu[k]; y=Pv[k]; z=Ph[k]
        i0=max(int(np.floor((x.min()-umin)/du)),0); i1=min(int(np.ceil((x.max()-umin)/du))+1,len(us))
        j0=max(int(np.floor((y.min()-vmin)/du)),0); j1=min(int(np.ceil((y.max()-vmin)/du))+1,len(vs))
        if i0>=i1 or j0>=j1: continue
        det=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
        if abs(det)<1e-12: continue
        U,W=np.meshgrid(us[i0:i1],vs[j0:j1])
        l0=((y[1]-y[2])*(U-x[2])+(x[2]-x[1])*(W-y[2]))/det
        l1=((y[2]-y[0])*(U-x[2])+(x[0]-x[2])*(W-y[2]))/det
        l2=1-l0-l1
        m=(l0>=0)&(l1>=0)&(l2>=0)
        if m.any():
            h=l0*z[0]+l1*z[1]+l2*z[2]
            sub=H[j0:j1,i0:i1]
            sub[m]=np.fmax(sub[m],h[m])
    return H
