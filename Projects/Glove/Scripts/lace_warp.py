"""Warp Laces_Front SVG onto Meshy body (thin-plate spline: silhouette + lace landmarks) -> lace_mask.npz (L, 0.1 grid, map coords) + overlay grids."""
import numpy as np, sys
from PIL import Image, ImageDraw
from scipy import ndimage as ni
from scipy.interpolate import RBFInterpolator as RBF
from lacesvg import load, ring_mask
G,X0,Z0=.1,-47.,-1.
d=np.load('maps.npz'); Hf,Mf=d['Hf'],d['Mf']
# landmarks: svg units -> mesh mm
LM=[((3612,1262),(8.2,82.1)),((4662,1600),(20.7,78)),((5375,2280),(31,71)),((2437,1094),(-9.3,83)),
    ((1906,844),(-17.7,86.5)),((1562,950),(-22.5,85)),((1237,1125),(-27.5,83.5)),((843,1312),(-32.7,82)),
    ((4720,4980),(22.3,30.4)),((5094,4375),(25.9,37.9)),((5500,3625),(31.8,50.8)),((2952,597),(0,87.6))]
# right rim strip on mesh + bbox-map anchors far from the area in work (left, bottom)
LM+=[((6406,3437),(42.6,52)),((6280,4250),(40,42)),((5250,5500),(28,15))]
bb=lambda p:(-45.9+(p[0]+.4)*.014121,101.4-(p[1]+.7)*.01568)
LM+=[(p,bb(p)) for p in [(100,3000),(300,1900),(700,4500),(1500,5600),(2500,6250),(3500,6300),(4500,6000),(2000,3600)]]
_,_,Pb=load('Front','Black')
src=np.array([a for a,_ in LM],float); dst=np.array([b for _,b in LM],float)
tps=RBF(src/1000,dst,kernel='thin_plate_spline',smoothing=.02)
def fn(p):
    q=tps(p/1000); return np.c_[(q[:,0]-X0)/G-.5,(q[:,1]-Z0)/G-.5]
L=ring_mask(Pb,fn,Hf.shape)
np.savez_compressed('lace_mask.npz',L=L)
print('resid lm',np.round(np.hypot(*(tps(src/1000)-dst).T)[:15],2)); print('area',L.sum()/100,'outside body',(L&~Mf).sum()/100)
if __name__=='__main__':
    S=sys.argv[1]
    gz,gx=np.gradient(ni.gaussian_filter(Hf,1.),.1); v=np.clip(.55+.5*gx-.5*gz,0,1)*Mf
    rgb=np.stack([v,v,v],-1); rgb[L]=rgb[L]*.3+np.array([1,.15,.05])*.7
    def view(x0,x1,z0,z1,out,k):
        r0,r1,c0,c1=[int(q) for q in((z0-Z0)/G,(z1-Z0)/G,(x0-X0)/G,(x1-X0)/G)]
        o=Image.fromarray((rgb[r0:r1,c0:c1][::-1]*255).astype(np.uint8)).resize((int((x1-x0)*k),int((z1-z0)*k)),Image.BILINEAR); D=ImageDraw.Draw(o)
        for x in range(int(x0//5*5),int(x1)+1,5):
            D.line([((x-x0)*k,0),((x-x0)*k,o.height)],fill=(0,255,255) if x%10==0 else (0,100,110))
            if x%10==0: D.text(((x-x0)*k+2,2),str(x),fill=(255,255,0))
        for z in range(int(z0//5*5),int(z1)+1,5):
            D.line([(0,(z1-z)*k),(o.width,(z1-z)*k)],fill=(0,255,255) if z%10==0 else (0,100,110))
            if z%10==0: D.text((2,(z1-z)*k+2),str(z),fill=(255,255,0))
        o.save(out)
    view(-47,47,-1,103,S+'/w_all.png',10); view(-40,47,50,95,S+'/w_top.png',11.5); view(10,47,12,66,S+'/w_right.png',16)
