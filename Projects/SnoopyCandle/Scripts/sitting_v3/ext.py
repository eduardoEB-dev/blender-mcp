import numpy as np
from mathutils import Vector; from mathutils.bvhtree import BVHTree
L=lambda n:np.load(f'v2_{n}.npz'); q=L('V5_Body'); c=q['c']
F=[BVHTree.FromPolygons(L(n)['c'].tolist(),L(n)['t'].tolist()) for n in('V6_FootL','V6_FootR')]
def rep(nm,p):
    b=[]
    for a in np.radians(np.arange(35,56,.25)): x=p[:,0]*np.cos(a)-p[:,1]*np.sin(a); y=p[:,0]*np.sin(a)+p[:,1]*np.cos(a); b.append((round(max(np.ptp(x),np.ptp(y)),2),round(float(np.degrees(a)),2),round(np.ptp(x),2),round(np.ptp(y),2)))
    m=min(b); a=np.radians(m[1]); x=p[:,0]*np.cos(a)-p[:,1]*np.sin(a); y=p[:,0]*np.sin(a)+p[:,1]*np.cos(a); print('@',nm,m,'touch heights',[round(float(p[i,2]-32.92),1) for i in(x.argmin(),x.argmax(),y.argmin(),y.argmax())]); return m
rep('body as is',c)
k=np.where((c[:,1]<-30)&(c[:,2]<125))[0]; ins=np.zeros(len(c),bool)
for i in k:
    v=Vector(c[i])
    for t in F:
        n=t.find_nearest(v)
        if (v-n[0]).dot(n[1])<.15: ins[i]=True   # inside the foot (+ .15 gap)
print('@ body points removed by foot sockets',ins.sum()); s=c[~ins]; rep('body with foot sockets',s)
# same, with a slimmer lower body: radial trim, full at the widest height, zero before arms / neck
CX,CY,Z0=462.7,-11.2,32.92; h=s[:,2]-Z0
for T in(1,2,3,4):
    w=np.clip((95-h)/45,0,1); w=w*w*(3-2*w); r=np.hypot(s[:,0]-CX,s[:,1]-CY); z=s.copy(); g=(1-T*w/np.maximum(r,1))[:,None]*1.; g=np.where(r[:,None]<30,1,g); z[:,:2]=[CX,CY]+(s[:,:2]-[CX,CY])*g; rep(f'  + trimmed {T} mm all round low down',z)
print('@ height',np.ptp(c[:,2]).round(2))
