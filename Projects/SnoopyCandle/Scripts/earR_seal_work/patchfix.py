# In memory on _TMP_TRY_R1L: local repair of raw-boolean defects near the right ear: delete faces touching nonmanifold/open edges
# (+RING rings), drop loose verts, fill holes, triangulate -> _TMP_TRY_R1F. NEVER saves.
import bpy, bmesh
RING = int(globals().get('RING', 1))
me = bpy.data.meshes['_TMP_TRY_R1L']; bm = bmesh.new(); bm.from_mesh(me); sl = bm.faces.layers.int['src']
bad = [e for e in bm.edges if not e.is_manifold]
fs = set(f for e in bad for f in e.link_faces)
for r in range(RING): fs |= set(g for f in list(fs) for v in f.verts for g in v.link_faces)
print('bad edges %d -> deleting %d faces' % (len(bad), len(fs)))
bmesh.ops.delete(bm, geom=list(fs), context='FACES_ONLY')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context='EDGES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
for it in range(10):
    nmx = [e for e in bm.edges if not e.is_manifold and not e.is_boundary]
    bowv = [v for v in bm.verts if v.link_faces and not v.is_manifold and not any(e.is_boundary for e in v.link_edges) is False and len(set(e for e in v.link_edges if e.is_boundary)) > 2]
    if not nmx and not bowv: break
    fs2 = set(f for e in nmx for f in e.link_faces) | set(f for v in bowv for f in v.link_faces)
    fs2 |= set(g for f in list(fs2) for v in f.verts for g in v.link_faces)
    bmesh.ops.delete(bm, geom=list(fs2), context='FACES_ONLY'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    print('  extra delete round %d: %d faces (nm edges %d, bowtie verts %d)' % (it, len(fs2), len(nmx), len(bowv)))
comps = []; seen = set()
for v in bm.verts:
    if v in seen: continue
    st = [v]; seen.add(v); c = [v]
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if y not in seen: seen.add(y); st.append(y); c.append(y)
    comps.append(c)
comps.sort(key=len, reverse=True); small = [v for c in comps[1:] for v in c]
print('components after delete %d; dropping %d verts in small pieces %s' % (len(comps), len(small), [len(c) for c in comps[1:6]]))
bmesh.ops.delete(bm, geom=small, context='VERTS')
bnd = [e for e in bm.edges if e.is_boundary]
bv = {}
for e in bnd:
    for v in e.verts: bv[v] = bv.get(v, 0) + 1
print('boundary verts with >2 boundary edges (figure-8 pinches): %d' % sum(1 for k in bv.values() if k > 2))
print('boundary edges after delete %d, nonmanifold edges %d' % (len(bnd), sum(1 for e in bm.edges if not e.is_manifold and not e.is_boundary)))
r = bmesh.ops.holes_fill(bm, edges=bnd, sides=0)
for f in r['faces']: f[sl] = 1
for f in r['faces']: print('  hole ngon sides %d area %.3f centre %s' % (len(f.verts), f.calc_area(), tuple(round(x, 2) for x in f.calc_center_median())))
t = bmesh.ops.poke(bm, faces=[f for f in r['faces'] if len(f.verts) > 3])
for f in t['faces']: f[sl] = 1
for it in range(30):   # relax poke centres (uniform Laplacian over their ring)
    for v in t['verts']: v.co = sum((e.other_vert(v).co for e in v.link_edges), v.co * 0) / len(v.link_edges)
nm = sum(1 for e in bm.edges if not e.is_manifold); op = sum(1 for e in bm.edges if e.is_boundary); wd = sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous)
print('filled %d holes; now nonmanifold %d open %d winding %d' % (len(r['faces']), nm, op, wd))
if wd:
    bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f[sl] == 1])
    print('after recalc normals on trial faces: winding %d' % sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous))
out = bpy.data.meshes.get('_TMP_TRY_R1F')
if out: bpy.data.meshes.remove(out)
out = bpy.data.meshes.new('_TMP_TRY_R1F'); bm.to_mesh(out)
nc = 0; seen = set()
for v in bm.verts:
    if v in seen: continue
    nc += 1; st = [v]; seen.add(v)
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if y not in seen: seen.add(y); st.append(y)
print('_TMP_TRY_R1F v %d f %d shells %d vol %.1f' % (len(out.vertices), len(out.polygons), nc, bm.calc_volume(signed=True)))
bm.free()
