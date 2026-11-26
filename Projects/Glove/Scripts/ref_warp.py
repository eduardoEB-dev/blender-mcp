"""Warp FrontView photo onto body map grid (TPS: pocket corners, X crossings, slit ends, loop) for tracing in mm -> ref_warp.png + grid crops."""
import numpy as np, sys
from PIL import Image, ImageDraw
from scipy import ndimage as ni
from scipy.interpolate import RBFInterpolator as RBF
G,X0,Z0=.1,-47.,-1.
IMG='G:/gimp-mcp/Projects/BetterResolution/Glove/SVG/Laces/Images/FrontView.png'
# reference px -> mesh mm
LM=[((785,750),(2.2,55.2)),((545,805),(-14.3,50.2)),((1020,805),(18.7,50.2)),((785,1215),(2.2,17.2)),
    ((840,365),(8.2,82.1)),((1040,435),(20.7,78)),((1195,560),(31,71)),((600,335),(-9.3,83)),((700,200),(0,94.75)),
    ((795,665),(2.5,60)),((960,715),(13.5,57.5)),((1095,845),(22.5,51)),
    ((490,285),(-17.7,86.5)),((1415,680),(45.6,60)),((800,1415),(1,.3)),((118,640),(-45.7,62)),((1300,1180),(36,16)),((300,1270),(-33,12))]
src=np.array([b for _,b in LM],float); dst=np.array([a for a,_ in LM],float)
inv=RBF(src,dst,kernel='thin_plate_spline',smoothing=.02)
d=np.load('maps.npz'); Mf=d['Mf']; H,W=Mf.shape
yy,xx=np.mgrid[0:H,0:W]; X=(xx+.5)*G+X0; Z=(yy+.5)*G+Z0
P=np.c_[X[::2,::2].ravel(),Z[::2,::2].ravel()]; q=inv(P).reshape(*X[::2,::2].shape,2)
q=ni.zoom(q,(2,2,1),order=1)[:H,:W]; q=np.pad(q,((0,H-q.shape[0]),(0,W-q.shape[1]),(0,0)),mode='edge')
A=np.asarray(Image.open(IMG).convert('RGB')).astype(float)
R=np.stack([ni.map_coordinates(A[...,c],[q[...,1],q[...,0]],order=1,mode='nearest') for c in range(3)],-1)/255
np.save('ref_warp.npy',R.astype('f4'))
def view(x0,x1,z0,z1,out,k):
    r0,r1,c0,c1=[int(v) for v in((z0-Z0)/G,(z1-Z0)/G,(x0-X0)/G,(x1-X0)/G)]
    a=R[r0:r1,c0:c1].copy(); e=Mf^ni.binary_erosion(Mf,iterations=2); a[e[r0:r1,c0:c1]]=[0,1,0]
    o=Image.fromarray((a[::-1]*255).astype(np.uint8)).resize(((x1-x0)*k,(z1-z0)*k),Image.BILINEAR); D=ImageDraw.Draw(o)
    for x in range(x0,x1+1):
        if x%5==0:
            D.line([((x-x0)*k,0),((x-x0)*k,o.height)],fill=(0,160,255) if x%10 else (0,0,255)); D.text(((x-x0)*k+2,2),str(x),fill=(0,0,200))
    for z in range(z0,z1+1):
        if z%5==0:
            D.line([(0,(z1-z)*k),(o.width,(z1-z)*k)],fill=(0,160,255) if z%10 else (0,0,255)); D.text((2,(z1-z)*k+2),str(z),fill=(0,0,200))
    o.save(out)
if __name__=='__main__':
    s=sys.argv[1]
    view(-47,47,-1,92,s+'/rw_all.png',10); view(12,47,12,62,s+'/rw_right.png',19); view(-47,-12,18,80,s+'/rw_left.png',15); view(-40,42,-1,26,s+'/rw_bot.png',12)
