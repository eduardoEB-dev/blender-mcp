"""look at the raw 2D colour areas: numbered picture + list"""
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
R="G:/Blender/blender-mcp/Projects/NPMixUp/"; COL={"NP5_Green":(13,138,52),"NP5_Red":(207,20,34),"NP5_HairBrown":(123,59,24),"NP5_Skin":(241,187,140),"NP5_White":(245,245,245),"NP5_Black":(16,16,16),"NP5_Gold":(241,181,24),"NP5_Rim":(27,42,94),"NP7_Globe":(75,46,184)}
f=ImageFont.truetype("arialbd.ttf",34)
for p in ("ElfGirl","ElfBoy","Machine"):
    q=np.load(R+f"Work/puzzle_map_{p}.npz"); C=q["C"]; Y=q["Y"]; nm=[str(s) for s in q["names"]]; px=float(q["px"]); im=np.full(C.shape+(3,),170,"u1"); L=[]
    for k in np.unique(C):
        if k<0: continue
        im[C==k]=COL[nm[k]]; l,n=nd.label(C==k); a=nd.sum(C==k,l,range(1,n+1))*px*px
        for i in np.argsort(-a):
            if a[i]<.5: continue
            m=l==i+1; iz,ix=np.nonzero(m); y=Y[m]; dt=nd.distance_transform_edt(m); j=np.unravel_index(dt.argmax(),dt.shape); L.append((j,nm[k][4:],a[i],float(dt.max()*px),float(q["x0"])+j[1]*px,float(q["z0"])+j[0]*px,np.percentile(y,[1,99]).round(1).tolist()))
    I=Image.fromarray(im[::-1]); d=ImageDraw.Draw(I); print("==",p)
    for n,(j,c,a,r,x,z,y) in enumerate(L):
        w=(j[1],C.shape[0]-1-j[0]); d.text(w,str(n),font=f,fill=(255,0,255),anchor="mm",stroke_width=3,stroke_fill=(255,255,255)); print(n,c,"area",round(a,1),"in-radius",round(r,2),"at",round(x,1),round(z,1),"y 1-99%",y)
    I.save(R+f"Renders/2026-12-10_puzzle/comps_{p}.png")
