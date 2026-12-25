"""Target surfaces (depth along E over uv grid) for hat strip, hat wall, brim end, head edge. venv python; cwd has cr/map.npz"""
import numpy as np
from scipy.interpolate import RBFInterpolator as RBF, splprep, splev
from scipy.ndimage import gaussian_filter as G
from matplotlib.path import Path
m=np.load("cr/map.npz"); U,V=m["U"],m["V"]; UU,VV=np.meshgrid(U,V,indexing="ij"); Q=np.stack([UU,VV],-1); O=m["orig"]; ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def sp(P,n,s=.02): t,_=splprep(np.array(P,float).T,s=s*len(P),k=3); return np.stack(splev(np.linspace(0,1,n),t),1)
def ins(P,g=Q): return Path(np.asarray(P)).contains_points(g.reshape(-1,2)).reshape(g.shape[:-1])
def dist(P,g=Q,closed=False):   # distance to polyline
    P=np.asarray(P,float); a=P; b=np.roll(P,-1,0)
    if not closed: a,b=a[:-1],b[:-1]
    r=np.full(g.shape[:-1],1e9)
    for x,y in zip(a,b): d=y-x; k=np.clip(((g-x)@d)/max(d@d,1e-9),0,1); r=np.minimum(r,np.hypot(*np.moveaxis(g-x-k[...,None]*d,-1,0)))
    return r
def fit(mask,val,where,step,sm,nb=120):
    I=np.argwhere(mask&np.isfinite(val)); I=I[(I[:,0]%step==0)&(I[:,1]%step==0)]; f=RBF(Q[I[:,0],I[:,1]],val[I[:,0],I[:,1]],smoothing=sm,neighbors=min(nb,len(I))); R=np.full(val.shape,np.nan); R[where]=f(Q[where]); return R
from scipy.ndimage import distance_transform_edt as edt
def near(R,ok): i=edt(~ok,return_distances=False,return_indices=True); return R[i[0],i[1]]
# creases traced on the original
B1=sp([(-6.,33.),(-4.5,32.9),(-3,32.3),(-1.5,30.8),(-.6,29),(-.1,27),(.25,25),(.4,22.5),(.2,20.5),(.1,18),(.05,16),(-.3,14.4),(-1.2,13.1)],70)
B2=sp([(-1.2,13.1),(-1.25,12.4),(-.9,11),(-.45,9),(-.25,7.5),(-.45,6),(-1,4),(-2,2),(-3.4,0),(-5.2,-2)],60)
H=sp([(-5.2,-2.),(-6.5,-3),(-8,-4.3),(-10,-5.6),(-11.7,-6.5)],25); B1[-1]=B2[0]; H[0]=B2[-1]
A=sp([(-6.2,32.8),(-4.6,30),(-4,26),(-3.6,21),(-3.6,16),(-3.9,12),(-5,8),(-7,5),(-10,2),(-14,-1),(-18,-3.8)],90)
ear=[(-11.7,-6.5),(-14,-4.9),(-16,-4.1),(-18,-3.8)]
STR=np.vstack([B1,B2[1:],H[1:],ear[1:],A[::-1][1:]]); e=dist(STR,closed=True); ms=ins(STR)&(e>.45)
low=[(-10.6,-7.4),(-10.6,-10.),(-14,-8.8),(-16.5,-6.6),(-18.,-4.75),(-19.6,-4.75)]; left=[(-19.6,-1.5),(-18,-.6),(-15,1.2),(-12,3.4),(-9,6.5),(-6.6,10),(-5.3,13),(-5.3,22),(-5.8,27)]
Ps=np.vstack([B1[B1[:,1]<27.5],B2[1:],H[1:],low,left]); Os=G(np.nan_to_num(O,nan=-40),1.5); hat,cuff,brim,head,earL=(m[k] for k in("hat","cuff","brim","head","earL"))
# ---- hat strip
off=-.3; val=np.where(ms,Os+off,np.nan); vis=(hat>np.fmax(cuff,earL))|(np.isnan(cuff)&np.isnan(earL)); tail=(UU<-28.5)&(UU>-32)&vis&(hat>-20); val=np.where(tail,hat,val)
cl=np.zeros_like(ms)      # ride just under the cuff edge along the tail
for i,u in enumerate(U):
    if -28<u<-19.5:
        k=np.where(np.isfinite(cuff[i])&(V<2)&(cuff[i]>np.nan_to_num(earL[i],nan=-99)))[0]
        if len(k): j=k[0]+1; cl[i,j]=True; val[i,j]=cuff[i,j]-.15
