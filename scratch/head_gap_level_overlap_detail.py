exec(open('G:/Blender/blender-mcp/scratch/head_gap_level_verify.py').read().split('for n in names[:2]:')[0])
old=build(names[0])
pv,pf,ptree=build(names[1])
def line_hits(seg,tri):
    norms=np.cross(tri[1]-tri[0],tri[2]-tri[0])
    size=np.linalg.norm(norms)
    if size<1e-12: return []
    norms/=size
    hits=[]
    for a,b in zip(seg,np.roll(seg,-1,axis=0)):
        f,g=(a-tri[0])@norms,(b-tri[0])@norms
        if f*g>0 or abs(f-g)<1e-9: continue
        p=a+(b-a)*f/(f-g)
        if all(np.cross(v-u,p-u)@norms>=-1e-6 for u,v in zip(tri,np.roll(tri,-1,axis=0))):
            hits.append(p)
    return hits
for name in [names[2],names[3]]:
    v,f,tree=build(name)
    if tree is None: continue
    hits=[]
    for i,j in ptree.overlap(tree):
        a,b=pv[pf[i]],v[f[j]]
        for loc in line_hits(a,b)+line_hits(b,a):
            dist=old[2].find_nearest(loc)[3]
            if dist is not None:
                hits.append((dist,loc))
    hits.sort(key=lambda d:d[0],reverse=True)
    print(name,'intersections off original by >0.005',sum(a>.005 for a,_ in hits),'of',len(hits))
    for d,c in hits[:5]: print(round(d,6),np.round(c,4))
# Count self overlaps local to the head, excluding shared vertices and coordinates.
for n in names[:2]:
    p,f,t=build(n)
    hits=[]
    for i,j in t.overlap(t):
        if i>=j or (f[i,:,None]==f[j,None,:]).any(): continue
        if np.any(np.linalg.norm(p[f[i],None,:]-p[f[j]][None,:,:],axis=-1)<.00008): continue
        hits.append((i,j))
    print(n,'local nonadjacent triangle hits',len(hits))

    if hits:
        centers=p[f[np.array(hits)]].mean((1,2))
        print('range',centers.min(0),centers.max(0))
        for a in centers[:22]: print(a.round(5))
