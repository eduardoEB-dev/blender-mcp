"""Shorter nose = round oval dome. Frame: h = mm above the glue plane, x/y across (x sideways, y up along the snout).
h <= A (part that sits in the snout) and the two key pockets stay point for point; above that the skin becomes a dome
that starts on the old outline at h = A (same slope, no crease) and ends TIP mm above the glue plane (was 20.71)."""
import numpy as np
A=2.5; TIP=10.6; TOP=20.7139; G=TIP-A; U=TOP-A; NT=720; TH=np.linspace(-np.pi,np.pi,NT,endpoint=False)
def pocket(x,y,h): return (h<5.3)&(np.abs(x)<9)&(np.abs(x)>1.8)&(y>-1.8)&(y<5.6)
def ring(P,T,lev,c):
    """outline radius(angle) of the mesh cut at height lev"""
    Q=[]; e=np.unique(np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1),axis=0); a,b=P[e[:,0]],P[e[:,1]]; s=(a[:,2]-lev)*(b[:,2]-lev)<0; a,b=a[s],b[s]
    p=a+(b-a)*((lev-a[:,2])/(b[:,2]-a[:,2]))[:,None]; p=p[~pocket(*p.T)]; d=p[:,:2]-c; th=np.arctan2(d[:,1],d[:,0]); o=np.argsort(th); return np.interp(TH,th[o],np.hypot(*d.T)[o],period=2*np.pi)
def low(r,k): f=np.fft.rfft(r); f[k+1:]=0; return np.fft.irfft(f,NT)
def reshape(P,T):
    r1=ring(P,T,A,np.zeros(2)); c=np.array([(r1*np.cos(TH)).max()+(r1*np.cos(TH)).min(),(r1*np.sin(TH)).max()+(r1*np.sin(TH)).min()])/2
    r0=ring(P,T,A,c); rs=low(r0,6); m=low((r0-ring(P,T,A-.8,c))/.8,6)
    d=P[:,:2]-c; th=np.arctan2(d[:,1],d[:,0]); rho=np.hypot(*d.T); f=lambda r: np.interp(th,TH,r,period=2*np.pi)
    mv=(P[:,2]>A)&~pocket(*P.T); lat=np.arctan2(np.maximum(P[:,2]-A,0)/U,rho/f(r0)); t=np.sin(lat); base=f(rs)+(f(r0)-f(rs))*(1-t)**4
    r=base*np.cos(lat)+f(m)*G*t*(1-t)**3; N=P.copy(); N[mv,0]=c[0]+(r*np.cos(th))[mv]; N[mv,1]=c[1]+(r*np.sin(th))[mv]; N[mv,2]=(A+G*t)[mv]
    return N,mv,dict(centre=c.round(2).tolist(),slope=(round(float(m.min()),2),round(float(m.max()),2)))
