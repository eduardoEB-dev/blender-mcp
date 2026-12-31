"""gcode -> per-XY column: thickness of beige/white on top of black. vox.py <gcode> <png>"""
import re,sys,numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
X0,Y0,W,H=30,30,215,120; P=.1; nx,ny=int(W/P),int(H/P)
top=np.full((ny,nx),-1,np.int8); ztop=np.zeros((ny,nx)); zblk=np.full((ny,nx),-9.); 
tool=None;x=y=z=0.;feat="";seen=set()
for l in open(sys.argv[1],errors="replace"):
    if l.startswith("; FEATURE:"): feat=l[10:].strip(); continue
    if l.startswith("; Z_HEIGHT:"): z=float(l[11:]); continue
    m=re.match(r"T(\d+)\b",l)
    if m:
        if int(m[1])<3: tool=int(m[1]); seen.add(tool)
        continue
    if l[:3] in("G1 ","G0 ","G2 ","G3 "):
        a=re.search(r"X(-?[\d.]+)",l);b=re.search(r"Y(-?[\d.]+)",l);e=re.search(r" E(-?[\d.]+)",l)
        u=float(a[1]) if a else x; v=float(b[1]) if b else y
        if e and float(e[1])>0 and (a or b) and tool is not None and "ower" not in feat and "upport" not in feat:
            n=max(2,int(np.hypot(u-x,v-y)/(P/2))+1); t=np.linspace(0,1,n); 
            for o in(-1,0,1):
              for q in(-1,0,1):
                i=((y+(v-y)*t-Y0)/P).astype(int)+o; j=((x+(u-x)*t-X0)/P).astype(int)+q; k=(i>=0)&(i<ny)&(j>=0)&(j<nx); i=i[k];j=j[k]
                top[i,j]=tool; ztop[i,j]=z
                if tool==2: zblk[i,j]=z
        x,y=u,v
print("tools",seen,"max z",ztop.max())
d=ztop-zblk; hid=(top!=2)&(top>=0)&(zblk>0)&(d<.8)
for c in(0,1): print("tool",c,"area mm2 over black, cover <0.3/<0.5/<0.8:",[(round(((top==c)&(zblk>0)&(d<q)).sum()*P*P,1)) for q in(.3,.5,.8)])
img=np.zeros((ny,nx,3)); C={0:(.95,.75,.55),1:(1,1,1),2:(0,0,0)}
for c in C: img[top==c]=C[c]
img[top<0]=(.5,.5,.65); img[hid&(top==0)]=np.c_[np.ones(3),np.zeros(3),np.zeros(3)][0]; img[hid&(top==1)]=(0,.3,1)
fig,a=plt.subplots(figsize=(21,12)); a.imshow(img,origin="lower"); plt.tight_layout(); plt.savefig(sys.argv[2],dpi=85)
