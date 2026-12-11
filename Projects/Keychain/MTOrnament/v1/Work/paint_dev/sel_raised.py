# Select raised feature (letters) in an image box: seeds = up-facing tris with seed labels above panel z,
# grow over tris above panel z (blocked by up-facing tris with block labels); drop comps with < minseed seeds.
# usage: sel_raised.py <work> <out.npy> <x0,y0,x1,y1 img px> <seedlabels e.g. 4> <blocklabels e.g. 1,2> [preview.png]
import sys, json, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, __import__('os').path.dirname(__file__))
from paint_image import _tri_adjacency
work,out,bxs,sl,bl=sys.argv[1:6]; prev=sys.argv[6] if len(sys.argv)>6 else None
X0,Y0,X1,Y1=map(int,bxs.split(',')); sl=[int(v) for v in sl.split(',')]; bl=[int(v) for v in bl.split(',') if v]
d=np.load(work+'/mesh.npz'); V,F,N=d['V'],d['F'],d['N']; c=V[F].mean(1); n=len(F)
lab=np.asarray(Image.open(work+'/labels.png').convert('L')); h,w=lab.shape
al=json.load(open(work+'/align.json')); minx,maxx,miny,maxy=al['mesh_bbox_mm']; x0,x1,y0,y1=al['image_bbox_px']
px=np.round(x0+(c[:,0]-minx)/(maxx-minx)*(x1-x0)).astype(int); py=np.round(y0+(1-(c[:,1]-miny)/(maxy-miny))*(y1-y0)).astype(int)
L=lab[np.clip(py,0,h-1),np.clip(px,0,w-1)]
box=(px>=X0)&(px<=X1)&(py>=Y0)&(py<=Y1); up=N[:,2]>=0.5
PL=int(__import__('os').environ.get('PANEL','5')); bz=np.median(c[box&up&(L==PL),2]); print('panel z %.3f'%bz)
seed=box&up&np.isin(L,sl)&(c[:,2]>bz+0.15)
cand=box&(c[:,2]>bz+0.03)&~(up&np.isin(L,bl))
a,b=_tri_adjacency(F); sel=seed.copy()
for _ in range(400):
    add=np.zeros(n,bool)
    for x,y in((a,b),(b,a)): m=sel[y]&cand[x]&~sel[x]; add[x[m]]=True
    if not add.any(): break
    sel|=add
comp=np.arange(n); m2=sel[a]&sel[b]; sa,sb=a[m2],b[m2]
while True:
    mm=np.minimum(comp[sa],comp[sb]); nw=comp.copy(); np.minimum.at(nw,sa,mm); np.minimum.at(nw,sb,mm); nw=nw[nw]
    if np.array_equal(nw,comp): break
    comp=nw
cnt=np.bincount(comp[seed],minlength=n); sel&=cnt[comp]>=20
print('seed',seed.sum(),'sel',sel.sum(),'comps',len(np.unique(comp[sel])))
np.save(out,np.where(sel)[0])
if prev:
    bx=c[box]; ox,oy,k=bx[:,0].min()-2,bx[:,1].max()+2,12
    W=int((np.ptp(bx[:,0])+4)*k); H=int((np.ptp(bx[:,1])+4)*k)
    idx=np.where((c[:,0]>ox)&(c[:,0]<ox+W/k)&(c[:,1]<oy)&(c[:,1]>oy-H/k)&(N[:,2]>0))[0]
    img=Image.new('RGB',(W,H),(40,40,40)); dr=ImageDraw.Draw(img)
    for i in idx[np.argsort(c[idx,2])]:
        sh=0.4+0.6*N[i,2]; col=(255,40,40) if sel[i] else (210,210,210)
        dr.polygon([((V[j,0]-ox)*k,(oy-V[j,1])*k) for j in F[i]],fill=tuple(int(q*sh) for q in col))
    img.save(prev)
