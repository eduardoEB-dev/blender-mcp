import bpy, bmesh, numpy as np, sys, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a=sys.argv[sys.argv.index('--')+1:]; S,pk,RAD=a[0],a[1],float(a[2])
d=np.load(S+'/ear_work.npz'); V,F,ns=d['V'],d['F'],int(d['nskin'])
P=np.array(json.load(open(S+'/'+pk)))-[40,0,0]; C=Vector(P.mean(0)) if len(a)<4 else Vector([float(x) for x in a[3].split(',')])
bm=bmesh.new(); vv=[bm.verts.new(p) for p in V]
for t in F: bm.faces.new([vv[i] for i in t])
bm.faces.ensure_lookup_table(); lay=bm.faces.layers.int.new('skin')
for i,f in enumerate(bm.faces): f[lay]=1 if i<ns else 0
kill=[f for f in bm.faces if (f.calc_center_median()-C).length<RAD]
print('kill',len(kill),'skin among',sum(f[lay] for f in kill))
bmesh.ops.delete(bm,geom=kill,context='FACES_ONLY')
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
bmesh.ops.delete(bm,geom=[e for e in bm.edges if not e.link_faces],context='EDGES')
for it in range(20):
    pinch=[v for v in bm.verts if sum(1 for e in v.link_edges if e.is_boundary)>2]
    ears=[f for f in bm.faces if sum(1 for e in f.edges if e.is_boundary)>=2]
    if not pinch and not ears: break
    kf=set(ears)
    for v in pinch: kf|=set(v.link_faces)
    bmesh.ops.delete(bm,geom=list(kf),context='FACES_ONLY')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bmesh.ops.delete(bm,geom=[e for e in bm.edges if not e.link_faces],context='EDGES')
bd=[e for e in bm.edges if e.is_boundary]; print('hole edges',len(bd),'loops-ish')
r=bmesh.ops.holes_fill(bm,edges=bd,sides=0); print('filled faces',len(r['faces']))
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
for f in bm.faces:
    if f[lay] is None: f[lay]=0
# subdivide new long edges inside the patch
for it in range(4):
    ed=[e for e in bm.edges if e.calc_length()>0.6 and ((e.verts[0].co+e.verts[1].co)/2-C).length<RAD+0.5 and not e.is_boundary]
    if not ed: break
    bmesh.ops.subdivide_edges(bm,edges=ed,cuts=1,use_grid_fill=False); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
for it in range(3):
    groups={}
    for f in bm.faces: groups.setdefault(tuple(sorted(v.index for v in f.verts)),[]).append(f)
    bm.verts.index_update()
    groups={}
    for f in bm.faces: groups.setdefault(tuple(sorted(v.index for v in f.verts)),[]).append(f)
    dup=[f for k,fs in groups.items() if len(fs)>1 for f in fs]
    nm=[e for e in bm.edges if len(e.link_faces)>2]
    dup+= [f for e in nm for f in e.link_faces]
    if not dup: break
    bmesh.ops.delete(bm,geom=list(set(dup)),context='FACES_ONLY')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bmesh.ops.delete(bm,geom=[e for e in bm.edges if not e.link_faces],context='EDGES')
    bd=[e for e in bm.edges if e.is_boundary]; bmesh.ops.holes_fill(bm,edges=bd,sides=0); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    for f in bm.faces:
        if f[lay] is None: f[lay]=0
bad=sum(1 for e in bm.edges if not e.is_manifold)
for e in bm.edges:
    if not e.is_manifold: print('BE',len(e.link_faces),round(e.calc_length(),3),[round(x,2) for x in e.verts[0].co])
print('filled ok?',len([f for f in bm.faces]))
bm.verts.index_update(); bm.faces.ensure_lookup_table()
sk=[f for f in bm.faces if f[lay]==1]; ot=[f for f in bm.faces if f[lay]!=1]
Vn=np.array([v.co[:] for v in bm.verts]); Fn=np.array([[v.index for v in f.verts] for f in sk+ot])
t=BVHTree.FromPolygons(Vn.tolist(),Fn.tolist()); pr=[1 for i,j in t.overlap(t) if i<j and not set(Fn[i])&set(Fn[j])]
print('holefix: verts',len(Vn),'bad',bad,'self',len(pr))
np.savez(S+'/ear_hole.npz',V=Vn,F=Fn,nskin=len(sk))
