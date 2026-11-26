# Display-only: horizontal sections (tubes, in front) through (A) worst surviving-visible back-band rise and (B) the top-back junction;
# ear (seated copy), original head (pre-seal), sealed now. Normal Solid (single colour), markers + proposal overlays hidden. No mesh edits.
import bpy, bmesh, numpy as np, pickle
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earR_seal_work/'
H = bpy.data.objects['_TMP_Head_V5_EarRSealed']; coll = H.users_collection[0]
Sx = bpy.data.objects['_TMP_Head_V5_EarLSealed']
E = bpy.data.objects['V5_PlushEarR']; M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0))
BE = BVHTree.FromPolygons([M @ v.co for v in E.data.vertices], [tuple(p.vertices) for p in E.data.polygons]); cy = np.mean([(M @ v.co).y for v in E.data.vertices])
BS = BVHTree.FromPolygons([v.co for v in Sx.data.vertices], [tuple(p.vertices) for p in Sx.data.polygons])
def hb(nm, zero=False):
    g = bpy.data.objects[nm]; Mg = g.matrix_world.copy()
    if zero: Mg.translation = Vector((0, 0, 0))
    return BVHTree.FromPolygons([Mg @ v.co for v in g.data.vertices], [tuple(p.vertices) for p in g.data.polygons])
BG = hb('_TMP_Hat_GreenCurve', True); BB = hb('V5_Brim')
def sdE(p): co, n, i, d = BE.find_nearest(p, 40.0); return (p - co).dot(n)
bm = bmesh.new(); bm.from_mesh(H.data); bm.normal_update()
ks = KDTree(len(Sx.data.vertices))
for v in Sx.data.vertices: ks.insert(v.co, v.index)
ks.balance()
best = None; vis_rise = []
for v in bm.verts:
    if not (v.co.y > cy and 212 < v.co.z < 259.6) or ks.find(v.co)[2] < 1e-7: continue
    if sdE(v.co) < 0.15: continue
    if any(BE.ray_cast(f.calc_center_median() + f.normal * 0.01, f.normal, 25.0)[0] is not None for f in v.link_faces): continue
    co, n, i, d = BS.find_nearest(v.co, 10.0)
    if co is None: continue
    r = (v.co - co).dot(n)
    vis_rise.append(r)
    if best is None or r > best[0]: best = (r, v.co.copy(), sdE(v.co))
vr = np.array(vis_rise); print('BACK band surviving-visible new verts %d: rise p50 %.2f p95 %.2f max %.2f at %s (%.2f mm outside ear)' % (len(vr), np.median(vr), np.percentile(vr, 95), best[0], tuple(round(x, 2) for x in best[1]), best[2]))
# moved verts of junction pass: any now visible and moved inward a lot?
bk = bpy.data.meshes['_TMP_Head_V5_EarRSealed_preJunction']
for o in [o for o in bpy.data.objects if o.name.startswith('_TMP_DIAG_EarRSec')]:
    d = o.data; bpy.data.objects.remove(o)
    if d and d.users == 0: bpy.data.curves.remove(d)
def section(me, Mx, name, p0, W=7.0):
    b = bmesh.new(); b.from_mesh(me); b.transform(Mx)
    bmesh.ops.delete(b, geom=[f for f in b.faces if (f.calc_center_median() - p0).length > W * 2], context='FACES')
    r = bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=p0, plane_no=Vector((0, 0, 1)), dist=1e-7)
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.04
    for e in r['geom_cut']:
        if isinstance(e, bmesh.types.BMEdge) and min((e.verts[0].co - p0).length, (e.verts[1].co - p0).length) < W:
            sp = cu.splines.new('POLY'); sp.points.add(1); sp.points[0].co = (*e.verts[0].co, 1); sp.points[1].co = (*e.verts[1].co, 1)
    b.free(); o = bpy.data.objects.new(name, cu); coll.objects.link(o); o.show_in_front = True; o.hide_render = True; return len(cu.splines)
I = Matrix.Identity(4)
for tag, p0 in (('Back', best[1]), ('Junction', Vector((518.3, 19.8, 257.2)))):
    n = [section(E.data, M, '_TMP_DIAG_EarRSec%s_Ear' % tag, p0), section(Sx.data, I, '_TMP_DIAG_EarRSec%s_Orig' % tag, p0), section(H.data, I, '_TMP_DIAG_EarRSec%s_Sealed' % tag, p0)]
    print('section %s z=%.2f segments ear/orig/sealed %s' % (tag, p0.z, n))
# hide markers + proposal overlays; junction sections hidden (available), back section shown
for o in bpy.data.objects:
    if o.name.startswith('_TMP_DIAG_EarRMark') or o.name.startswith('_TMP_DIAG_EarR_') or o.name.startswith('_TMP_DIAG_EarRSecJunction'): o.hide_set(True)
bpy.data.objects['_TMP_PREVIEW_EarR_Seated'].hide_set(False)
d = Vector((-0.55, -0.8, -0.25)).normalized(); up = Vector((0, 0, 1)); right = d.cross(up).normalized(); up2 = right.cross(d)
rot = Matrix((right, up2, -d)).transposed().to_quaternion()
for a in bpy.context.screen.areas:
    if a.type == 'VIEW_3D':
        s = a.spaces.active; r3 = s.region_3d
        s.shading.type = 'SOLID'; s.shading.color_type = 'SINGLE'; s.overlay.show_overlays = False
        r3.view_perspective = 'PERSP'; r3.view_rotation = rot; r3.view_location = Vector((526, 22, 236)); r3.view_distance = 75; a.tag_redraw()
# numbers along the back section: per 1 mm in x, sealed vs original vs ear (y of outer surface)
bm.free()
