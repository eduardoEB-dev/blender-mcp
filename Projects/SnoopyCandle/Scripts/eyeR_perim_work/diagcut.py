# Diagnose Exact cut failure on the capped local section: per-cutter trials, bad-edge locations vs join self-intersections.
import bpy, bmesh, numpy as np, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/eyeR_perim_work/'
C = np.load(SD + 'capsec.npz'); CV = C['V']; lt = C['lt']; lv = C['lv']; ls = np.r_[0, np.cumsum(lt)[:-1]]
CF = [lv[s:s + t].tolist() for s, t in zip(ls, lt)]
C0 = Vector((479.07, -53.40, 245.14)); AX = Vector((0.371, -0.863, 0.344)).normalized(); B1 = Vector((0.919, 0.395, 0)).normalized(); B2 = AX.cross(B1)
def pol(p):
    y = p - C0; return math.degrees(math.atan2(y.dot(B2), y.dot(B1))), math.hypot(y.dot(B1), y.dot(B2)), y.dot(AX)
J = bpy.data.objects['_CUT_EyeR_Join']; Dm = bpy.data.objects['_CUT_EyeR_Dome']
def bv(o):
    M = o.matrix_world; vs = [M @ v.co for v in o.data.vertices]; fl = [tuple(p.vertices) for p in o.data.polygons]; return BVHTree.FromPolygons(vs, fl), vs, fl
TJ, VJ, FJ = bv(J); TD, VD, FD = bv(Dm)
sip = [(i, j) for i, j in TJ.overlap(TJ) if i < j and not set(FJ[i]) & set(FJ[j])]
sic = [sum((VJ[k] for k in FJ[i]), Vector()) / len(FJ[i]) for i, j in sip]
print('join self-int pairs', len(sip), 'at (theta,r,h):', sorted(set((round(pol(c)[0] / 10) * 10, round(pol(c)[1]), round(pol(c)[2])) for c in sic))[:20])
jd = [(sum((VJ[k] for k in FJ[i]), Vector()) / 3) for i, j in TJ.overlap(TD)]
print('join-dome crossing pairs', len(jd), 'at (theta,r,h):', sorted(set((round(pol(c)[0] / 10) * 10, round(pol(c)[1]), round(pol(c)[2])) for c in jd))[:20])
def trial(cutters, use_self, tag):
    me = bpy.data.meshes.new('_d'); me.from_pydata(CV.tolist(), [], CF); me.update()
    o = bpy.data.objects.new('_d', me); bpy.context.scene.collection.objects.link(o)
    for c in cutters:
        m = o.modifiers.new('c', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.object = c; m.use_self = use_self
    dg = bpy.context.evaluated_depsgraph_get(); r = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bm = bmesh.new(); bm.from_mesh(r); bad = [(e.verts[0].co + e.verts[1].co) / 2 for e in bm.edges if not e.is_manifold]
    op = sum(1 for e in bm.edges if e.is_boundary)
    print('%-28s nonmanifold %4d open %4d' % (tag, len(bad), op))
    if bad:
        P = [pol(p) for p in bad]
        dj = [TJ.find_nearest(p, 50)[3] for p in bad]; dd = [TD.find_nearest(p, 50)[3] for p in bad]
        ds = [min((p - c).length for c in sic) if sic else 99 for p in bad]
        print('   bad edges: theta bins %s' % np.histogram([q[0] for q in P], bins=range(-180, 181, 30))[0].tolist())
        print('   r p10/50/90 %.1f/%.1f/%.1f  h p10/50/90 %.1f/%.1f/%.1f' % (*np.percentile([q[1] for q in P], [10, 50, 90]), *np.percentile([q[2] for q in P], [10, 50, 90])))
        print('   dist to join surf p50 %.3f | to dome surf p50 %.3f | to nearest join self-int p50 %.2f p90 %.2f' % (np.median(dj), np.median(dd), np.median(ds), np.percentile(ds, 90)))
    bm.free(); bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    return r, bad
r0, _ = trial([], False, 'no cutter (section only)'); bpy.data.meshes.remove(r0)
r1, _ = trial([Dm], False, 'dome only'); bpy.data.meshes.remove(r1)
r2, _ = trial([J], False, 'join only'); bpy.data.meshes.remove(r2)
r3, bad = trial([J], True, 'join only, self-int on')
# keep a debug object of the failing join cut with bad edges selected
old = bpy.data.objects.get('_DEBUG_EyeRCut_FAIL')
if old: m = old.data; bpy.data.objects.remove(old); bpy.data.meshes.remove(m)
dbg = bpy.data.objects.new('_DEBUG_EyeRCut_FAIL', r3); bpy.data.collections.get('Collection', bpy.context.scene.collection) if False else None
bpy.context.scene.collection.objects.link(dbg)
bm = bmesh.new(); bm.from_mesh(r3)
for v in bm.verts: v.select = False
for e in bm.edges:
    e.select = not e.is_manifold
    if e.select: e.verts[0].select = e.verts[1].select = True
bm.to_mesh(r3); bm.free(); dbg.hide_set(True); dbg.hide_render = True
print('debug object _DEBUG_EyeRCut_FAIL (hidden), bad edges selected')
