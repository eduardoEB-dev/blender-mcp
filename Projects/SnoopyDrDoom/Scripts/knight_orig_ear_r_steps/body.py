import bpy, bmesh, numpy as np, sys
from mathutils.bvhtree import BVHTree
S=sys.argv[sys.argv.index('--')+1]
d=np.load(S+'/orig.npz'); VO,FO=d['V'],d['F']; ear=np.load(S+'/ear_faces.npy')
e=np.load(S+'/ear_fixed.npz'); VE,FE,nskin=e['V'],e['F'],int(e['nskin'])
# verify first nskin ear faces == original skin faces (by coords)
from mathutils.kdtree import KDTree
kd=KDTree(len(VO))
for i,p in enumerate(VO): kd.insert(p,i)
kd.balance(); match=np.full(len(VE),-1)
for i,p in enumerate(VE):
    co,j,dd=kd.find(p)
    if dd<2e-4: match[i]=j
print('ear verts matched to original',(match>=0).sum(),'of',len(VE))
inner=FE[nskin:]
skinchk=match[FE[:nskin]]
assert (skinchk>=0).all()
assert set(map(lambda t: tuple(sorted(t)),skinchk))==set(map(lambda t: tuple(sorted(t)),FO[ear])), 'skin mismatch'
newv=[]; emap=np.empty(len(VE),int)
for i,p in enumerate(VE):
    j=match[i]
    if j<0: j=len(VO)+len(newv); newv.append(p)
    emap[i]=j
VB=np.r_[VO,np.array(newv)]
VE=VE.copy(); VE[match>=0]=VO[match[match>=0]]
keep=np.ones(len(FO),bool); keep[ear]=False
FB0=FO[keep]; FI=emap[inner][:,::-1]
ks=set(map(lambda t: tuple(sorted(t)),FB0)); dupI=np.array([tuple(sorted(t)) in ks for t in FI])
dset=set(tuple(sorted(t)) for t in FI[dupI])
print('cancel pairs',dupI.sum(),'at',[np.round(VB[t].mean(0),2).tolist() for t in FI[dupI]])
FB=np.r_[FB0[[tuple(sorted(t)) not in dset for t in FB0]],FI[~dupI]]
bm=bmesh.new(); vv=[bm.verts.new(p) for p in VB]; bm.verts.ensure_lookup_table()
dup=0
for t in FB:
    try: bm.faces.new([vv[i] for i in t])
    except ValueError: dup+=1
loose=[v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm,geom=loose,context='VERTS')
bad=sum(1 for x in bm.edges if not x.is_manifold)
# islands
bm.faces.ensure_lookup_table(); seen=set(); isl=[]
for f0 in bm.faces:
    if f0.index in seen: continue
    st=[f0]; seen.add(f0.index); k=0
    while st:
        x=st.pop(); k+=1
        for ed in x.edges:
            for y in ed.link_faces:
                if y.index not in seen: seen.add(y.index); st.append(y)
    isl.append(k)
print('body verts',len(bm.verts),'faces',len(bm.faces),'dup',dup,'bad',bad,'islands',sorted(isl)[::-1][:5])
bm.verts.index_update(); bm.faces.ensure_lookup_table()
V2=np.array([v.co[:] for v in bm.verts]); F2=np.array([[v.index for v in f.verts] for f in bm.faces])
# self-intersection near ear
f=np.load(S+'/frame.npz'); c=f['c']; near=np.linalg.norm(V2[F2].mean(1)-c,axis=1)<35
sub=F2[near]; t=BVHTree.FromPolygons(V2.tolist(),sub.tolist()); pr=[(i,j) for i,j in t.overlap(t) if i<j and not set(sub[i])&set(sub[j])]
print('body self pairs near ear',len(pr),[np.round(V2[sub[i]].mean(0),2).tolist() for i,j in pr])
for x in bm.edges:
    if not x.is_manifold: print('BADE',len(x.link_faces),np.round(x.verts[0].co[:],2))
# orientation check: signed volume
vol=np.einsum('ij,ij->i',V2[F2[:,0]],np.cross(V2[F2[:,1]],V2[F2[:,2]])).sum()/6
vo=np.einsum('ij,ij->i',VO[FO[:,0]],np.cross(VO[FO[:,1]],VO[FO[:,2]])).sum()/6
ve=np.einsum('ij,ij->i',VE[FE[:,0]],np.cross(VE[FE[:,1]],VE[FE[:,2]])).sum()/6
print('volumes: original %.1f body %.1f ear %.1f sum %.1f'%(vo,vol,ve,vol+ve))
np.savez(S+'/body_final.npz',V=V2,F=F2)
