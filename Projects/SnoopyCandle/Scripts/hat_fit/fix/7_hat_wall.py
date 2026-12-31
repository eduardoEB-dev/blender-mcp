"""Hat wall under the band rebuilt clean, 2026-12-27: old glue-key patches, ribs and the ragged line under the fold -> ONE swept wall; band inside cut again from it (6_band_rebuild, gap .2).
blender -b V3.blend --python 7_hat_wall.py -- <out.blend or -> <npz dir> <V2.blend>
Cuff underside (2nd pass): plush pulled down to one flat base, no step; lip covers the hat's edge front right; base .55 higher over the ear (.2 clear).
Input = V3 with 6 in it (Checkpoints\\..._pre_hat_wall.blend). Only _TMP_Hat_GreenCurve + V5_HatCuff change. Order: fill a bit proud, then ONE cut to the wall, one foot cut, one back cut."""
import os
HERE=os.path.dirname(os.path.abspath(__file__)); src=open(os.path.join(HERE,"2_fix.py")).read(); exec(src[:src.index("# ---------------------------------------------------------------- 1 left ear")])   # helpers only
Tr=lambda o:(lambda v,t:BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True))(*arr(o)); U=lambda a:np.array([np.cos(np.radians(a)),np.sin(np.radians(a))]); ss=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1))
def gs(x,s):      # gaussian along axis 0, ends repeated
    w=int(4*s)+1; k=np.exp(-.5*(np.arange(-w,w+1)/s)**2); k/=k.sum(); q=np.concatenate([np.repeat(x[:1],w,0),x,np.repeat(x[-1:],w,0)]); return sum(k[i]*q[i:i+len(x)] for i in range(2*w+1))
TH,TB=Tr(hat),Tr(band); J=.013                                              # rays a hair off the grid: exactly along x they slip between triangles (false groove at az 180)
A=np.arange(23.,236.01,.5); n=len(A); Z=np.arange(256.,304.,.25)
def cast(t,a,z,r0,r1): u=U(a+J); h=t.ray_cast(Vector((*(C+u*r0),z)),Vector((*(u*np.sign(r1-r0)),0)),abs(r1-r0))[0]; return float(np.hypot(h.x-C[0],h.y-C[1])) if h else np.nan
H=np.array([[cast(TH,a,z,95.,30.) for z in Z] for a in A]); B=np.array([[cast(TB,a,z,20.,95.) for z in Z] for a in A])
zt=np.array([Z[np.where(np.isfinite(r))[0].max()] for r in B]); zt=gs(zt,3.)-.8                          # clean wall ends .8 under the band's top edge
bz=lambda a,r:pz(*(C+U(a)*r))
und=lambda a,r:(lambda h:h.z if h else np.nan)(TH.ray_cast(Vector((*(C+U(a+J)*r),245.)),Vector((0,0,1)),80)[0])
back=lambda a,z:(O*2**.5+z-(C@b[:2]))/max(U(a)@b[:2],1e-3)
# foot: right = plane of the hat's flat underside; left = 1 mm over the band base; past the ear the round corner stays
q=[(*(C+U(a)*r),und(a,r)) for a in np.arange(22,68,2) for r in(50.,53.,56.)]; q=np.array([p for p in q if np.isfinite(p[2])]); M=np.c_[q[:,:2],np.ones(len(q))]; pf=np.linalg.lstsq(M,q[:,2],rcond=None)[0]; k=np.abs(M@pf-q[:,2])<.1; pf=np.linalg.lstsq(M[k],q[k,2],rcond=None)[0]; P("right underside plane",pf.round(4),"rest",float(np.abs(M[k]@pf-q[k,2]).max()),int(k.sum()),len(k))
zr=lambda a,r:float(np.r_[C+U(a)*r,1]@pf)+.03
# wall model per azimuth: r = c0 + c1 h + c2 h^2 (h from z 290), fitted on real wall only, coefficients smoothed along azimuth
co=np.zeros((n,3))
for i,a in enumerate(A):
    r=H[i]; ok=np.isfinite(r)&(r>57)&(Z>267.5)&(Z<zt[i]-4.5)
    if U(a)@b[:2]>.05: ok&=r<back(a,Z)-1.
    h=(Z-290)/10.; X=np.c_[np.ones(len(Z)),h,h*h]; w=ok*1.; 
    for sc in(.6,.4,.25,.15,.1,.08,.08):
        W2=X*w[:,None]; co[i]=np.linalg.solve(W2.T@X+np.diag([0,1.,6.])+1e-9*np.eye(3),W2.T@np.where(ok,r,0)+np.array([0,.5,0])); e=np.abs(np.where(ok,r,0)-X@co[i]); w=ok/(1+(e/sc)**2)
