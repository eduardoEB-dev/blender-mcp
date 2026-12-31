import numpy as np, math, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy import ndimage as nd
d=np.load('t/Work/gb_mesh.npz'); v=d['v'].copy(); f=d['f']
S=2; X0,Z0=37,47; NX,NZ=74*S,94*S
def surf(sign):
    xi=((v[:,0]+X0)*S).astype(int); zi=((v[:,2]+Z0)*S).astype(int)
    g=np.full((NZ,NX),np.inf); np.minimum.at(g,(zi,xi),sign*v[:,1])
    ok=np.isfinite(g); idx=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True)
    return g[tuple(idx)], ok
def relief(g,ok):
    base=nd.median_filter(g,size=18); r=nd.gaussian_filter(base-g,0.8); r[~nd.binary_erosion(ok,iterations=2)]=0; return r
def inpaint(g,mask,it=3000):
    h=g.copy(); h[mask]=nd.uniform_filter(g,25)[mask]
    for _ in range(it):
        a=(np.roll(h,1,0)+np.roll(h,-1,0)+np.roll(h,1,1)+np.roll(h,-1,1))/4; h[mask]=a[mask]
    return nd.gaussian_filter(h,0.7)*mask+g*~mask
def at(G,x,z): return nd.map_coordinates(G,[(z+Z0)*S-0.5,(x+X0)*S-0.5],order=1,mode='nearest')
gF,okF=surf(1); gB,okB=surf(-1)
rF=relief(gF,okF); rB=relief(gB,okB)
xs=(np.arange(NX)+.5)/S-X0; zs=(np.arange(NZ)+.5)/S-Z0
LV=0.35
cs=plt.contour(xs,zs,rF,levels=[LV])
boxes=dict(eye=(-15,15,16,27),mouth=(-9,9,8,16.5),bow=(-18,18,-9,7.5),btn=(-6,6,-28,-7),ice=(-37,37,-46,3))
cols=dict(eye=1,mouth=1,bow=2,btn=2,ice=3)
polys=[]
for p in cs.allsegs[0]:
    if len(p)<8: continue
    cx,cz=p.mean(0); a=0.5*abs(np.dot(p[:,0],np.roll(p[:,1],1))-np.dot(p[:,1],np.roll(p[:,0],1)))
    if a<2: continue
    for k,(x0,x1,z0,z1) in boxes.items():
        if x0<cx<x1 and z0<cz<z1:
            if k=='ice' and abs(cx)<12 and cz>-30: continue
            if k=='btn' and abs(cx)>6: continue
            polys.append((k,p,a)); break
for k,p,a in polys: print(k,round(a,1),p.mean(0).round(1))
# masks to flatten (dilated)
mF=nd.binary_dilation(rF>0.15,iterations=3)&okF; mB=nd.binary_dilation(rB>0.15,iterations=3)&okB
ZZ,XX=np.meshgrid(zs,xs,indexing='ij')
keepF=(np.abs(XX)<40)  # all front details flattened
mB&=((np.abs(XX)>20)|(ZZ<-28))   # back: icing only
hF=inpaint(gF,mF); hB=inpaint(gB,mB)
plt.figure(figsize=(8,10)); plt.imshow(rF,origin='lower',extent=[xs[0],xs[-1],zs[0],zs[-1]],vmin=-.5,vmax=2)
for k,p,a in polys: plt.plot(p[:,0],p[:,1],'r')
plt.savefig('contours.png',dpi=60)
def flatten(vv):
    vv=vv.copy(); x,z=vv[:,0],vv[:,2]
    inF=at(mF.astype(float),x,z)>0.5; inB=at(mB.astype(float),x,z)>0.5
    fr=vv[:,1]<at(gF,x,z)*0+ (at(hF,x,z)-at(-hB,x,z))*0+ ((at(hF,x,z)+(-at(hB,x,z)))/2)
    sF=inF&fr&(vv[:,1]<at(hF,x,z)); vv[sF,1]=at(hF,x[sF],z[sF])
    sB=inB&~fr&(vv[:,1]>-at(hB,x,z)); vv[sB,1]=-at(hB,x[sB],z[sB])
    return vv
vb=flatten(v)
out=dict(v=vb,f=f)
def place(k,p,dz=0,rot=0,sc=1,to=None,th=1.4,emb=0.5):
    q=p.copy()
    if to is not None:
        c=q.mean(0); a=math.radians(rot); R=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]]); q=(q-c)@R.T*sc+np.array(to)
    q[:,1]+=dz
    yb=-at(hF,q[:,0],q[:,1]).max()  # not used
    yback=at(hF,q[:,0],q[:,1]).min()+emb  # deepest-back point of surface under it... front y is negative
    yback=at(hF,*q.mean(0)[:,None]).item()+emb
    return dict(k=k,poly=q,yback=yback,th=th)
boy=[];girl=[]
for k,p,a in polys:
    th={'eye':1.6,'mouth':1.4,'bow':1.6,'btn':1.8,'ice':1.0}[k]
    if k=='bow' and a<25: th=2.4
    boy.append(place(k,p,th=th))
    if k=='bow': girl.append(place(k,p,rot=35,sc=0.85,to=(-11,36.5) if a>=25 else None,th=th))
    elif k=='btn': girl.append(place(k,p,dz=8,th=th))
    else: girl.append(boy[-1])
# bow knot on girl must follow wings: recompute knot relative transform
wings=[g for g in girl if g['k']=='bow']
import pickle; pickle.dump(dict(boy=boy,girl=girl,cols=cols),open('pieces.pkl','wb'))
np.savez('body_flat.npz',v=vb,f=f)
