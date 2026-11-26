import pickle, time; from lib2 import *
def tris_of(D,k):
    v=D['v%d'%k]; ls,lt,lv=D['ls%d'%k],D['lt%d'%k],D['lv%d'%k]; T=[]
    for s,t in zip(ls,lt):
        f=lv[s:s+t]
        for j in range(1,t-1): T.append((f[0],f[j],f[j+1]))
    return v,np.array(T)
def winding(Q,v,T,chunk=4000):
    A=v[T[:,0]];B=v[T[:,1]];C=v[T[:,2]]; w=np.zeros(len(Q))
    for s in range(0,len(T),chunk):
        a=A[s:s+chunk][None]-Q[:,None];b=B[s:s+chunk][None]-Q[:,None];c=C[s:s+chunk][None]-Q[:,None]
        la,lb,lc=[np.linalg.norm(x,axis=2) for x in (a,b,c)]
        det=np.einsum('ijk,ijk->ij',a,np.cross(b,c))
        den=la*lb*lc+np.einsum('ijk,ijk->ij',a,b)*lc+np.einsum('ijk,ijk->ij',b,c)*la+np.einsum('ijk,ijk->ij',c,a)*lb
        w+=2*np.arctan2(det,den).sum(1)
    return w/(4*np.pi)
if __name__=="__main__":
    D,V,PL=load_head(); c0,ax,b1,b2,R=frame(); P=pickle.load(open(SD+'patch_f.pkl','rb'))
    th,rho,h,_=polar(V,c0,ax,b1,b2,R)
    Zs=P['Z']; zv=set(int(x) for i in Zs for x in PL[i]); keepv=set(int(x) for i,f in enumerate(PL) if i not in set(Zs.tolist()) for x in f) if False else None
    near=np.nonzero(np.linalg.norm(V-c0,axis=1)<22)[0]
    NP=P['NP']
    for k,nm in ((3,'join'),(4,'dome')):
        ev,ET=tris_of(D,k); t=time.time()
        # sanity: closed? winding at far point ~0, at centroid of a tetra-ish interior?
        wo=winding(V[near],ev,ET); wn=winding(NP,ev,ET)
        removed=np.array(sorted(zv-set(int(x) for i,f in enumerate(PL) if i not in set(Zs.tolist()) and np.linalg.norm(V[f[0]]-c0)<26 for x in f)))
        print(nm,'winding range orig',wo.min().round(3),wo.max().round(3),'(%.0fs)'%(time.time()-t))
        ins_o=near[wo>0.5]; ins_r=np.isin(near,removed)
        print(nm,'checkpoint local head verts inside: %d (of which removed by patch %d)'%(len(ins_o),np.isin(ins_o,removed).sum()))
        print(nm,'new patch verts inside: %d  winding max %.3f'%((wn>0.5).sum(),wn.max()))
        np.save(SD+'wind_%s_new.npy'%nm,wn)
