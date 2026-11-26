# rim (wall-top) loop roughness per side: wall-top verts = verts shared by a steep wall face and an exterior face, near rim
from lib2 import *
from scipy.ndimage import gaussian_filter1d
D,V,PL=load_head(); c0,ax,b1,b2,R=frame(); M=np.load(SD+'mirror.npz'); n,d=M['n'],M['d']
mir=lambda X: X-2*((X@n-d)[:,None])*n
def rough(Vx,label):
    th,rho,h,_=polar(Vx,c0,ax,b1,b2,R)
    near=np.linalg.norm(Vx-c0,axis=1)<20
    cand=[i for i,f in enumerate(PL) if near[f].all()]
    wall=set();ext=set()
    for i in cand:
        f=PL[i]; nn=pnormal(Vx,f)
        if np.linalg.det(np.eye(3))<0: pass
        s=nn@ax*(1 if label=='EyeR' else -1)  # mirrored normals flip
        if abs(s)<0.5 and rho[f].max()<0.8 and rho[f].min()>-3: wall.add(i)
        elif s>0.5 and rho[f].min()>-0.5: ext.add(i)
    vw=set(int(x) for i in wall for x in PL[i]); ve=set(int(x) for i in ext for x in PL[i])
    top=np.array(sorted(vw&ve)); top=top[(th[top]>-170)&(th[top]<-50)]
    o=np.argsort(th[top]); top=top[o]
    tt=th[top]; out=[]
    for q,lab in ((rho[top],'rho'),(h[top],'h')):
        g=np.arange(-170,-50,0.05); qi=np.interp(g,tt,q); sm=gaussian_filter1d(qi,20); r=qi-sm
        for lo in (-170,-150,-130,-110,-90,-70):
            m=(g>=lo)&(g<lo+20)
            out.append('%s %-3s th %4d..%4d rms %.3f max %.3f'%(label,lab,lo,lo+20,np.sqrt((r[m]**2).mean()),np.abs(r[m]).max()))
    # also vertex density
    print(label,'wall-top verts',len(top)); print('\n'.join(out))
rough(V,'EyeR'); rough(mir(V),'EyeL')
