import bpy,bmesh,numpy as np,collections
P=np.array(PP)
o=bpy.data.objects['TMP_HoodShell_Wave'];assert o.mode=='OBJECT';bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table()
V=np.array([v.co for v in bm.verts]);c=P.mean(0)
pk=[int(np.argmin(np.linalg.norm(V-p,axis=1))) for p in P]
print('pick dist max',max(np.linalg.norm(V[i]-p) for i,p in zip(pk,P)))
print('pick boundary',collections.Counter(sum(e.is_boundary for e in bm.verts[i].link_edges) for i in pk))
be=[e for e in bm.edges if not e.is_manifold and np.linalg.norm(V[e.verts[0].index]-c)<20]
adj=collections.defaultdict(list)
for e in be:
    for v in e.verts:adj[v].append(e)
seen=set()
for e in be:
    if e in seen:continue
    st=[e];comp=[]
    while st:
        x=st.pop()
        if x in seen:continue
        seen.add(x);comp.append(x);st+=[y for v in x.verts for y in adj[v]]
    vs={v.index for x in comp for v in x.verts};W=V[list(vs)]
    ends=[v for v in vs if len(adj[bm.verts[v]])==1]
    print(len(comp),'ends',len(ends),[V[i].round(1).tolist() for i in ends],'nf',dict(collections.Counter(len(x.link_faces) for x in comp)),'picks',sum(i in vs for i in pk),W.min(0).round(1).tolist(),W.max(0).round(1).tolist())
np.savez(r'G:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/knight_hood_wave/h5_pk.npz',pk=pk)
