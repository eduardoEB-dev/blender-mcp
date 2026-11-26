# Live Blender: build EarL seat cutter = seated ear copy (copied matrix_world, translation 220,0,0) UNION slab from original head
# seat faces (h 322.20..322.369 along N) -> flat seat at 322.369 over both pad levels. Hidden helper objects. Ear itself untouched. NEVER saves.
import bpy, bmesh, numpy as np
from mathutils import Vector
N0 = np.array([0.9117, 0.3618, -0.1949]); N0 /= np.linalg.norm(N0); NV = Vector(N0.tolist())
E = bpy.data.objects['V5_PlushEarL']; A = bpy.data.objects['_TMP_Head_V5SmoothEyes_NoseRelief']; coll = bpy.data.objects['_TMP_Head_V5_EarLSealed'].users_collection[0]
h_ear = (len(E.data.vertices), tuple(round(x, 5) for r in E.matrix_world for x in r))
def put(name, me, M):
    o = bpy.data.objects.get(name)
    if o: old = o.data; o.data = me; bpy.data.meshes.remove(old) if old.users == 0 else None
    else: o = bpy.data.objects.new(name, me); coll.objects.link(o)
    me.name = name; o.matrix_world = M; o.display_type = 'WIRE'; return o
M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0))
cut = put('_TMP_CUT_EarL', E.data.copy(), M)
# slab from original seat faces (world coords; object at identity)
seat = [p for p in A.data.polygons if (np.array(p.normal) @ N0) < -0.995 and abs(np.array(p.center) @ N0 - 322.369) < 0.02 and p.center.z > 180 and p.center.x < 430]
bm = bmesh.new(); vmap = {}; vmap2 = {}
H0 = 322.20
for p in seat:
    for i in p.vertices:
        if i not in vmap:
            w = A.matrix_world @ A.data.vertices[i].co; vmap[i] = bm.verts.new(w)
            vmap2[i] = bm.verts.new(w - NV * ((np.array(w) @ N0) - H0))
for p in seat:
    bm.faces.new([vmap[i] for i in reversed(p.vertices)])      # top, outward +N
    bm.faces.new([vmap2[i] for i in p.vertices])               # bottom, outward -N
cnt = {}
for p in seat:
    vs = list(reversed(p.vertices))
    for k in range(len(vs)):
        a, b = vs[k], vs[(k + 1) % len(vs)]; key = (min(a, b), max(a, b)); cnt[key] = cnt.get(key, []) + [(a, b)]
nside = 0
for key, ds in cnt.items():
    if len(ds) == 1:
        a, b = ds[0]; bm.faces.new([vmap[b], vmap[a], vmap2[a], vmap2[b]]); nside += 1
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
me = bpy.data.meshes.new('_TMP_CUT_EarL_SeatSlab'); bm.to_mesh(me); bm.free()
slab = put('_TMP_CUT_EarL_SeatSlab', me, A.matrix_world.copy())
bm = bmesh.new(); bm.from_mesh(me)
print('slab faces', len(me.polygons), 'side quads', nside, 'nonmanifold', sum(1 for e in bm.edges if not e.is_manifold), 'volume %.2f mm3 (expect ~2884*0.169=%.0f)' % (bm.calc_volume(signed=True), 2884.5 * (322.369 - H0)))
bm.free()
# union
mod = cut.modifiers.new('U', 'BOOLEAN'); mod.operation = 'UNION'; mod.solver = 'EXACT'; mod.object = slab
dg = bpy.context.evaluated_depsgraph_get(); dg.update()
new = bpy.data.meshes.new_from_object(cut.evaluated_get(dg)); cut.modifiers.remove(mod)
old = cut.data; cut.data = new; new.name = '_TMP_CUT_EarL'; bpy.data.meshes.remove(old)
bm = bmesh.new(); bm.from_mesh(new)
nc = 0; seen = set()
for v in bm.verts:
    if v.index in seen: continue
    nc += 1; st = [v]; seen.add(v.index)
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if y.index not in seen: seen.add(y.index); st.append(y)
print('CUTTER verts %d faces %d shells %d nonmanifold %d open %d winding %d volume %.1f (ear %.1f)' % (len(new.vertices), len(new.polygons), nc, sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary), sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous), bm.calc_volume(signed=True), 0))
bm.free()
# seat-level faces of cutter
Mc = cut.matrix_world
top = [p for p in new.polygons if (np.array(Mc.to_3x3() @ p.normal) @ N0) > 0.995]
lv = {}
for p in top:
    h = round(float(np.array(Mc @ p.center) @ N0), 2); lv[h] = lv.get(h, 0) + p.area
print('cutter +N faces by level (mm2):', {k: round(v, 1) for k, v in sorted(lv.items()) if v > 1})
for o in (cut, slab): o.hide_set(True)
print('EAR unchanged:', h_ear == (len(E.data.vertices), tuple(round(x, 5) for r in E.matrix_world for x in r)), 'ear loc', tuple(E.matrix_world.translation))
