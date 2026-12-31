from sl import *
from scipy.ndimage import distance_transform_edt as edt
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
G=np.load("G.npz"); G={k:G[k] for k in G}; low=["Head","EarL","EarR"]; up=["Hat","Brim","Cuff"]
C=(460,0)
xx=X0+(np.arange(NX)+.5)*R; yy=Y0+(np.arange(NY)+.5)*R; XX,YY=np.meshgrid(xx,yy); AZ=np.degrees(np.arctan2(YY-C[1],XX-C[0]))%360
np.set_printoptions(linewidth=200)
print("=== straight-down travel: hat part section at z vs lower part shadow (anything at >=z)")
sh={k:np.maximum.accumulate(G[k][::-1],0)[::-1] for k in low}
for a in low:
    for b in up:
        o=sh[a]&G[b]; depth=0
        if not G[a].any(): continue
        ov=o.sum((1,2))*R*R
        if ov.max()>0:
            j=ov.argmax(); 
            # travel: how far above final pose contact starts = max over columns (top of lower - bottom of upper)
            topa=np.where(G[a].any(0),ZS[len(ZS)-1-G[a][::-1].argmax(0)],-1e9); botb=np.where(G[b].any(0),ZS[G[b].argmax(0)],1e9); t=topa-botb
            d=edt(sh[a][j]); mx=(d*o[j]).max()*R; i=np.argwhere(t>.3)
            print(a,b,"blocked area mm2 worst z",ZS[j],round(ov.max(),2),"depth to free sideways",round(mx,2),"starts",round(t.max(),2),"mm above seat; bbox x",(X0+i[:,1].min()*R).round(1) if len(i) else "",(X0+i[:,1].max()*R).round(1) if len(i) else "","y",(Y0+i[:,0].min()*R).round(1) if len(i) else "",(Y0+i[:,0].max()*R).round(1) if len(i) else "")
print("=== side clearance (2D, seated & swept) per z: fraction of ear outline within .1/.2/.3/.4 mm of the upper parts")
for a in ("EarL","EarR"):
    tot=None
    for b in up:
        for z in (260.125,262.125,264.125,265.375,267.125,269.125,271.125):
            j=np.abs(ZS-z).argmin(); A=G[a][j]; B=G[b][j]
            if not A.any() or not B.any(): continue
            d=edt(~B)*R; from scipy.ndimage import binary_erosion as be
            e=A&~be(A); q=d[e]
            if q.min()<1.5: print(a,b,z,"min",q.min().round(2),"outline mm",round(e.sum()*R),"within .15/.25/.35/.5/1:",[round((q<x).mean()*100) for x in(.15,.25,.35,.5,1)])
print("=== head vs upper same z")
for b in up:
    for z in np.arange(259.875,266.2,.5):
        j=np.abs(ZS-z).argmin(); A=G["Head"][j]; B=G[b][j]
        if not A.any() or not B.any(): continue
        d=edt(~A)*R; q=np.where(B,d,9); i=np.unravel_index(q.argmin(),q.shape); print(b,ZS[j],"min",q.min().round(2),"at",xx[i[1]].round(1),yy[i[0]].round(1),"area<.2:",round((q<.25).sum()*R*R,1))