s1,s2=gs(co,3.),gs(co,7.); t=(ss((A-32)/10.)*ss((186-A)/12.))[:,None]; co=s1*(1-t)+s2*t; co=np.where(((A>30)&(A<226))[:,None],co,gs(co,1.2))
# levels: same count at each azimuth, from below the foot to zt
zl=np.array([np.nanmin([und(a,r) for r in np.arange(np.nanmax(H[i][(Z>267)&(Z<269)])-2.2,np.nanmax(H[i][(Z>267)&(Z<269)])-.5,.2)]+[300.]) if a>216 else 0 for i,a in enumerate(A)]); zl[A<=218]=zl[A>218][0]; zl=gs(zl,3.); P("round corner foot z",[(float(a),round(float(x),2)) for a,x in zip(A[::4],zl[::4]) if a>216])
K=130; lo=np.array([min(zr(a,60.),265.) if a<100 else 259.5 for a in A])-1.5; lo=gs(lo,2.); e=ss((A-218)/4.); lo=np.where(A>218,lo*(1-e)+(zl+1.)*e,lo); zq=np.array([np.nanmin([und(a,x) for x in np.arange(np.nanmax(H[i][(Z>268)&(Z<270)])-1.6,np.nanmax(H[i][(Z>268)&(Z<270)])-.6,.2)]+[300.]) if a<40 else 0 for i,a in enumerate(A)]); zq[A>=40]=zq[A<40][-1]; zq=gs(zq,2.); e2=ss((39-A)/5.); lo=lo*(1-e2)+(zq+1.)*e2; P("right corner foot z",[(float(a),round(float(x),2)) for a,x in zip(A[::3],zq[::3]) if a<34])
LV=np.array([np.linspace(l,t_,K) for l,t_ in zip(lo,zt)]); h=(LV-290)/10.; F=co[:,:1]+co[:,1:2]*h+co[:,2:]*h*h
raw=np.array([np.interp(LV[i],Z[np.isfinite(H[i])],H[i][np.isfinite(H[i])]) for i in range(n)])
D_=np.array([np.interp(np.linspace(-8,0,65),LV[i]-zt[i],raw[i]-F[i]) for i in range(n)]); s=np.linspace(-8,0,65)                     # difference to the model in the top 8 mm, lined up on the fold
D_=np.median(np.stack([np.concatenate([np.repeat(D_[:1],14,0),D_,np.repeat(D_[-1:],14,0)])[j:j+n] for j in range(29)]),0)*ss((A-30)/6.)[:,None]*ss((228-A)/6.)[:,None]+gs(D_,1.)*(1-ss((A-30)/6.)*ss((228-A)/6.))[:,None]; D_=gs(gs(D_,3.).T,5.).T
R=F+np.array([np.interp(LV[i]-zt[i],s,D_[i]*ss((s+5.)/4.)) for i in range(n)])
# rounded lower corner past the ear: follow the hat itself
pass
rf=np.where(raw>F-1.2,raw-F,np.nan)
for i in range(n): k=np.isfinite(rf[i]); rf[i]=np.interp(LV[i],LV[i][k],rf[i][k])
rx=F+rf; rf=F+gs(gs(rf,1.).T,3.).T; q_=(1-ss((np.minimum((A-A[0])*1.15,(A[-1]-A)*1.1)-1.)/4.))[:,None]; R=R*(1-q_)+rf*q_
TE=Tr(ear); nd=np.array([np.nanmax([cast(TE,a,z,95.,45.) for z in np.arange(261.6,265.,.4)]+[0.]) if a>186 else 0. for a in A])+.32+.8      # ear pocket: keep .8 of wall around it
nd=np.max([np.concatenate([np.repeat(nd[:1],2,0),nd,np.repeat(nd[-1:],2,0)])[j:j+n] for j in range(5)],0); nd[(A<205)|(A>219.5)]=0; P("pocket needs more wall",[(float(a),round(float(x),2),round(float(y),2)) for a,x,y in zip(A,nd,R[:,30]) if x>y])
dl=np.maximum(nd[:,None]-R,0); dl=np.maximum(gs(dl,2.5),0); dl*=1.12; R=R+dl
e=ss((A-218)/4.)[:,None]
# edge distance (mm): 0 at the rim of the window, clean surface from 1.4 on
ed=np.minimum(np.minimum(zt[:,None]-LV,((A-A[0])*1.15)[:,None]),((A[-1]-A)*1.1)[:,None]); ed=np.minimum(ed,np.where(e2[:,None]>0,LV-(zq[:,None]+1.)*e2[:,None]-(1-e2[:,None])*250.,99.)); ed=np.minimum(ed,np.where(e>0,LV-(zl[:,None]+1.)*e-(1-e)*250.,99.))
q3=1-ss((ed-.5)/1.8); R=R*(1-q3)+rx*q3      # rim of the window: the hat itself, so the cut runs out without a step
R=np.maximum.accumulate(R,1); d0=(raw-R); P("old wall minus new, percentiles 1 5 50 95 99:",np.percentile(d0[(LV>268)&(raw>57)&(A[:,None]>26)&(A[:,None]<232)&((U(A).T@b[:2]<.05)[:,None]|(raw<np.array([[back(a,z)-1 for z in l] for a,l in zip(A,LV)])))],(1,5,50,95,99)).round(3))
f=ss(ed/1.4)
am=np.where(((A<26)|(A>233))[:,None],.06,.1); fo=R-am+(am+.15)*f; ct=R+am*(1-f); fi=np.minimum(R-.4,raw-.25); 
for _ in range(2): fi=np.minimum(fi,np.minimum(np.r_[fi[:1],fi[:-1]],np.r_[fi[1:],fi[-1:]]))
fi=np.maximum(fi,R-1.6); fi=np.where(A[:,None]>207,np.maximum(fi,R-.9),fi); fi=np.minimum(fi,fo-.1)
sec=lambda a,rs,zs:np.array([(*(C+U(a)*r),z) for r,z in zip(rs,zs)])
ft=lambda i,z:float(np.interp(z,LV[i],R[i])); v0=vol(hat); fill=sweep("fill",[sec(a,np.r_[fo[i],fi[i][::-1]],np.r_[LV[i],LV[i][::-1]]) for i,a in enumerate(A)]); bo(fill,cp(ear,.32),'DIFFERENCE'); P("fill",stat(fill,.0)); bo(hat,fill,'UNION'); bo(hat,sweep("fill",[sec(a,[52.5,ft(i,268.)-.5,ft(i,268.)-.5,52.5],[zr(a,52.5)-1,zr(a,60.)-1,zr(a,60.)+3.2,zr(a,52.5)+3.2]) for i,a in enumerate(A) if 34.<=a<=74.]),'UNION'); P("hat filled",round(vol(hat)-v0,1),stat(hat,1.))
v0=vol(hat); cut=sweep("cut",[sec(a,np.r_[ct[i],R[i][-1]+3.,R[i][0]+3.],np.r_[LV[i],LV[i][-1],LV[i][0]]) for i,a in enumerate(A)]); P("cut",stat(cut,.0)); bo(hat,cut,'DIFFERENCE'); P("hat cut",round(vol(hat)-v0,1),stat(hat,1.))
for l,h_,fz,ri in((28.5,74.,zr,lambda r:50.),(178.,224.,lambda a,r:bz(a,r)+1.02,lambda r:r-4.5)):
    s_=[]
    for i in np.where((A>=l)&(A<=h_))[0]:
        a=A[i]; r=ft(i,fz(a,62.)+.5); zz=fz(a,r); c=.7+.9*ss((46-a)/12.) if l<100 else .7; dn=1.3*ss((33.5-a)/5.) if l<100 else 0.; s_.append(sec(a,[ri(r),r-c,r+.6,r+4,r+4,ri(r)],np.array([fz(a,ri(r))-(.15 if l<100 else 0.),fz(a,r-c),zz+c+.6,zz+c+.6,zz-6,zz-6])-dn))
    v0=vol(hat); bo(hat,sweep("cut",s_),'DIFFERENCE'); P("foot",l,round(vol(hat)-v0,1),stat(hat,1.))
