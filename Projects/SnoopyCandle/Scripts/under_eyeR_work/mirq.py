from lib2 import *
D,V,PL=load_head(); c0,ax,b1,b2,R=frame(); M=np.load(SD+'mirror.npz'); n,d=M['n'],M['d']
mir=lambda X: X-2*((X@n-d)[:,None])*n
T=[]
for f in PL:
    for k in range(1,len(f)-1): T.append((f[0],f[k],f[k+1]))
T=np.array(T)
def stats(Vx,label):
    th,rho,h,_=polar(Vx,c0,ax,b1,b2,R)
    loc=(np.linalg.norm(Vx-c0,axis=1)<25)
    tm=loc[T].all(1); TT=T[tm]
    nn=np.cross(Vx[TT[:,1]]-Vx[TT[:,0]],Vx[TT[:,2]]-Vx[TT[:,0]]); ar=np.linalg.norm(nn,axis=1)/2; nn/=np.maximum(2*ar,1e-12)[:,None]
    cth=th[TT].mean(1); crho=rho[TT].mean(1); ext=np.abs(nn@ax)>=0.5
    E=edges_of(TT,range(len(TT)))
    mx=np.zeros(len(TT))
    for e,fs in E.items():
        if len(fs)==2:
            a=np.degrees(np.arccos(np.clip(nn[fs[0]]@nn[fs[1]],-1,1))); mx[fs[0]]=max(mx[fs[0]],a); mx[fs[1]]=max(mx[fs[1]],a)
    # steep-in-exterior (shards): faces with rho>0.6 and |n.ax|<0.5
    for lo,hi in [(0,0.6),(0.6,2),(2,3.5),(3.5,6.5)]:
        m=(cth>-165)&(cth<-50)&(crho>=lo)&(crho<hi)
        sh=m&~ext&(crho>0.6)
        print('%s rho %.1f-%.1f tris %4d  dihedral p50 %5.1f p95 %5.1f max %5.1f  steep %d  minarea %.4f'%(label,lo,hi,m.sum(),*np.percentile(mx[m],[50,95,100]),sh.sum(),ar[m].min()))
stats(V,'EyeR      ')
stats(mir(V),'EyeL(mirr)')
