import numpy as np
from scipy.optimize import linprog
z=np.load("hm.npz"); H=.25; X0,Y0=360.,-96.; T=z["Head"]; bots={k:z[k] for k in("Hat","Brim","Cuff")}; B=np.min(list(bots.values()),0)
ny,nx=T.shape; X,Y=np.meshgrid(X0+(np.arange(nx)+.5)*H,Y0+(np.arange(ny)+.5)*H); C=bots["Cuff"]
AZ=np.degrees(np.arctan2(Y,X-460))%360; RR=np.hypot(X-460,Y)
print("rim crest per azimuth: head crest z, assembly bottom above crest, gap seated, which part")
rows=[]
for a in range(30,216,5):
    m=(abs((AZ-a+180)%360-180)<.4)&np.isfinite(T)&(RR>48)&(T>258.5)
    if not m.any(): continue
    # outer line of sight: smallest gap met anywhere across the rim = the slit you can see through
    g=np.where(m&np.isfinite(B),B-T,np.nan); gi=np.nanargmin(g); j=np.unravel_index(gi,g.shape); k=min(bots,key=lambda q:bots[q][j]); mc=m&(C<266); gc=np.nanmin(np.where(mc,C-T,np.nan)) if mc.any() else np.nan
    print(a,"crest",T[m].max().round(2),"slit",g[j].round(2),k,"| under band only",np.round(gc,2))
m=np.isfinite(T)&(T>258.5)&np.isfinite(C)&(C<266)&(RR>50)&(AZ>20)&(AZ<200); x,y,t,c=X[m],Y[m],T[m],C[m]
print("band over rim area mm2",m.sum()*H*H,"gap pct 5/50/95 now",np.percentile(c-t,(5,50,95)).round(2))
A=np.c_[x-460,y,np.ones(len(x))]
r=linprog(A.sum(0),A_ub=-A,b_ub=-(t+.15),bounds=[(None,None)]*3); p=A@r.x; print("best flat base: gap pct 5/50/95/max",np.percentile(p-t,(5,50,95,100)).round(2),"plane",r.x.round(4),"moves band base down by median",np.median(c-p).round(2),"range",(c-p).min().round(2),(c-p).max().round(2))
for a in range(20,200,20):
    q=(AZ[m]>=a)&(AZ[m]<a+20)
    if q.any(): print(a,"now min/med",(c-t)[q].min().round(2),np.median((c-t)[q]).round(2),"new min/med",(p-t)[q].min().round(2),np.median((p-t)[q]).round(2))
