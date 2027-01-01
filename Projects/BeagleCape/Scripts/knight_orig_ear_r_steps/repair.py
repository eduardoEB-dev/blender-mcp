import bpy, bmesh, numpy as np, sys
from mathutils import Vector
S=sys.argv[sys.argv.index('--')+1]; fn=sys.argv[sys.argv.index('--')+2]; out=sys.argv[sys.argv.index('--')+3]
d=np.load(S+'/'+fn); bm=bmesh.new(); vv=[bm.verts.new(p) for p in d['V']]
for t in d['F']:
    try: bm.faces.new([vv[i] for i in t])
    except ValueError: pass
if 'ear' in fn: bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6)
bad=[e for e in bm.edges if not e.is_manifold]; print(fn,'bad before',len(bad))
if bad:
    cen=[(e.verts[0].co+e.verts[1].co)/2 for e in bad]
    kill=set()
    for f in bm.faces:
        cm=f.calc_center_median()
        if any((cm-c_).length<1.2 for c_ in cen): kill.add(f)
    print('bad at',[tuple(round(x,1) for x in c_) for c_ in cen][:12])
    bmesh.ops.delete(bm,geom=list(kill),context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bmesh.ops.delete(bm,geom=[e for e in bm.edges if not e.link_faces],context='EDGES')
    bd=[e for e in bm.edges if e.is_boundary]
    bmesh.ops.holes_fill(bm,edges=bd,sides=0); bmesh.ops.triangulate(bm,faces=bm.faces[:])
bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
print(fn,'bad after',sum(1 for e in bm.edges if not e.is_manifold),'vol',round(bm.calc_volume(signed=True),1))
bm.verts.index_update(); bm.faces.ensure_lookup_table()
np.savez(S+'/'+out,V=np.array([v.co[:] for v in bm.verts]),F=np.array([[v.index for v in f.verts] for f in bm.faces]))
