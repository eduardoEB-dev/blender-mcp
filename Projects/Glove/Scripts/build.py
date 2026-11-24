"""Height maps -> params: front/back bas-relief, web gaps, pocket, loop, sockets -> maps.npz + previews."""
import numpy as np
from PIL import Image
from scipy import ndimage as ni, sparse as sp
from scipy.sparse.linalg import spsolve
G=.1; X0,Z0=-47.,-1.
PX=lambda x:((np.asarray(x)-X0)/G-.5); PZ=lambda z:((np.asarray(z)-Z0)/G-.5)
d=np.load('hm.npz'); f=d['front'];b=d['back']; M0=np.isfinite(f)
_i=ni.distance_transform_edt(~M0,return_distances=False,return_indices=True); f=f[tuple(_i)]; b=b[tuple(_i)]
H,W=f.shape; zz,xx=np.mgrid[0:H,0:W]; X=(xx+.5)*G+X0; Z=(zz+.5)*G+Z0
# params
FMAX=14.; BMAX=6.; EMB=(33.,38.); CLR=.15; PC=(2.2,36.2); PDEPTH=2.2
RC=(0.,94.75); R_O,R_I=6.8,3.2; RT=6.
# --- loop removed from relief
ring=np.hypot(X-RC[0],Z-RC[1]); topring=(ring<R_O+.6)&(Z>89.5)
M=ni.binary_opening(ni.gaussian_filter(M0.astype(float),3)>.5,iterations=3)&~topring
# --- web gaps from thickness
th=np.where(M0,b-f,99)
for p in [(-20,72),(-24,68),(-16,74),(-18,56),(-20,54),(-16,58),(-22,62),(-14,62)]: print(p,th[int(PZ(p[1])),int(PX(p[0]))].round(1))
win=(X>-31)&(X<-13)&(Z>49)&(Z<80)
print('web thick pct',np.percentile(th[win&M0],[5,20,50]))
gap=ni.gaussian_filter((th<WTH if (WTH:=9.0) else 0).astype(float)*win,4)>.5
gap=ni.binary_opening(gap,iterations=15); gap=ni.binary_erosion(gap,iterations=6)
lab,n=ni.label(gap); s=ni.sum(gap,lab,range(1,n+1)); print('gaps',n,(np.array(s)*G*G).round(1))
gap=np.isin(lab,[i+1 for i,v in enumerate(s) if v*G*G>12])
gap=ni.gaussian_filter(gap.astype(float),9)>.5
# --- shield mask from art
from svgpoly import load, unary_union
from PIL import ImageDraw
_g=load('../SVG/BLB_Gold.svg'); _o=unary_union(_g+load('../SVG/BLB_Black.svg')).buffer(.05).buffer(-.05)
sw,sh=int(EMB[0]/G),int(EMB[1]/G)
_i=Image.new('L',(sw,sh),0); ImageDraw.Draw(_i).polygon([(x/G,y/G) for x,y in _o.exterior.coords],fill=255)
sm=np.asarray(_i)[::-1]>127
S=np.zeros((H,W),bool); ox,oz=int(PX(PC[0]-EMB[0]/2)),int(PZ(PC[1]-EMB[1]/2)); S[oz:oz+sh,ox:ox+sw]=sm
ds=ni.distance_transform_edt(~S)*G; np.savez_compressed('shield.npz',sm=sm)
pocket=ds<=CLR; old=ds<2.4
# --- inpaint old pocket on front surface (Laplace, 0.4 grid)
hf=np.where(M,-f,0.); hb=np.where(M,b,0.)
y0,y1=np.where(old.any(1))[0][[0,-1]]; x0,x1=np.where(old.any(0))[0][[0,-1]]; pad=20
y0-=pad;y1+=pad;x0-=pad;x1+=pad; st=4
c=hf[y0:y1:st,x0:x1:st].copy(); r=old[y0:y1:st,x0:x1:st]; idx=-np.ones(c.shape,int); idx[r]=np.arange(r.sum())
A=sp.lil_matrix((r.sum(),r.sum())); B=np.zeros(r.sum())
for (i,j),k in zip(np.argwhere(r),idx[r]):
    A[k,k]=4
    for a_,b_ in((1,0),(-1,0),(0,1),(0,-1)):
        if idx[i+a_,j+b_]>=0:A[k,idx[i+a_,j+b_]]=-1
        else:B[k]+=c[i+a_,j+b_]
