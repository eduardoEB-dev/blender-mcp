import json, numpy as np
from scipy.spatial import cKDTree
AX=np.array([462.9,-8.35,0])
d=np.load("scan_data.npz"); co=d["co"]-AX; tri=d["tri"]; P=d["pairs"]; inv=d["involved"]; esc=d["escape"]/int(d["ndirs"])
tc=co[tri].mean(1)
src=np.load("../hybrid_feasibility/source_triangles.npz")
tg=src["tongue"].reshape(-1,3)-AX
print("tongue bbox local", tg.min(0).round(1), tg.max(0).round(1), "(saved pose; report says seated pose differs)")
# R0 region box
lo=np.array([-20,-60,160]); hi=np.array([20,-34,190])
inR0=lambda p:((p>lo)&(p<hi)).all(1)
pm=(tc[P[:,0]]+tc[P[:,1]])/2; m=inR0(pm)
print("R0 pairs", m.sum(), {n:int(((P[:,2]==k)&m).sum()) for k,n in enumerate(['cross','overlap','ambig'])})
# overlap: are both triangles the same vertex set (exact dup faces) or distinct coincident sheets?
ov=P[m&(P[:,2]==1)]
same=np.array([set(map(tuple,np.round(co[tri[a]],4)))==set(map(tuple,np.round(co[tri[b]],4))) for a,b in ov[:,:2]])
print("overlap exact-duplicate triangles", same.sum(), "of", len(ov))
nrm=lambda t: (lambda n:n/np.linalg.norm(n,axis=1)[:,None])(np.cross(co[tri[t]][:,1]-co[tri[t]][:,0],co[tri[t]][:,2]-co[tri[t]][:,0])+1e-30)
dots=(nrm(ov[:,0])*nrm(ov[:,1])).sum(1)
print("overlap normals same-facing", (dots>0.9).sum(), "opposite", (dots<-0.9).sum())
# ambiguous: sliver stats
am=P[m&(P[:,2]==2)]; ut=np.unique(am[:,:2])
A=np.linalg.norm(np.cross(co[tri[ut]][:,1]-co[tri[ut]][:,0],co[tri[ut]][:,2]-co[tri[ut]][:,0]),axis=1)/2
E=np.max(np.linalg.norm(co[tri[ut]]-np.roll(co[tri[ut]],1,1),axis=2),1)
print("ambig tris", len(ut), "area median %.2e p90 %.2e  longest edge median %.2f mm" % (np.median(A),np.percentile(A,90),np.median(E)))
# how many ambiguous-only triangles are hubs (many pairs each)?
cnt=np.bincount(am[:,:2].ravel()); print("ambig pairs per tri: max", cnt.max(), "top5", np.sort(cnt)[-5:])
# visibility in R0 by class
idx={t:k for k,t in enumerate(inv)}
for k,n in enumerate(['cross','overlap','ambig']):
    t=np.unique(P[m&(P[:,2]==k)][:,:2]); e=esc[[idx[x] for x in t]]
    print(n, "tris", len(t), "visible(escape>0)", (e>0).sum(), "escape>0.15", (e>0.15).sum())
# crease chain: crossings outside R0, within 3mm of seam band, z 165-178
