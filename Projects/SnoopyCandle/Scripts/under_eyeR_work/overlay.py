import sys; sys.path.insert(0,r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/under_eyeR_work')
from common import *
from PIL import Image, ImageDraw
F=np.load(SD+'frame.npz'); c0,ax,b1,b2,R=[F[k] for k in 'c0 ax b1 b2 R'.split()]
tgt=np.array([478,-60,234.]); d=np.array([0,-0.913,0.407]); d/=np.linalg.norm(d); sc=36; W,H=1400,1000
up=np.array([0,0,1.])-d*d[2]; up/=np.linalg.norm(up); rt=np.cross(up,d)
def px(p): q=p-tgt; return (W/2+(q@rt)/sc*W, H/2-(q@up)/sc*W)
im=Image.open(SD+'ck_nw.png').convert('RGB'); dr=ImageDraw.Draw(im)
for t in range(-180,1,10):
    nb=len(R); i=int((t+180)/360*nb)%nb
    dirv=np.cos(np.radians(t))*b1+np.sin(np.radians(t))*b2
    for rr,col in [(R[i],(255,0,0)),(R[i]+3,(0,0,255))]:
        x,y=px(c0+dirv*rr); dr.ellipse([x-4,y-4,x+4,y+4],fill=col)
    x,y=px(c0+dirv*(R[i]+4.5)); dr.text((x,y),str(t),fill=(0,0,0))
im.save(SD+'ck_nw_theta.png')
