# Assemble loose V5 pieces in ChubbyBeagleCandle_V2.blend -> NEW ChubbyBeagleCandle_V2_ckpt_2026-11-29_assembled.blend
# Usage: blender -b ChubbyBeagleCandle_V2.blend --python assemble_v2.py -- [DRY <render.png>]
import bpy, os, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SRC = r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Blender\ChubbyBeagleCandle_V2.blend"
OUT = r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Blender\ChubbyBeagleCandle_V2_ckpt_2026-11-29_assembled.blend"
args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
DRY = "DRY" in args
D = bpy.data.objects
def fail(m): print("FAIL", m); sys.stdout.flush(); os._exit(1)
if os.path.normcase(bpy.data.filepath) != os.path.normcase(SRC): fail("wrong source")
if os.path.exists(OUT) and not DRY: fail("OUT exists, not overwriting")
if len(D) != 29: fail("expected 29 objects, got %d" % len(D))
# expected current state (guards against running on a changed file)
exp = {"V5_PlushTongue": (0, 309.349, 0), "_TMP_Hat_GreenCurve": (0, 0, 120.69), "V5_HatCuff": (220, 666.58, 0),
       "V5_PlushEarR": (220, 0, 0), "V5_PlushEarL": (46.266, 0, 0)}
for n, l in exp.items():
    if (D[n].location - Vector(l)).length > 0.01: fail("unexpected loc %s %s" % (n, tuple(D[n].location)))
if D["V5_PlushEarL"].data != D["_TMP_PREVIEW_EarL_Seated"].data: fail("EarL not duplicate")
other = {o.name: o.matrix_world.copy() for o in D if o.name not in exp}
D["V5_PlushTongue"].location = (220, 0, 0)
D["_TMP_Hat_GreenCurve"].location = (0, 0, 0)
D["V5_HatCuff"].location = (220, 0, 0)
o = D["V5_PlushEarR"]; o.hide_set(False); o.hide_viewport = False; o.hide_render = False
D.remove(D["V5_PlushEarL"], do_unlink=True)
bpy.context.view_layer.update()
for n, m in other.items():
    if D[n].matrix_world != m: fail("moved " + n)
def bvh(o):
    me = o.data; mw = o.matrix_world
    return BVHTree.FromPolygons([mw @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons])
def fit(a, b, k=20000):
    A = D[a]; t = bvh(D[b]); mw = A.matrix_world; vs = A.data.vertices; st = max(1, len(vs) // k)
    ds = []
    for i in range(0, len(vs), st):
        p = mw @ vs[i].co; r = t.find_nearest(p)
        if r[0] is None: continue
        ds.append((p - r[0]).dot(r[1]) if (p - r[0]).length > 1e-9 else 0.0)
    ds.sort(); n = len(ds)
    print("FIT %s->%s min %.3f p5 %.3f p50 %.3f inside>0.05 %.1f%% near<0.2 %.1f%%" % (a, b, ds[0], ds[n // 20], ds[n // 2],
          100 * sum(d < -0.05 for d in ds) / n, 100 * sum(abs(d) < 0.2 for d in ds) / n))
fit("V5_PlushTongue", "_TMP_Head_V5_EarLSealed")
fit("V5_HatCuff", "_TMP_Hat_GreenCurve")
fit("_TMP_Hat_GreenCurve", "V5_Brim")
fit("V5_PlushEarR", "_TMP_Head_V5_EarLSealed")
fit("_TMP_PREVIEW_EarL_Seated", "_TMP_Head_V5_EarLSealed")
print("METRICS objects %d tongue %s hat %s cuff %s earR_visible %d" % (len(D), tuple(round(x, 3) for x in D["V5_PlushTongue"].location),
      tuple(round(x, 3) for x in D["_TMP_Hat_GreenCurve"].location), tuple(round(x, 3) for x in D["V5_HatCuff"].location),
      int(D["V5_PlushEarR"].visible_get())))
if DRY:
    out = args[args.index("DRY") + 1]; sc = bpy.context.scene
    for ob in D:
        if ob.type == 'MESH':
            ob.hide_render = not ob.visible_get() or ob.name == "ChubbyBeagle_FULL_ORIGINAL_Scaled"
            ob.data.shade_flat()
    sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'
    sc.render.resolution_x = 1400; sc.render.resolution_y = 700
    cam = bpy.data.objects.new("_vc", bpy.data.cameras.new("_vc")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = 760; cam.data.clip_end = 5000
    import math
    ctr = Vector((463, -10, 170))
    # left half: front; right half rendered separately as side
    for tag, loc, rot in (("front", (0, -1500, 0), (math.pi/2, 0, 0)), ("side", (1500, 0, 0), (math.pi/2, 0, math.pi/2))):
        cam.location = ctr + Vector(loc); cam.rotation_euler = rot; cam.data.ortho_scale = 380
        sc.render.resolution_x = 700
        sc.render.filepath = out.replace(".png", "_%s.png" % tag); bpy.ops.render.render(write_still=True)
    print("DRY OK (nothing saved)"); sys.stdout.flush(); os._exit(0)
bpy.ops.wm.save_as_mainfile(filepath=OUT, check_existing=False)
if not os.path.exists(OUT): fail("not written")
print("WROTE %s %.0f MB" % (OUT, os.path.getsize(OUT) / 1e6)); print("PASS"); sys.stdout.flush(); os._exit(0)
