import bpy,bmesh,numpy as np,collections
P=np.array([[419.2587,23.6919,96.0024],[422.4674,22.0966,96.4836],[421.7359,23.5838,96.5345],[426.6898,17.8878,96.8299],[427.2294,20.4622,97.2724]])
o=bpy.data.objects['TMP_HoodShell_Wave'];bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table()
V=np.array([v.co for v in bm.verts]);c=P.mean(0)
pk=[int(np.argmin(np.linalg.norm(V-p,axis=1))) for p in P]
out=[('pick verts',pk,[ (sum(e.is_boundary for e in bm.verts[i].link_edges), len(bm.verts[i].link_faces)) for i in pk])]
be=[e for e in bm.edges if not e.is_manifold and np.linalg.norm(V[e.verts[0].index]-c)<25]
adj=collections.defaultdict(list)
for e in be:
    for v in e.verts: adj[v].append(e)
seen=set()
for e in be:
    if e in seen: continue
    st=[e];comp=[]
    while st:
        x=st.pop()
        if x in seen: continue
        seen.add(x);comp.append(x)
        for v in x.verts: st+=adj[v]
    vs={v.index for x in comp for v in x.verts}
    ends=sum(1 for v in vs if len(adj[bm.verts[v]])==1)
    nf=collections.Counter(len(x.link_faces) for x in comp)
    W=V[list(vs)]
    out.append((len(comp),'ends',ends,dict(nf),'picks',[k for k,i in enumerate(pk) if i in vs],W.min(0).round(1).tolist(),W.max(0).round(1).tolist()))
print(out)
