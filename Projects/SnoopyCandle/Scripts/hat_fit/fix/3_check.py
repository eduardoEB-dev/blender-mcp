"""venv python, cwd = work folder: 3_check.py <npz dir>  -> does the hat (hat+brim+band) drop straight onto head+ears; clearances; arm biscuits"""
import sys,os; sys.path.insert(0,os.getcwd()); D=sys.argv[1]; import sl; from sl import *
from scipy.ndimage import distance_transform_edt as edt
def ld(k): z=np.load(f"{D}/{k}.npz"); return z["v"],z["t"]
xx=X0+(np.arange(NX)+.5)*R; yy=Y0+(np.arange(NY)+.5)*R; ZZ=np.arange(257.05,272,.15); low=("Head","EarL","EarR"); up=("Hat","Brim","Cuff")
G={k:np.array([ras(*ld(k),z) for z in ZZ]) for k in low+up}; tot=0
for a in low:
    sh=np.maximum.accumulate(G[a][::-1],0)[::-1]
    for b in up:
        s=(G[a]&G[b]).sum()*R*R*.15; o=sh&G[b]; ar=o.sum((1,2))*R*R; j=ar.argmax(); m=99.; at=None
        for i in range(0,len(ZZ),3):
            if not sh[i].any() or not G[b][i].any(): continue
            q=np.where(G[b][i],edt(~sh[i])*R,99); n=np.unravel_index(q.argmin(),q.shape)
            if q[n]<m: m=q[n]; at=(round(xx[n[1]],1),round(yy[n[0]],1),round(ZZ[i],2))
        dep=(edt(sh[j])*o[j]).max()*R if ar.max() else 0
        print(f"{a:5}{b:5} overlap {s:6.2f} mm3 | blocks straight-down travel: {ar.max():6.2f} mm2, {dep:.2f} mm sideways at z {ZZ[j]:.2f} | min side gap on the way {m:.2f} at {at}")
for a,b in(("EarL","Hat"),("EarR","Brim")):
    for z in(261.1,263.,264.4) if a=="EarL" else(267.,269.,271.):
        i=np.abs(ZZ-z).argmin(); from scipy.ndimage import binary_erosion as be
        A=G[a][i]; q=(edt(~G[b][i])*R)[A&~be(A)]; print(a,"tab in",b,"z",z,"side gap p5/50/95",np.percentile(q,(5,50,95)).round(2))