c[r]=spsolve(A.tocsr(),B); up=ni.zoom(c,st,order=1)[:y1-y0,:x1-x0]
blend=np.clip(ni.gaussian_filter(old.astype(float),5),0,1)
blend=np.where(old,1,0)*1.; blend=ni.gaussian_filter(blend,4)
hf[y0:y1,x0:x1]=hf[y0:y1,x0:x1]*(1-blend[y0:y1,x0:x1])+up*blend[y0:y1,x0:x1]
# --- two-band compression
def relief(h,M,sig,lo,span,k,dcl):
    w=ni.gaussian_filter(M.astype(float),sig)+1e-6; L=ni.gaussian_filter(h*M,sig)/w
    p0,p1=np.percentile(L[M],[1,99]); t=np.clip((L-p0)/(p1-p0),0,1)
    return lo+span*t+k*np.clip(h-L,-dcl,dcl)
dist=lambda m:ni.distance_transform_edt(m)*G
Mg=M&~gap
Hf=relief(hf,Mg,40,3.6,9.,.85,3.5); Hb=relief(hb,Mg,60,1.8,3.6,.35,1.5)
def round_edge(H,m,R,floor):
    e=np.clip(dist(m)/R,0,1); return floor+(H-floor)*np.sqrt(1-(1-e)**2)
Hf=round_edge(Hf,Mg,2.5,.8); Hb=round_edge(Hb,Mg,2.,.8)
# --- pocket + raised frame
around=ni.gaussian_filter(np.where(pocket,0,Hf)*Mg,25)/(ni.gaussian_filter((~pocket&Mg).astype(float),25)+1e-6)
ringz=(ds>CLR)&(ds<CLR+1.6); surf=np.median(Hf[ringz]); print('pocket surround',surf, Hf[ringz].min(),Hf[ringz].max())
frame=np.clip(1-np.abs(ds-(CLR+.9))/.9,0,1); Hf=np.maximum(Hf,0)+0
Hf=Hf*(1-np.clip(1.5-ds/1.,0,1)*(ds<1.5))+surf*np.clip(1.5-ds/1.,0,1)*(ds<1.5)
Hf=Hf+.45*np.sqrt(frame)
floor=surf-PDEPTH; print('pocket floor',floor)
Hf=np.where(pocket,floor,Hf)
Hf=np.clip(Hf,.8,FMAX); Hb=np.clip(Hb,.8,BMAX)
# --- loop on front half only
rp=np.clip(1-((ring-(R_O+R_I)/2)/((R_O-R_I)/2))**2,0,1)
inr=(ring>=R_I)&(ring<=R_O)&(Z>87.)
rh=1.2+(RT-1.2)*np.sqrt(rp)
Mf=Mg|(inr)
Hf=np.where(inr,np.maximum(np.where(Mg,Hf,0),rh),Hf)
Mb=Mg
# --- dowel sockets: 1.75 filament, dia 2.2, depth 2.6 per half
from scipy.ndimage import minimum_filter
SR=2.2; rr=int(SR/G); yy,xg=np.ogrid[-rr:rr+1,-rr:rr+1]; disk=yy*yy+xg*xg<=rr*rr
ok=(minimum_filter(np.where(Mb,Hf,0),footprint=disk)>=4.0)&(minimum_filter(np.where(Mb,Hb,0),footprint=disk)>=3.6)&(ds>3.5)
pts=np.argwhere(ok); print('socket candidates',len(pts))
sel=[pts[np.argmax(pts[:,0]+abs(pts[:,1]-470)*.1)]]
for _ in range(2):
    dd=np.min([np.hypot(*(pts-p).T) for p in sel],axis=0); sel.append(pts[np.argmax(dd)])
SOCK=[((c+.5)*G+X0,(r+.5)*G+Z0) for r,c in sel]; print('sockets',[(round(a,1),round(b,1)) for a,b in SOCK])
Bot=np.zeros_like(Hf,dtype='f4')
for sx,sz in SOCK: Bot[np.hypot(X-sx,Z-sz)<=1.1]=2.6
np.savez_compressed('maps.npz',Hf=Hf.astype('f4'),Hb=Hb.astype('f4'),Mf=Mf,Mb=Mb,Bot=Bot,floor=floor,gap=gap,pocket=pocket,X0=X0,Z0=Z0,G=G)
print('Hf',Hf[Mf].min(),Hf[Mf].max(),'Hb',Hb[Mb].min(),Hb[Mb].max(),'total max',(Hf+Hb)[Mb].max(),'gap areas',lab.max())
print('min total at pocket',(Hf+Hb)[pocket&Mb].min())
def shade(h,m,s=1):
    gz,gx=np.gradient(ni.gaussian_filter(h,.8),.1); v=(.55+.5*s*gx-.5*gz)
    return np.clip(v*.7+h/ (h[m].max())*.35,0,1)*m
Image.fromarray((shade(Hf,Mf)[::-1]*255).astype(np.uint8)).save('nf.png')
Image.fromarray((shade(Hb,Mb,-1)[::-1,::-1]*255).astype(np.uint8)).save('nb.png')
