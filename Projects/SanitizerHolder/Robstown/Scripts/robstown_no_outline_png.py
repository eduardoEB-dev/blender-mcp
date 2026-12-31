# region-aware edit of a COPY of the source: drop outlines, keep only cotton crease lines
import numpy as np
from PIL import Image
from scipy import ndimage as nd
P=r'G:\gimp-mcp\Projects\SVG\Robstown\Images'
im=Image.open(P+r'\Robstown Cotton Pickers Emblem (2).png').convert('RGBA')
S=2; im=im.resize((im.width*S,im.height*S),Image.LANCZOS)
a=np.array(im).astype(int); al=a[...,3]>128
pal=np.array([[3,1,1],[250,1,1],[28,200,29],[252,251,251]])
lab=((a[...,None,:3]-pal)**2).sum(-1).argmin(-1)
K,R,G,W=[(lab==i)&al for i in range(4)]
big=lambda m,n:np.isin(nd.label(m)[0],[i+1 for i,c in enumerate(np.bincount(nd.label(m)[0].ravel())[1:]) if c>=n])
R,G,W=big(R,2000),big(G,2000),big(W,2000); K=al&~R&~G&~W
D=lambda m:nd.distance_transform_edt(~m)
def dil(m,r):return D(m)<=r
def ero(m,r):return nd.distance_transform_edt(m)>r
mm=0.04785/S*1.0   # mm per px at 60 mm art height
px=lambda v:v/mm
pad=200; f=lambda m:np.pad(m,pad)
R,G,W=f(R),f(G),f(W); K=f(K); K_=lambda m:m
dg,dw=D(G),D(W)
cl=lambda m,r:ero(dil(m,px(r)),px(r))
Qw=nd.binary_fill_holes(cl(W|G,1.15))              # crease roots + white/green gap
side=big(~G&(dw<px(1.3)),50000)                    # cotton side only
Q=(Qw&(dw<px(1.3))&K)
lb=nd.label(~G&(Q|W))[0]; Q&=lb==np.bincount(lb[W]).argmax()   # only what touches the cotton
print('Q',Q.sum(),'Qw&K',(Qw&K).sum(),'lab',len(np.bincount(lb[W])),np.bincount(lb[W])[:6]);near=Q&(dg<px(1.0))
cre=Q&~near; op=dil(ero(cre,px(.21)),px(.23))&cre; op=big(op,int(px(1)**2*1.0))
W2=W|(Q&~op);print('cre',cre.sum(),'op',op.sum(),np.bincount(nd.label(op)[0].ravel())[1:])
U=G|W2|op; keep=dil(ero(U,px(.8)),px(.8)); W2&=keep; op&=keep
Ls=[~(W2|op),W2,op]; B=np.stack([nd.gaussian_filter(np.where(G,(i==1),m).astype(np.float32),px(.13)) for i,m in enumerate(Ls)]).argmax(0)
print('op2',op.sum());W2=big((B==1)&~G,20000); op=big((B==2)&~G,int(px(1)**2*.9)); G2=G
hole=nd.binary_fill_holes(G2|W2|op)&~(G2|W2|op); W2|=hole
C=nd.binary_fill_holes(R)&~R
o=np.zeros(R.shape+(4,),np.uint8)
for m,c in ((R,(250,1,1)),(G2,(28,200,29)),(W2,(252,251,251)),(op,(3,1,1)),(C,(128,128,128))): o[m]=(*c,255)
o=o[pad:-pad,pad:-pad]; Image.fromarray(o).save(P+r'\Robstown_NoOutline.png')
b=Image.new('RGBA',(o.shape[1],o.shape[0]),(70,110,170,255)); b.alpha_composite(Image.fromarray(o)); b.convert('RGB').resize((1254,1254)).save('noout_view.png')
