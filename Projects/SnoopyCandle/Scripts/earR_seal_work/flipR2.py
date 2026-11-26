# In memory: _TMP_TRY_R2C -> _TMP_TRY_R2D: edge flips only (no vertex moves) on trial faces, edges with dihedral < 0.5 deg. NEVER saves.
import bpy, bmesh, math
bm = bmesh.new(); bm.from_mesh(bpy.data.meshes['_TMP_TRY_R2C']); sl = bm.faces.layers.int['src']
def minang(f):
    vs = [v.co for v in f.verts]; return min(math.degrees((vs[(k + 1) % 3] - vs[k]).angle(vs[k - 1] - vs[k], 0)) for k in range(3))
for it in range(3):
    bad = [f for f in bm.faces if f[sl] == 1 and minang(f) < 1.0]
    eds = set(e for f in bad for e in f.edges if len(e.link_faces) == 2 and all(g[sl] == 1 for g in e.link_faces) and math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0)) < 0.5)
    if not eds: break
    r = bmesh.ops.beautify_fill(bm, faces=list(set(g for e in eds for g in e.link_faces)), edges=list(eds))
    for f in r['geom']:
        if isinstance(f, bmesh.types.BMFace): f[sl] = 1
    print('iter %d: slivers<1deg %d, candidate edges %d, new faces %d' % (it, len(bad), len(eds), sum(isinstance(x, bmesh.types.BMFace) for x in r['geom'])))
print('trial slivers <1 deg after: %d, <0.1 deg: %d' % (sum(1 for f in bm.faces if f[sl] == 1 and minang(f) < 1), sum(1 for f in bm.faces if f[sl] == 1 and minang(f) < 0.1)))
out = bpy.data.meshes.get('_TMP_TRY_R2D')
if out: bpy.data.meshes.remove(out)
out = bpy.data.meshes.new('_TMP_TRY_R2D'); bm.to_mesh(out)
print('v8D f %d nonmanifold %d open %d winding %d vol %.1f' % (len(out.polygons), sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary), sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous), bm.calc_volume(signed=True)))
bm.free(); out.polygons.foreach_set('use_smooth', [False] * len(out.polygons))