v0=vol(hat); bo(hat,slab(O-.02),'DIFFERENCE'); P("back",round(vol(hat)-v0,1),stat(hat,1.))
m=hat.data
while len(m.materials)>1: m.materials.pop()
m.polygons.foreach_set("material_index",[0]*len(m.polygons)); m.polygons.foreach_set("use_smooth",[True]*len(m.polygons)); m.set_sharp_from_angle(angle=np.radians(20))
for o in [o for o in W.collection.objects if o.name.split(".")[0] in("cp","half","cut","fill","slab")]: D.objects.remove(o)
# band: same script as before on the new wall, .2 gap, rays off the grid
s6=open(os.path.join(HERE,"6_band_rebuild.py")).read()
WA,WL,WR=A.copy(),LV.copy(),R.copy()
def wallgap(A,Zw,Rold):      # hat wall model + .2, top 3 mm into the plush; the two ends keep the old wide envelope
    o=Rold.copy(); g_=np.interp(Zw,[295.5,299],[.2,-.05])
    for i,a in enumerate(A):
        if WA[0]<=a<=WA[-1]: k=int(round((a-WA[0])*2)); t=float(ss((a-24.5)/2.)*ss((233.5-a)/2.)); o[i]=t*(np.interp(Zw,WL[k],WR[k])+g_)+(1-t)*Rold[i]
    return o
