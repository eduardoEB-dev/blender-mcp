"""Hand-traced lace strokes [(pts),(width)] snapped to edges by watershed -> lace masks (laces.npz) + overlay previews."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ni
X0,Z0,G=-47.,-1.,.1; ST=2
FRONT=[
 # X laces between fingers
 ([(1.8,78.5),(15.5,85)],3.2),([(4.5,86.5),(11.5,77.5)],3.0),
 ([(14,76.5),(28,80.5)],3.2),([(17.5,83.5),(24.5,71)],3.2),
 ([(25.5,71.5),(30,71.5),(38,67.5)],3.4),([(28,77.5),(30,70),(33,62.5)],2.8),
 # index wrap
 ([(-13.5,82.8),(-5,82.8)],6.4),
 # web top rim wraps
 ([(-34,79),(-31.5,84.5)],3),([(-28.5,80.5),(-26.5,86.5)],3),([(-23.5,82),(-21.5,88)],3),([(-18.5,83.5),(-17,89.5)],3),
 # thumb inner wraps
 ([(-37,43.5),(-29.5,43)],5),([(-31,37.5),(-22.5,39)],3.6),([(-27.5,33.5),(-20.5,35)],4),
 ([(-26.5,27),(-19.5,28.5)],4),([(-24.5,23),(-17.5,25)],4),([(-23.5,13.5),(-13,18)],4.5),([(-28.5,10.5),(-23,11)],3.5),
 # thumb outer
 ([(-39,29.5),(-32,30)],3.4),([(-36,24),(-30.5,26.5)],3),
 # heel wraps
 ([(-16.5,6),(-8,13.5)],3.4),([(-7.5,3.5),(-0.5,13)],3.4),([(1,3.5),(5.5,13)],3.4),([(9,5.5),(12,15)],3.2),([(14.5,8),(17,17)],3.2),
 # pinky-side rim
 # outer thumb rim
 ([(-38,51.5),(-32,50.5)],4.5),([(-39,58.5),(-34,58.5)],2.6),([(-39.5,73),(-41,61)],3),([(-36.5,72),(-37,61)],3),
 ([(-42,46),(-38,44)],3),([(-41,41),(-37,39)],3),([(-33,21),(-29,18)],3),([(-31,15),(-27,14)],3),
 # outer pinky rim
 ([(42.5,65),(42.5,54)],2.5),([(39.5,45),(38,40)],3),([(37.5,38),(35.5,33)],3.5),([(23.5,10),(19,8)],3.5),
 ([(19.5,13),(21,21)],3),([(23,14),(26,21)],3.2),([(27,19),(30.5,26)],3.2),([(30,25),(33,29)],2.8),
]
BACK=[
 ([(38.5,69.5),(22.5,69.5)],3.),([(27.5,77.5),(32,60)],3.),([(29,64),(26.5,53)],2.5),([(22,45),(19,40)],5.),
 ([(17,82),(3,73.5)],3.),([(16,72),(2.5,83)],3.),
 ([(-1,82.5),(-15,74.5)],3.),([(-2.5,73),(-15,83)],3.),
 ([(-23.5,86.5),(-27.5,75)],3.),([(-28,80),(-33.5,77)],3.),
 ([(35.5,35),(34,31)],3.5),([(33.5,30),(29.5,27)],3.),([(31,23.5),(26,20)],3.5),([(27,13),(23,12)],4.),
 ([(-27.5,29),(-38,31)],3.),([(-35,36),(-34.5,29.5)],2.5),([(-26,17),(-30,21.5)],3.),
 ([(-38,65),(-40,57)],3.),([(-30,69),(-32,66)],2.),([(-36,54),(-31,41)],2.5),
]
def masks(H,M,strokes):
    h=ni.gaussian_filter(np.where(M,H,0),1.5)[::ST,::ST]; m=M[::ST,::ST]
    gz,gx=np.gradient(h,G*ST); e=np.hypot(gx,gz); e=(np.clip(e/np.percentile(e[m],99.5),0,1)*65000).astype(np.uint16)
    hh,w=h.shape; seed=Image.new('L',(w,hh),0); near=Image.new('L',(w,hh),0); d1,d2=ImageDraw.Draw(seed),ImageDraw.Draw(near)
    P=lambda p:((p[0]-X0)/(G*ST),(p[1]-Z0)/(G*ST))
    for pts,wd in strokes:
        q=[P(p) for p in pts]
        d1.line(q,fill=255,width=max(1,int(wd*.45/(G*ST)))); d2.line(q,fill=255,width=int((wd+2.6)/(G*ST)))
    s=np.asarray(seed)>0; n=np.asarray(near)>0
    mk=np.zeros(h.shape,np.int16); mk[~n]=2; mk[~m]=2; mk[s&m]=1
    r=ni.watershed_ift(e,mk)==1
    r=ni.gaussian_filter((r&m).astype(float),2)>.5
    return ni.zoom(r.astype(float),ST,order=1)[:H.shape[0],:H.shape[1]]>.5
if __name__=='__main__':
    d=np.load('maps.npz'); Hf,Mf,Hb,Mb=d['Hf'],d['Mf'],d['Hb'],d['Mb']
    lf=masks(Hf,Mf,FRONT)&Mf; lb=masks(Hb,Mb,BACK)&Mb
    np.savez_compressed('laces.npz',lf=lf,lb=lb); print('area',lf.sum()/100,lb.sum()/100)
    def prev(H,M,L,n,flip):
        s=-1 if flip else 1; gz,gx=np.gradient(ni.gaussian_filter(H,.8),.1); a=np.clip((.5+.45*s*gx-.45*gz)*.8+H/H[M].max()*.3,0,1)
        tan=np.array([.85,.5,.15]); blk=np.array([.12,.12,.14])
        c=np.where(L[...,None],blk+a[...,None]*.5,tan*(a[...,None]+.25)); c=c*M[...,None]
        c=c[::-1]; c=c[:,::-1] if flip else c
        Image.fromarray((np.clip(c,0,1)*255).astype(np.uint8)).save(n)
    prev(Hf,Mf,lf,'pf.png',False); prev(Hb,Mb,lb,'pb.png',True)
