# Step 3 of knight_arm_r_smooth (blender -b -P file -- <dir>): cape = orig U cape_fill - (cape_cut & wedge), largest island kept. Out orig_new.npz.
import bpy, bmesh, sys, numpy as np
SP = sys.argv[sys.argv.index('--') + 1] + '/'; sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
def load(f, name):
    d = np.load(SP + f); m = bpy.data.meshes.new(name); m.from_pydata(d['V'].tolist(), [], d['T'].tolist()); m.update()
    bm = bmesh.new(); bm.from_mesh(m); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(m); bm.free()
    o = bpy.data.objects.new(name, m); sc.collection.objects.link(o); return o
def bo(o_, op, cu):
    m = o_.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = cu; m.solver = 'MANIFOLD'
    bpy.context.view_layer.update(); e = o_.evaluated_get(bpy.context.evaluated_depsgraph_get()); me_ = bpy.data.meshes.new_from_object(e)
    o_.modifiers.remove(m); o_.data = me_; return len(me_.polygons)
def isl(o, label):
    bm = bmesh.new(); bm.from_mesh(o.data); seen = set(); gr = []
    for s in bm.verts:
        if s in seen: continue
        q = [s]; seen.add(s); g = [s]
        while q:
            a = q.pop()
            for e in a.link_edges:
                x = e.other_vert(a)
                if x not in seen: seen.add(x); q.append(x); g.append(x)
        gr.append(g)
    gr.sort(key=len, reverse=True)
    print(label, [(len(g), [round(sum(v.co[i] for v in g) / len(g), 1) for i in range(3)]) for g in gr[:5]])
    bmesh.ops.delete(bm, geom=[v for g in gr[1:] for v in g], context='VERTS')
    bad = sum(len(e.link_faces) != 2 for e in bm.edges); m = bpy.data.meshes.new(o.name); bm.to_mesh(m); bm.free(); o.data = m; return bad
O = load('orig.npz', 'O'); F = load('cape_fill.npz', 'F'); C = load('cape_cut.npz', 'C'); W = load('wedge.npz', 'W')
print('fill', isl(F, 'F')) if False else None
print('C&W', bo(C, 'INTERSECT', W)); print('O|F', bo(O, 'UNION', F)); print('O-C', bo(O, 'DIFFERENCE', C))
bad = isl(O, 'O'); print('orig verts', len(O.data.vertices), 'bad', bad)
m = O.data; m.calc_loop_triangles(); T = np.zeros(len(m.loop_triangles) * 3, int); m.loop_triangles.foreach_get('vertices', T)
V = np.zeros(len(m.vertices) * 3); m.vertices.foreach_get('co', V); np.savez(SP + 'orig_new.npz', V=V.reshape(-1, 3), T=T.reshape(-1, 3))