for x,y in(("[.12,-.3]","[.2,-.05]"),("Rw=np.array([[inw(TH,a,z)","Rw=np.array([[inw(TH,a+.013,z)"),("wall=R[:,0] ","R=wallgap(A,Zw,R); wall=R[:,0] "),("    top=296.5; ","    top=min(298.6,max(296.5,float(np.interp(a,WA,zt))-.6)); ")): assert s6.count(x)==1; s6=s6.replace(x,y)     # last pair: core up to just under the band's top edge, so the clean cut makes the whole inside
# underside: no step - the plush's own underside is pulled down along a 40 deg line that touches it (tangent), then ONE flat cut at the base plane; fades out at both ends.
# The lip (core) stays hidden inside the plush and goes on to the hat's front right corner (covers the brown strip).
def pull(skin,A,zmin,rmin):
    T=np.tan(np.radians(40.)); Q=np.arange(62,83,.1); z=np.array([[up_(TS,a+.013,r) for r in Q] for a in A]); z=np.where(np.isfinite(z),z,999.)-T*(Q-70.); k_=z.min(1); o=k_<290; rt=g(np.interp(A,A[o],Q[z.argmin(1)][o]),4.); k_=g(np.interp(A,A[o],k_[o]),3.)
    w_=lambda a:ss((a-27.)/13.)*ss((229.-a)/24.); m=skin.data; v=np.empty(len(m.vertices)*3); m.vertices.foreach_get("co",v); v=v.reshape(-1,3); q=v[:,:2]-C; r=np.hypot(*q.T); a=np.degrees(np.arctan2(q[:,1],q[:,0]))%360
    f=lambda a,r,z,x,y:w_(a)*(r<np.interp(a,A,rt))*np.maximum(z-np.maximum(np.interp(a,A,k_)+T*(r-70.),pz(x,y)-1.),0)*(1-ss((z-np.interp(a,A,zmin)-2.6)/4.))
    v[:,2]-=f(a,r,v[:,2],v[:,0],v[:,1]); m.vertices.foreach_set("co",v.ravel()); m.update(); c=np.array([C+U(a)*r for a,r in zip(A,rmin)]); return zmin-f(A,rmin,zmin,c[:,0],c[:,1])      # new lowest line
