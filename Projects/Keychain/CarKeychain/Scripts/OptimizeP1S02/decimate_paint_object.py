# blender -b -P decim_obj.py -- <in object_N.model> <out object_N.model> <ratio>
# Decimates a Bambu object model, keeping per-triangle paint_color regions exact:
# faces touching a color boundary vertex are left untouched.
import sys, re, bpy, bmesh, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
src, dst, ratio = a[0], a[1], float(a[2])
txt = open(src, encoding='utf-8').read()
head = txt[:txt.index('<vertices>')]
tail = txt[txt.index('</triangles>') + len('</triangles>'):]
V = np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', txt), dtype=np.float64)
tri_re = re.compile(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"(?: paint_color="([0-9A-F]+)")?\s*/>')
T, P = [], []
for m in tri_re.finditer(txt):
    T.append((int(m[1]), int(m[2]), int(m[3]))); P.append(m[4] or '')
T = np.array(T, dtype=np.int64)
codes = sorted(set(P)); cid = {c: i for i, c in enumerate(codes)}
pidx = np.array([cid[p] for p in P], dtype=np.int64)
print('in', len(V), 'verts', len(T), 'tris', 'paint codes', codes)

me = bpy.data.meshes.new('m')
me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel())
me.loops.add(len(T) * 3); me.loops.foreach_set('vertex_index', T.ravel().astype(np.int32))
me.polygons.add(len(T))
me.polygons.foreach_set('loop_start', np.arange(0, len(T) * 3, 3, dtype=np.int32))
me.polygons.foreach_set('material_index', pidx.astype(np.int32))
me.update(calc_edges=True); me.validate(verbose=False)
for c in codes: me.materials.append(bpy.data.materials.new('p' + c))
ob = bpy.data.objects.new('o', me); bpy.context.scene.collection.objects.link(ob)
bpy.context.view_layer.objects.active = ob; ob.select_set(True)

# boundary verts = verts whose faces have >1 paint code
fv = T.ravel(); fp = np.repeat(pidx, 3)
mn = np.full(len(V), 99); mx = np.full(len(V), -1)
np.minimum.at(mn, fv, fp); np.maximum.at(mx, fv, fp)
bvert = mn != mx
interior = ~bvert[T].any(axis=1)
print('boundary verts', int(bvert.sum()), 'interior faces', int(interior.sum()))

bpy.ops.object.mode_set(mode='EDIT')
bm = bmesh.from_edit_mesh(me)
bm.faces.ensure_lookup_table()
for v in bm.verts: v.select = False
for e in bm.edges: e.select = False
sel = interior if len(bm.faces) == len(T) else None
for f in bm.faces:
    f.select = bool(interior[f.index])
bm.select_flush_mode(); bmesh.update_edit_mesh(me)
nsel = int(interior.sum())
target = ratio * len(T)            # whole-mesh target
keep = len(T) - nsel
r_sel = max(0.02, (target - keep) / nsel)
print('selected ratio', round(r_sel, 4))
bpy.ops.mesh.decimate(ratio=r_sel)
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.quads_convert_to_tris()
bpy.ops.object.mode_set(mode='OBJECT')

n = len(me.vertices); nf = len(me.polygons)
co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
lt = np.empty(nf, np.int32); me.polygons.foreach_get('loop_total', lt); assert (lt == 3).all()
vi = np.empty(nf * 3, np.int32); me.loops.foreach_get('vertex_index', vi); vi = vi.reshape(-1, 3)
mi = np.empty(nf, np.int32); me.polygons.foreach_get('material_index', mi)

# checks: manifold + per-code area
bm = bmesh.new(); bm.from_mesh(me)
nm = sum(1 for e in bm.edges if not e.is_manifold); bm.free()
def areas(C, F, idx):
    x = np.cross(C[F[:, 1]] - C[F[:, 0]], C[F[:, 2]] - C[F[:, 0]]); A = 0.5 * np.linalg.norm(x, axis=1)
    return [round(float(A[idx == k].sum()), 1) for k in range(len(codes))]
print('out', n, 'verts', nf, 'tris', 'non-manifold edges', nm)
print('area per code before', areas(V, T, pidx)); print('area per code after ', areas(co.astype(np.float64), vi, mi))
# max deviation: sample out verts -> nearest in vert (cheap proxy)
from mathutils.bvhtree import BVHTree
bvh = BVHTree.FromPolygons(V.tolist(), T.tolist())
cen = (co[vi[:, 0]] + co[vi[:, 1]] + co[vi[:, 2]]) / 3
pts = np.concatenate([co, cen])
d = np.array([bvh.find_nearest(p)[3] for p in pts]); print('surface dev max', round(float(d.max()), 4), 'p99', round(float(np.percentile(d, 99)), 4), 'p999', round(float(np.percentile(d, 99.9)), 4))

def g(x): return f'{x:.9g}'
out = [head, '<vertices>\n']
out += [f'     <vertex x="{g(p[0])}" y="{g(p[1])}" z="{g(p[2])}"/>\n' for p in co]
out.append('    </vertices>\n    <triangles>\n')
for (a0, a1, a2), k in zip(vi, mi):
    c = codes[k]
    out.append(f'     <triangle v1="{a0}" v2="{a1}" v3="{a2}" paint_color="{c}"/>\n' if c else f'     <triangle v1="{a0}" v2="{a1}" v3="{a2}"/>\n')
out.append('    </triangles>'); out.append(tail)
open(dst, 'w', encoding='utf-8', newline='\n').write(''.join(out))
print('FACES', nf)
