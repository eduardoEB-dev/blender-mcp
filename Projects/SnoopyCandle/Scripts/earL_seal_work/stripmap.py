# READ-ONLY: map of head skin under the brim (precut mesh) in a local surface frame. Per 1 mm cell: max dihedral of faces,
# flags: B brim contact (<0.05), H hat contact, E eye (<1.5 mm), P old seal patch, '.' seat plane, S user selection (mapped from recut).
import bpy, bmesh, math, numpy as np, pickle
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
ZP = 259.62
me = bpy.data.meshes['_TMP_Head_V5_EarLSealed_precut']
nb = np.array([-0.591, -0.669, 0.32]); nb /= np.linalg.norm(nb); eh = np.cross([0, 0, 1], nb); eh /= np.linalg.norm(eh); ev = np.cross(nb, eh)
O0 = np.array([417.5, -35.6, 259.0])
def T(n):
    o = bpy.data.objects[n]; return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
TB = T('V5_Brim'); TH = T('V5_HatRest'); TG = T('_TMP_Hat_GreenCurve'); TEy = [T('_TMP_V5_EyeL_SmoothJoin'), T('V5_EyeL_dome')]
E = bpy.data.objects['V5_PlushEarL']; M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0))
TE = BVHTree.FromPolygons([M @ v.co for v in E.data.vertices], [tuple(p.vertices) for p in E.data.polygons])
P = pickle.load(open(SD + 'f1_patch.pkl', 'rb')); kdP = KDTree(len(P['NP']))
for i, p in enumerate(P['NP']): kdP.insert(Vector(p.tolist()), i)
kdP.balance()
selF = np.load(SD + 'sel_recut_faces.npy'); selF = selF[(selF[:, 0] < 425)]
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
cells = {}
for f in bm.faces:
    c = f.calc_center_median(); cn = np.array(c)
    if not (400 < c.x < 450 and -60 < c.y < -15 and 230 < c.z < 268): continue
    if f.normal.dot(Vector(nb.tolist())) < 0.2 and not (abs(c.z - ZP) < 1e-4 and f.normal.z > 0.999): continue
    q = cn - O0; u, v = q @ eh, q @ ev
    if abs(u) > 24 or v < -22 or v > 9: continue
    dh = max([math.degrees(f.normal.angle(g.normal, 0)) for e in f.edges for g in e.link_faces if g is not f] or [0])
    fl = ''
    if abs(c.z - ZP) < 1e-4 and f.normal.z > 0.999: fl = '.'
    elif TB.find_nearest(c, 0.05)[0] is not None: fl = 'B'
    elif TH.find_nearest(c, 0.05)[0] is not None or TG.find_nearest(c, 0.05)[0] is not None: fl = 'H'
    elif any(t.find_nearest(c, 1.5)[0] is not None for t in TEy): fl = 'E'
    elif kdP.find(c)[2] < 0.8: fl = 'P'
    elif TE.find_nearest(c, 0.3)[0] is not None: fl = 'W'
    k = (int(math.floor(u)), int(math.floor(v)))
    a = cells.setdefault(k, [0, set(), 0, -1e9]); a[0] = max(a[0], dh); a[1].add(fl); a[2] += 1; a[3] = max(a[3], c.z)
sk = set((int(math.floor((s - O0) @ eh)), int(math.floor((s - O0) @ ev))) for s in selF)
print('frame: origin', O0, 'u (along, -> eye side) =', eh.round(3), 'v (up) =', ev.round(3), 'n =', nb.round(3))
print('cell: dihedral max (deg, 2 chars) + flag. flags: B brim, H hat, E eye<1.5mm, P old patch, W ear contact, . seat plane, * user sel')
print('  v\\u ' + ''.join('%4d' % u for u in range(-24, 24, 2)))
for v in range(8, -23, -1):
    row = []
    for u in range(-24, 24, 2):
        a = cells.get((u, v)); b = cells.get((u + 1, v))
        if a is None and b is None: row.append('    '); continue
        dh = max(x[0] for x in (a, b) if x); fl = set().union(*[x[1] for x in (a, b) if x]) - {''}
        f = ''.join(sorted(fl))[:1] if fl else ' '
        s = '*' if ((u, v) in sk or (u + 1, v) in sk) else ' '
        row.append('%2d%s%s' % (min(dh, 99), f, s))
    print('%4d  ' % v + ''.join(row))
bm.free()