for x,y in(("core sweep\n","core sweep\no=zz.min(1)<290; zmin=g(np.interp(A,A[o],zz.min(1)[o]),3.); rmin=g(np.interp(A,A[o],Rs[zz.argmin(1)][o]),5.); zlow=pull(skin,A,zmin,rmin); P('skin pulled',stat(skin,0.))\n"),("A0,A1=34.,233.","A0,A1=26.,233."),("+5.5*ss((62-A)/27.)","+2.6*ss((35-A)/9.)+4.*ss((30.5-A)/4.5)"),("e=ss((45-a)/9.)","e=ss((35-a)/8.)"),
    ("ro=max(rm-.6*dz,ri+.4); B0=lambda r:bz(i,r)+lift[i]; H=4.","ro=max(rmin[i],ri+.4); up=UP[i]; B0=lambda r:bz(i,r)+up"),
    ("(ro+.6*H,B0(ro)+H),(w+4.5,max(B0(ro)+H+1.5,268.))","(ro,B0(ro)+2.),(w+4.5,max(B0(ro)+4.,268.))"),
    ("new=bo(bo(skin,core,'UNION'),H,'DIFFERENCE')","new=bo(bo(bo(skin,core,'UNION'),H,'DIFFERENCE'),sweep('half',[np.array([(*(C+U(a)*r),pz(*(C+U(a)*r))+d+.45*ss((a-202.)/10.)) for r,d in((14.,-15.),(95.,-15.),(95.,.02),(80.,.02),(70.,.02),(60.,.02),(45.,.02),(30.,.02),(14.,.02))]) for a in A[::2]]),'DIFFERENCE')"),
    ("for i,a in enumerate(A):\n    if a<A0 or a>A1: continue","UP=np.minimum(g(np.maximum(lift-.3,zlow+.3-np.array([bz(i,rmin[i]) for i in range(n)])),2.),7.)\nfor i,a in enumerate(A):\n    if a<A0 or a>A1: continue"),
    ("angle=np.radians(25)","angle=np.radians(18)")): assert s6.count(x)==1,x; s6=s6.replace(x,y)
exec(s6[:s6.index('P("objects"')])
v,_=arr(band); on=np.abs(v[:,2]-pz(v[:,0],v[:,1])-.02)<.004; fl=[p_.index for p_ in band.data.polygons if all(on[i] for i in p_.vertices)]; P('flat base faces',len(fl))
for i in fl: band.data.polygons[i].use_smooth=False
bm=bmesh.new(); bm.from_mesh(band.data); L_=[(round(e.calc_length(),2),[round(x,1) for x in e.verts[0].co],[round(x,1) for x in e.verts[1].co]) for e in bm.edges if e.is_manifold and e.calc_face_angle(0)>np.radians(170) and min(f.calc_area() for f in e.link_faces)>.02]; P("band: real folded faces",len(L_),L_[:12],"z",min(v.co.z for v in bm.verts),max(v.co.z for v in bm.verts)); bm.free()
exec(s6[s6.index('P("objects"'):])
