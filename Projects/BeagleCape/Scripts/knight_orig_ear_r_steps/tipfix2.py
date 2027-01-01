import bpy, bmesh, numpy as np, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=sys.argv[sys.argv.index('--')+1]; RAD=float(sys.argv[sys.argv.index('--')+2])
d=np.load(S+'/ear_final.npz'); V,F=d['V'],d['F']; nskin=int(d['nskin'])
f=np.load(S+'/frame.npz'); c,a,b,n=f['c'],f['a'],f['b'],f['n']
CEN=[c+x*a+y*b+z*n for x,y,z in [(4.0,-19.7,0.5),(2.8,17.1,-1.2)]]
bm=bmesh.new(); vv=[bm.verts.new(p) for p in V]
for t in F: bm.faces.new([vv[i] for i in t])
bm.faces.ensure_lookup_table()
kill=[bm.faces[i] for i in range(nskin,len(F)) if min((bm.faces[i].calc_center_median()-Vector(t_)).length for t_ in CEN)<RAD]
print('removed faces',len(kill))
bmesh.ops.delete(bm,geom=kill,context='FACES_ONLY')
bm.verts.ensure_lookup_table()
loose=[v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm,geom=loose,context='VERTS')
bd=[e for e in bm.edges if e.is_boundary]; print('hole boundary edges',len(bd))
r=bmesh.ops.holes_fill(bm,edges=bd,sides=0)
nf=r['faces']; tr=bmesh.ops.triangulate(bm,faces=nf,quad_method='BEAUTY',ngon_method='BEAUTY')
print('fill tris',len(tr['faces']))
bmesh.ops.delete(bm,geom=[e for e in bm.edges if not e.link_faces],context='EDGES')
bmesh.ops.triangulate(bm,faces=bm.faces[:])
bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
bad=sum(1 for e in bm.edges if not e.is_manifold)
for e in bm.edges:
    if not e.is_manifold: print('BAD',len(e.link_faces),[round(x,3) for x in e.verts[0].co],round(e.calc_length(),4))
Vn=np.array([v.co[:] for v in bm.verts]); bm.faces.ensure_lookup_table(); Fn=np.array([[v.index for v in fc.verts] for fc in bm.faces])
t=BVHTree.FromPolygons(Vn.tolist(),Fn.tolist()); pr=[(i,j) for i,j in t.overlap(t) if i<j and not set(Fn[i])&set(Fn[j])]
print('bad edges',bad,'self pairs',len(pr))
np.savez(S+'/ear_fixed.npz',V=Vn,F=Fn,nskin=nskin)