D=ins(Ps)|(dist(Ps,closed=True)<1.5)
IS=fit(ms,val,D,2,.02); IT=fit((ms&(UU<-12))|tail|cl,val,D&(UU<-13),3,.3,900); wt=ss((-14.5-UU)/4); IS=IS*(1-wt)+np.where(np.isfinite(IT),IT,IS)*wt; w=ss((-26.5-UU)/3); S=IS*(1-w)+np.where(np.isfinite(hat),hat,IS)*w
# ---- head edge
lowH=[(.8,-.05),(.8,-3),(-3,-6),(-7,-9.5),(-12.4,-10.5)]; Ph=np.vstack([[(-12.4,-6.9)],H[::-1],[(-3.6,-1.4),(-2.,-.75),(-1.,-.35),(0,-.08)],lowH]); DH=ins(Ph)|(dist(Ph,closed=True)<1.2)
mo=(VV<np.interp(UU,[-11.7,-10,-8,-6.5,-5,-2,0,3],[-6.5,-5.6,-4.3,-3,-2,-.95,-.2,.4])-.5)&(UU>-11.4)&(UU<4)&(VV>-13); mh=mo&(VV<np.interp(UU,[-11,-9,-7,-4,-2.5,-1.5,0,4],[-7.8,-6.8,-5.8,-4.4,-2.9,-1.2,-.4,0])-.8); OH=fit(mo,Os,DH|mo,3,.05)
val=np.where(mh,head-Os,np.nan); Hl=np.zeros_like(mh); dh=dist(np.vstack([H,[(-3.6,-1.45)]])); Hl[(dh<.12)]=True; val=np.where(Hl,-.1,val); dH=fit(mh|Hl,val,DH,3,1.); SH=OH+dH; wh=1-ss((dist(np.array(lowH))-.15)/1.5); SH=np.where(np.isfinite(head),SH*(1-wh)+np.nan_to_num(head)*wh,SH)
# ---- brim end: polar cross sections swept up to the crease
m2=np.load("cr/map2.npz"); TH,PH,rc=m2["TH"],m2["PH"],m2["rc"]; bo,bb=m2["b_orig"],m2["b_brim"]; TT,PP=np.meshgrid(TH,PH,indexing="ij"); k=(TH>=241)&(TH<=245); top=np.interp(TH,[233,234,240,256],[8,14,42,80])[:,None]
doff=np.nanmedian((bb-bo)[k],0); g=np.isfinite(doff)&(PH<40)&(PH>-150); doff=np.interp(PH,PH[g],doff[g]); from scipy.ndimage import gaussian_filter1d as G1; doff=G1(doff,1.5)
val=np.full(bb.shape,np.nan); a=(TT>=241)&(PP<=165)&(PP>=-150); val[a]=bb[a]; a=(TT>=234.3)&(TT<241)&(PP>=-75)&(PP<top); val[a]=(bo+doff)[a]; a=(TT>=229)&(TT<241)&((PP<-75)&(PP>=-150)); val[a]=bb[a]; a=(TT>=231)&(TT<241)&(PP>125)&(PP<=165); val[a]=bb[a]
f=np.isfinite(val); I=np.argwhere(f)[::3]; C=np.stack([TT*1.1,PP*.13],-1); RB=RBF(C[I[:,0],I[:,1]],val[I[:,0],I[:,1]],smoothing=.5,neighbors=500)(C.reshape(-1,2)).reshape(bb.shape); wb=ss((TH-243)/6)[:,None]; RB=RB*(1-wb)+np.where(np.isfinite(bb),bb,RB)*wb
i0=np.argmin(abs(TH-235)); i1=np.argmin(abs(TH-229.5)); up=np.where(TH[:,None]<235,RB[i0][None],RB); lo=np.where(TH[:,None]<229.5,RB[i1][None],RB); ww=ss((PH+80)/45)[None]; RB=lo*(1-ww)+up*ww+1.1*ss((238.5-TH)/5.5)[:,None]*(np.cos(np.radians(np.clip((PH-8)*1.3,-90,90)))**2)[None]
wq=ss((246-TH)/5)[:,None]; RB=RB*(1-wq)+G1(RB,7,axis=0,mode='nearest')*wq
kp=(PH>=-150)&(PH<=165); kt=TH<=250; x=(RB-bb)[(TH>232)&kt][:,kp]; print("brim new-ours p1/5/50/95/max",np.nanpercentile(x,[1,5,50,95,100]).round(2)); print("edge r",[(t,round(float(rc[i]+RB[i][np.abs(PH)<30].max()),1)) for t in(225,228,231,234,240,246) for i in[np.argmin(abs(TH-t))]])
# ---- hat wall beside / above the strip, radial
TW,ZW=m2["TW"],m2["ZW"]; wo,wh_=m2["w_orig"],m2["w_hat"]; A_,Z_=np.meshgrid(np.radians(TW),ZW,indexing="ij"); p3=np.stack([460+wo*np.cos(A_),wo*np.sin(A_),Z_],-1)-m["P"]; uv=np.stack([p3@m["X"],p3@m["Y"]],-1)
B1x=np.vstack([[(-40,29.5),(-22,34.2),(-14,36.6),(-11,36.6),(-8.6,35.2)],B1,[(.4,13.7),(2,14.9),(4,16.6),(6,18.2),(9,20.8),(40,45)]]); R=np.vstack([B1x,[(40,90),(-40,90)]]); mk_=ins(R,np.nan_to_num(uv,nan=-99))&(dist(B1x,np.nan_to_num(uv,nan=-99))>.35)&np.isfinite(wo)&(Z_>np.interp(np.degrees(A_),[233,240,252],[272.3,273.8,275.3]))
C=np.stack([A_*63,Z_],-1); I=np.argwhere(mk_)[::9]; out_=RBF(C[I[:,0],I[:,1]],wo[I[:,0],I[:,1]],smoothing=.002,neighbors=60)(C.reshape(-1,2)).reshape(wo.shape); WO=np.where(mk_,wo,out_)
gd=np.abs(wh_-wo)<1.2; far=mk_&gd&((np.degrees(A_)>238)|(Z_>304.5)); I=np.argwhere(far)[::11]; dw=RBF(C[I[:,0],I[:,1]],(wh_-wo)[I[:,0],I[:,1]],smoothing=200.,neighbors=400)(C.reshape(-1,2)).reshape(wo.shape)
wb=np.maximum.reduce([ss((np.degrees(A_)-237)/3.5),ss((Z_-278.5)/5.5),ss((226-np.degrees(A_))/4)]); RW=(WO+dw)*(1-wb)+np.where(np.isfinite(wh_),wh_,WO+dw)*wb; print("wall offset",np.percentile(dw[mk_],[5,50,95]).round(2),"new-ours",np.nanpercentile((RW-wh_)[mk_],[2,50,98]).round(2))
Pw=np.vstack([B1,[(1.5,13.1),(30,13.1),(30,60),(-30,60),(-30,34),(-7.4,33.8)]]); L=np.array([(-1.2,13.1),(.4,13.7),(2.,14.9),(4.,16.6),(6.,18.2)])
beyond=~ins(STR); S2=S.copy(); c=np.isfinite(cuff)&(cuff>S)&beyond; S2[c]=np.minimum(S,cuff)[c]
eln=np.interp(UU,[-30,-27,-24,-21,-18.5,-16,-14,-12,-10.7],[-8,-6.7,-5.7,-4.7,-4.4,-4.6,-5.2,-6.4,-7.5]); S2=S2+np.interp(UU,[-20,-18,-16,-14,-12.4,-11.2,-10.5],[2.3,2.3,2.6,2.3,1.4,.4,0])*(1-ss((VV-eln)/5.5))
ws=ss((-10.5-UU)/3); S2=S2*(1-ws)+G(np.where(np.isfinite(S2),S2,near(S2,np.isfinite(S2))),3)*ws
hj=np.clip(np.searchsorted(V,eln[:,0]+.25),0,len(V)-1); hat=np.where(VV<(eln+.25),hat[np.arange(len(U)),hj][:,None],hat)
okf=np.isfinite(hat)&(hat>-25); hs=G(near(hat,okf),(6,4)); wr=ss((-18.4-UU)/1.1); hat=np.where(UU<-10,hs*(1-wr)+hat*wr,hat)
wE=np.maximum(ss((-13.5-UU)/4.8),ss((VV-19.5)/6.5)); okh=np.isfinite(hat)&(hat>-25); S2=np.where(okh,S2*(1-wE)+np.nan_to_num(hat)*wE,S2)
de=np.load("n/earL.npz"); ce,te=de["c"],de["t"]; zc=259.85; seg=[]
for a,b in((0,1),(1,2),(2,0)):
    p,q=ce[te[:,a]],ce[te[:,b]]; k=(p[:,2]-zc)*(q[:,2]-zc)<0; w=((zc-p[k,2])/(q[k,2]-p[k,2]))[:,None]; seg.append(p[k]+(q[k]-p[k])*w)
pe=np.vstack(seg)-m["P"]; pu,pv=pe@m["X"],pe@m["Y"]; k=pu>-19.6; um=pu[k].max(); ub=np.append(np.arange(-19.6,um-.12,.3),um); lowv=[]
for u in ub: h=abs(pu-u)<.25; lowv.append(pv[h].min() if h.any() else np.nan)
EDGE=np.stack([ub,lowv],1); EDGE=EDGE[np.isfinite(EDGE[:,1])]; print("ear edge",EDGE.round(2)[::4].tolist(),EDGE[-1].round(2))
np.savez("cr/shape.npz",EDGE=EDGE,U=U,V=V,strip=S2,strip0=S,head=SH,Ps=Ps,Ph=Ph,Pw=Pw,TH=TH[kt],PH=PH[kp],rc=rc[kt],RB=RB[kt][:,kp],TW=TW,ZW=ZW,RW=RW,B1=B1,B2=B2,H=H,A=A,L=L,**{k:m[k] for k in("P","E","X","Y")})
