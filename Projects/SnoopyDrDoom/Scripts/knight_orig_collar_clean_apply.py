# Apply clean collar redo (see knight_orig_collar_clean.py). BODY2 npz = body after neck-wall restore (offline neckfix: head-side
# neck faces replaced by pristine, so no seam ring left from stub union). _CK = collar from knight_orig_collar_clean.py.
# Flat cutter strips merged (dissolve_limit 0.1 deg) inside collar zone only. Globals: APPLY, NV0, NC0, BODY2.
import bpy, bmesh, math, numpy as np
assert bpy.data.filepath.lower().endswith('doomsnoopy.blend'), bpy.data.filepath
assert bpy.context.mode == 'OBJECT', bpy.context.mode
O = bpy.data.objects['Original_DogKnight']; K = bpy.data.objects['Clean_Collar']; CK = bpy.data.objects['_CK']
assert len(O.data.vertices) == NV0 and len(K.data.vertices) == NC0, (len(O.data.vertices), len(K.data.vertices))
Mw = O.matrix_world; Mi = Mw.inverted(); cx, cy = 201.95, 4.98
def stats(me):
    bm = bmesh.new(); bm.from_mesh(me); bad = sum(1 for e in bm.edges if len(e.link_faces) != 2)
    nmv = sum(1 for v in bm.verts if not v.is_manifold)
    seen = set(); isl = []
    for f in bm.faces:
        if f in seen: continue
        st = [f]; seen.add(f); k = 0
        while st:
            x = st.pop(); k += 1
            for e in x.edges:
                for g in e.link_faces:
                    if g not in seen: seen.add(g); st.append(g)
        isl.append(k)
    bm.free(); return bad, nmv, sorted(isl, reverse=True)[:4]
def merge_flat(me, M):
    bm = bmesh.new(); bm.from_mesh(me)
    def inz(v):
        w = M @ v.co; return math.hypot(w.x - cx, w.y - cy) < 11.3 and 85 < w.z < 99.6
    vs = [v for v in bm.verts if inz(v)]; es = [e for e in bm.edges if inz(e.verts[0]) and inz(e.verts[1])]
    n0 = len(bm.faces); bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.1), verts=vs, edges=es)
    n1 = len(bm.faces); bm.to_mesh(me); bm.free(); me.update(); return n0, n1
# body from npz
d = np.load(BODY2); V = d['V']; Lf = d['L']; T = d['T']; W = np.array(Mi); Vl = V @ W[:3, :3].T + W[:3, 3]
st = np.concatenate([[0], np.cumsum(T)[:-1]])
mb = bpy.data.meshes.new('_CB2'); mb.from_pydata(Vl.tolist(), [], [Lf[s:s + t].tolist() for s, t in zip(st, T)]); mb.update()
print('body raw', len(mb.vertices), stats(mb))
print('body merge faces', merge_flat(mb, Mw), stats(mb))
mk = CK.data.copy(); print('collar merge faces', merge_flat(mk, CK.matrix_world), stats(mk), len(mk.vertices))
sb, sk = stats(mb), stats(mk)
if APPLY:
    assert sb[:2] == (0, 0) and len(sb[2]) == 1 and sk[:2] == (0, 0) and len(sk[2]) == 1, (sb, sk)
    assert len(O.data.vertices) == NV0 and len(K.data.vertices) == NC0
    oldO, oldK = O.data, K.data
    O.data = mb; K.data = mk; assert O.data == mb and K.data == mk
    K.matrix_world = CK.matrix_world
    bpy.data.meshes.remove(oldO); bpy.data.meshes.remove(oldK)
    mb.name = 'Original_DogKnight'; mk.name = 'Clean_Collar'
    for n in ('_CK', '_CB', '_ONew', '_St', '_CB2'):
        o = bpy.data.objects.get(n)
        if o: m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
    bpy.ops.wm.save_mainfile()
    print('saved', len(bpy.data.objects['Original_DogKnight'].data.vertices), len(bpy.data.objects['Clean_Collar'].data.vertices),
          stats(bpy.data.objects['Original_DogKnight'].data), stats(bpy.data.objects['Clean_Collar'].data), 'dirty', bpy.data.is_dirty)
else:
    bpy.data.meshes.remove(mb); bpy.data.meshes.remove(mk)
