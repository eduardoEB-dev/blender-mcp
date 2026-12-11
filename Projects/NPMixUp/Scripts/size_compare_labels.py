"""adds the measurements to size_compare.py's _front.png -> size_front.png"""
import os
from PIL import Image,ImageDraw,ImageFont
D="G:/Blender/blender-mcp/Projects/NPMixUp/Renders/2026-12-10_size-compare/"; I=Image.open(D+"_front.png").convert("RGB"); d=ImageDraw.Draw(I); k=2400/480; X=lambda x:1200+(x+15)*k; Z=lambda z:700-(z-100)*k; f=ImageFont.truetype("arialbd.ttf",42); g=ImageFont.truetype("arialbd.ttf",60); c=(25,30,50)
def H(x0,x1,z,t):
    a,b,y=X(x0),X(x1),Z(z); d.line((a,y,b,y),fill=c,width=5); [d.line((q,y-16,q,y+16),fill=c,width=5) for q in (a,b)]; d.text(((a+b)/2,y-12),t,font=f,fill=c,anchor="mb")
def V(z0,z1,x,t,side):
    a,b,q=Z(z0),Z(z1),X(x); d.line((q,a,q,b),fill=c,width=5); [d.line((q-16,y,q+16,y),fill=c,width=5) for y in (a,b)]; d.text((q+side*24,(a+b)/2),t,font=f,fill=c,anchor="rm" if side<0 else "lm")
m=lambda v,dx,s:(v-112.75)*s+dx
H(m(24.8,-105,1),m(221,-105,1),211,"196 mm"); V(0,205,-203,"205 mm",-1); H(m(24.8,88,.55),m(221,88,.55),133,"108 mm"); V(0,127,172,"127 mm",1)
d.text((X(-105),Z(-13)),"Full size",font=g,fill=c,anchor="mm"); d.text((X(88),Z(-13)),"55%",font=g,fill=c,anchor="mm"); I.save(D+"size_front.png"); os.remove(D+"_front.png")
