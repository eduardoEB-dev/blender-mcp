# Display-only: proposed fair lip-crease curve (red-line target). Crease chain = sharp (>20 deg) edges between lip-crease verts in the slope
# area; take the longest path; fix ANCHOR_N verts at the low-left end (x < XL) and the top-right end; fair the rest with a 1D bilaplacian
# (+ small Laplacian) along the chain. Report per-vertex movement. Overlays: _TMP_EarL_CurveNow (current, yellow) and _TMP_EarL_CurveNew
# (proposed, red). Head unchanged. View set to the screenshot angle.
import bpy, bmesh, math, numpy as np, pickle
from mathutils import Vector
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
crest = set(pickle.load(open(SD + 'crease_hub.pkl', 'rb'))['crest']); S = pickle.load(open(SD + 'slope.pkl', 'rb')); c0 = Vector(S['c0'])
XL = float(globals().get('XL', 414.5))
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']; coll = D.users_collection[0]
bm = bmesh.new(); bm.from_mesh(D.data); L = bm.verts.layers.int['oid']
def sharp(e): return len(e.link_faces) == 2 and math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0)) > 20
import heapq
A0 = Vector((413.75, -32.05, 259.62)); A1 = Vector((424.43, -40.12, 264.88))
reg = set(v for v in bm.verts if 409.5 < v.co.x < 426 and -42.5 < v.co.y < -26 and 255 < v.co.z < 265.5)
src = min(reg, key=lambda v: (v.co - A0).length); dst = min(reg, key=lambda v: (v.co - A1).length)
dist = {src: 0.0}; par = {src: None}; pq = [(0.0, id(src), src)]; seen = set()
while pq:
    d0, _, x = heapq.heappop(pq)
    if x in seen: continue
    seen.add(x)
    if x is dst: break
    for e in x.link_edges:
        y = e.other_vert(x)
        if y not in reg: continue
        w = e.calc_length() * (0.15 if (x[L] in crest and y[L] in crest and sharp(e)) else 1.0)
        if d0 + w < dist.get(y, 1e18): dist[y] = d0 + w; par[y] = x; heapq.heappush(pq, (d0 + w, id(y), y))
path = []; x = dst
while x is not None: path.append(x); x = par[x]
path.reverse()
cv = set(v for v in reg if v[L] in crest)
print('anchors: start %s end %s' % (tuple(round(c, 2) for c in src.co), tuple(round(c, 2) for c in dst.co)))
print('path edges on sharp crease: %d of %d' % (sum(1 for i in range(len(path) - 1) if path[i][L] in crest and path[i + 1][L] in crest), len(path) - 1))
P0 = np.array([tuple(v.co) for v in path]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P0, axis=0), axis=1))]
print('crease path: %d verts, length %.2f mm, from %s to %s; branch verts off path %d' % (len(path), s[-1], P0[0].round(2), P0[-1].round(2), len(cv) - len(path)))
# zigzag/kink profile along path: deviation from neighbour midpoint
mid = np.r_[[0], np.linalg.norm(P0[1:-1] - (P0[:-2] + P0[2:]) / 2, axis=1), [0]]
for lab, lo, hi in [('low left', 0, XL), ('middle', XL, 418.5), ('steep right', 418.5, 430)]:
    k = (P0[:, 0] >= lo) & (P0[:, 0] < hi)
    if k.any(): print('   %-11s verts %3d  zigzag p95 %.3f max %.3f' % (lab, k.sum(), np.percentile(mid[k], 95), mid[k].max()))
# fair: fixed = low-left verts (x < XL) and last 3 verts (top-right sound end)
fix = (P0[:, 0] < XL) | (P0[:, 2] > float(globals().get('ZTOP', 264.7))); fix[-3:] = True
P = P0.copy()
for it in range(4000):
    Lp = np.zeros_like(P); Lp[1:-1] = (P[:-2] + P[2:]) / 2 - P[1:-1]
    LL = np.zeros_like(P); LL[2:-2] = (Lp[1:-3] + Lp[3:-1]) / 2 - Lp[2:-2]
    step = -0.2 * LL + 0.02 * Lp
    step[fix] = 0; P += step
mv = np.linalg.norm(P - P0, axis=1)
print('PROPOSED fair curve: crease verts moved p50 %.3f p95 %.3f max %.3f mm (approved limit 0.05); verts over 0.05: %d of %d free' % (np.median(mv[~fix]), np.percentile(mv[~fix], 95), mv.max(), (mv > 0.05).sum(), (~fix).sum()))
for lab, lo, hi in [('middle', XL, 418.5), ('steep right', 418.5, 430)]:
    k = (~fix) & (P0[:, 0] >= lo) & (P0[:, 0] < hi)
    if k.any():
        j = np.argmax(np.where(k, mv, -1)); print('   %-11s max move %.3f at %s -> %s' % (lab, mv[j], P0[j].round(3), P[j].round(3)))
newmid = np.r_[[0], np.linalg.norm(P[1:-1] - (P[:-2] + P[2:]) / 2, axis=1), [0]]; print('   zigzag after: p95 %.4f max %.4f' % (np.percentile(newmid, 95), newmid.max()))
np.save(SD + 'curve_new.npy', P); pickle.dump([v[L] for v in path], open(SD + 'curve_path.pkl', 'wb'))
def poly(name, pts, col):
    b2 = bmesh.new(); vs = [b2.verts.new(Vector(tuple(p))) for p in pts]
    for i in range(len(vs) - 1): b2.edges.new((vs[i], vs[i + 1]))
    me = bpy.data.meshes.get(name) or bpy.data.meshes.new(name); b2.to_mesh(me); b2.free()
    o = bpy.data.objects.get(name) or bpy.data.objects.new(name, me); o.data = me
    if o.name not in coll.objects: coll.objects.link(o)
    o.show_in_front = True; o.color = col; o.hide_set(False)
poly('_TMP_EarL_CurveNow', P0, (1, 1, 0, 1)); poly('_TMP_EarL_CurveNew', P, (1, 0, 0, 1))
bm.free()
for w in bpy.context.window_manager.windows:
    for a_ in w.screen.areas:
        if a_.type == 'VIEW_3D':
            sp = a_.spaces.active; sp.overlay.show_overlays = True; sp.overlay.show_wireframes = False
            r = sp.region_3d; d = Vector((0.923, -0.06, -0.379)).normalized(); r.view_location = Vector((416.5, -34.5, 259.8)); r.view_rotation = (-d).to_track_quat('Z', 'Y'); r.view_distance = 18; a_.tag_redraw(); break
    break
