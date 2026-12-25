import sys; sys.path.insert(0,"insp"); from common import *
for k in sys.argv[sys.argv.index("--")+1:]:
    o=O[k]; b=bmesh.new(); b.from_mesh(o.data); b.transform(o.matrix_world); seen=set(); sh=[]
    for v in b.verts:
        if v in seen: continue
        q=[v]; g=[v]; seen.add(v)
        while q:
            for e in q.pop().link_edges:
                for y in e.verts:
                    if y not in seen: seen.add(y); q.append(y); g.append(y)
        c=np.array([x.co for x in g]); sh.append((len(g),c.min(0).round(1).tolist(),c.max(0).round(1).tolist()))
    sh.sort(key=lambda x:-x[0]); c=np.array([v.co for v in b.verts]); nm=sum(not e.is_manifold for e in b.edges)
    # pinched / inconsistent
    inc=sum(1 for e in b.edges if e.is_manifold and not e.is_contiguous)
    print("[",k,"faces",len(b.faces),"nonmanifold",nm,"flipped",inc,"vol",round(b.calc_volume(signed=True),1),"box",c.min(0).round(1).tolist(),c.max(0).round(1).tolist(),"shells",len(sh)); [print("[     shell",x) for x in sh[:6] if len(sh)>1]
    if len(b.faces)<9e5:
        bmesh.ops.triangulate(b,faces=b.faces); b.faces.ensure_lookup_table(); T=BVHTree.FromBMesh(b,epsilon=0.); D=0;n=0;P=[]
        for x,y in T.overlap(T):
            if x<y and not set(b.faces[x].verts)&set(b.faces[y].verts):
                n+=1; F,G=b.faces[x],b.faces[y]; f=lambda A,B:min(max((v.co-A.calc_center_median()).dot(A.normal) for v in B.verts),-min((v.co-A.calc_center_median()).dot(A.normal) for v in B.verts)); d=min(f(F,G),f(G,F))
                if d>.02: P.append((round(d,3),[round(z,1) for z in F.calc_center_median()]))
        P.sort(reverse=True); print("[     self-int pairs",n,"deeper than .02mm:",len(P),P[:5])
    b.free()
