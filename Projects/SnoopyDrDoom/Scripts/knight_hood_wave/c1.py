import bpy,bmesh,numpy as np
from mathutils.kdtree import KDTree
B=r'G:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/knight_hood_wave/'
R=1.5
src=bpy.data.objects['TMP_HoodShell_Wave'];assert src.mode=='OBJECT' and len(src.data.vertices)==294260
dele=np.load(B+'dele.npy');seeds=np.load(B+'seeds.npy');ring=set(np.load(B+'ringv.npy').tolist())
bm=bmesh.new();bm.from_mesh(src.data);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
assert len(bm.faces)==len(dele)
SP=[bm.verts[i].co.copy() for i in seeds]
kd=KDTree(len(SP))
for i,p in enumerate(SP):kd.insert(p,i)
kd.balance()
# don't delete faces touching ring (collar inner gap) verts
rv=[bm.verts[i] for i in ring]
df=[f for f,x in zip(bm.faces,dele) if x and not any(v.index in ring for v in f.verts)]
bmesh.ops.delete(bm,geom=df,context='FACES_ONLY')
def near(v):return kd.find(v.co)[2]<R+3
for it in range(6):
    bad=[f for f in bm.faces if sum(e.is_boundary for e in f.edges)>=2 and all(near(v) for v in f.verts) and not any(v.index in ring for v in f.verts)]
    if not bad:break
    bmesh.ops.delete(bm,geom=bad,context='FACES_ONLY')
loose=[v for v in bm.verts if not v.link_faces and near(v)]
bmesh.ops.delete(bm,geom=loose,context='VERTS')
be=[e for e in bm.edges if e.is_boundary and near(e.verts[0]) and near(e.verts[1])]
# components
import collections
adj=collections.defaultdict(list)
for e in be:
    a,b=e.verts;adj[a].append(e);adj[b].append(e)
seen=set();comps=[]
for e in be:
    if e in seen:continue
    st=[e];c=[]
    while st:
        x=st.pop()
        if x in seen:continue
        seen.add(x);c.append(x)
        for v in x.verts: st+=adj[v]
    comps.append(c)
for c in comps:
    vs={v for e in c for v in e.verts};deg=[len(adj[v]) for v in vs]
    print('loop edges',len(c),'deg!=2',sum(d!=2 for d in deg),'ringverts',sum(v.index in ring for v in vs),[round(x,1) for x in list(vs)[0].co])
import json
json.dump([[[list(v.co) for v in e.verts] for e in c] for c in comps],open(B+'comps.json','w'))
newf=[]
for c in comps:
    vs={v for e in c for v in e.verts}
    ends=[v for v in vs if len([e for e in adj[v] if e in c])==1]
    if len(ends)==1 or len(ends)>2:
        cs=set(c)
        while True:
            dg=collections.Counter(v for e in cs for v in e.verts)
            rm={e for e in cs if dg[e.verts[0]]==1 or dg[e.verts[1]]==1}
            if not rm:break
            cs-=rm
        print('pruned',len(c),'->',len(cs));c=list(cs);vs={v for e in c for v in e.verts};ends=[]
    if ends:
        if len(ends)!=2: print('skip comp',len(c),len(ends));continue
        dd=(ends[0].co-ends[1].co).length;print('open comp',len(c),'end gap',round(dd,2))
        if dd>4: continue
        c=c+[bm.edges.new(ends)]
    r=bmesh.ops.holes_fill(bm,edges=c,sides=10000);fs=r['faces']
    if not fs: print('fill failed',len(c));continue
    t=bmesh.ops.triangulate(bm,faces=fs,quad_method='BEAUTY',ngon_method='BEAUTY');newf+=t['faces']
print('new faces',len(newf))
for it in range(4):
    newf=[f for f in newf if f.is_valid]
    es={e for f in newf for e in f.edges if not e.is_boundary and e.calc_length()>0.8 and all(g in newf for g in e.link_faces)}
    if not es:break
    r=bmesh.ops.subdivide_edges(bm,edges=list(es),cuts=1,use_grid_fill=False)
    nf=set(newf)|{f for g in r['geom'] if isinstance(g,bmesh.types.BMFace) for f in [g]}
    nf|={f for v in r['geom_inner'] if isinstance(v,bmesh.types.BMVert) for f in v.link_faces}
    t=bmesh.ops.triangulate(bm,faces=[f for f in nf if f.is_valid],quad_method='BEAUTY',ngon_method='BEAUTY')
    newf=[f for f in nf if f.is_valid]+t['faces']
    newf=list({f for f in newf if f.is_valid})
    bmesh.ops.beautify_fill(bm,faces=newf,edges=list({e for f in newf for e in f.edges if not e.is_boundary}))
    newf=list({f for f in bm.faces if f.tag})  if False else [f for f in newf if f.is_valid]
for f in bm.faces: f.select=False
for f in newf:
    if f.is_valid: f.select=True
nb=sum(e.is_boundary for e in bm.edges);print('open edges total',nb,'new faces',len([f for f in newf if f.is_valid]))
if True:
    o=bpy.data.objects.get('TMP_W2')
    if o: bpy.data.objects.remove(o)
    me=bpy.data.meshes.new('TMP_W2');bm.to_mesh(me);o=bpy.data.objects.new('TMP_W2',me);src.users_collection[0].objects.link(o);o.hide_set(True)
bm.free()
