from plib import *
D=load_parts(); V=D['v0']; PL=polys(D,0); c0,ax,b1,b2,R=frame()
print('c0',c0,'ax',ax,'b1',b1,'R min/max %.2f %.2f'%(R.min(),R.max()))
th,rho,h,Rt=polar(V,c0,ax,b1,b2,R)
# midline x=462.94 in polar: points on plane near eye height
for t in [150,165,180,-165,-150]:
    # find rho at which a point along that theta direction at h=0 hits x=462.94
    d=np.cos(np.radians(t))*b1+np.sin(np.radians(t))*b2
    r=(462.94-c0[0])/d[0] if abs(d[0])>1e-3 else np.nan
    print('theta',t,'midline at radius %.2f rho %.2f'%(r, r-Rof(t,R)))
near=np.linalg.norm(V-c0,axis=1)<30
cand=[i for i,f in enumerate(PL) if near[f].all()]
N=np.array([pnormal(V,PL[i]) for i in cand]); cth=np.array([th[PL[i]].mean() for i in cand]); crho=np.array([rho[PL[i]].mean() for i in cand])
E=edges_of(PL,cand); idx={f:k for k,f in enumerate(cand)}
mx=np.zeros(len(cand))
for e,fs in E.items():
    if len(fs)==2:
        a,b=idx[fs[0]],idx[fs[1]]; ang=np.degrees(np.arccos(np.clip(N[a]@N[b],-1,1))); mx[a]=max(mx[a],ang); mx[b]=max(mx[b],ang)
ext=(N@ax>0.3)
print('dihedral p95 per theta(30deg) x rho band, exterior faces (n.ax>0.3)')
rb=[(-0.5,0.6),(0.6,2),(2,4),(4,7),(7,10),(10,14)]
print('theta   '+' '.join('%9s'%('%g-%g'%r) for r in rb))
for t0 in range(-180,180,30):
    row=[]
    for r0,r1 in rb:
        m=ext&(cth>=t0)&(cth<t0+30)&(crho>=r0)&(crho<r1)
        row.append('%4.0f/%4d'%(np.percentile(mx[m],95),m.sum()) if m.sum()>5 else '    -    ')
    print('%4d..%4d '%(t0,t0+30)+' '.join(row))
np.savez(SD+'survey.npz',cand=cand,mx=mx,cth=cth,crho=crho,nax=N@ax)
