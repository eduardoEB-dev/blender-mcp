# ChubbyBeagle V2 cleanup. Loads ChubbyBeagleCandle.blend, keeps reference + V5 only, saves NEW ChubbyBeagleCandle_V2.blend.
# Usage: blender -b ChubbyBeagleCandle.blend --python make_v2.py -- [DRY]
import bpy, os, sys
SRC = r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Blender\ChubbyBeagleCandle.blend"
OUT = r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Blender\ChubbyBeagleCandle_V2.blend"
DRY = "DRY" in sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else False
REF = ["ChubbyBeagle_FULL_ORIGINAL_Scaled"]
CAMS = ["EyeCam", "PreviewCam"]
V5 = ["V5_Brim","V5_EyeL_dome","V5_EyeR_dome","V5_GlueKey12","V5_GlueKey13","V5_GlueKey14","V5_GlueKey15",
 "V5_PlushArmL","V5_PlushArmR","V5_PlushBiscuit1","V5_PlushBiscuit2","V5_PlushBiscuit3","V5_PlushBiscuit4",
 "V5_PlushFeet","V5_PlushTail","V5_HatCuff","V5_PlushTongue","V5_PlushEarL","V5_PlushEarR",
 "_TMP_Hat_GreenCurve","_TMP_Head_V5_EarLSealed","_TMP_PREVIEW_EarL_Seated",
 "_TMP_V5_EyeL_SmoothJoin","_TMP_V5_EyeR_SmoothJoin","_TMP_V5_PlushNose_BackSmooth",
 "_TMP_Head_V5SmoothEyes_NoseRelief"]
KEEP = REF + CAMS + V5
def fail(m): print("FAIL", m); sys.stdout.flush(); os._exit(1)
if os.path.normcase(bpy.data.filepath) != os.path.normcase(SRC): fail("wrong source " + bpy.data.filepath)
if os.path.exists(OUT) and not DRY: fail("OUT exists, not overwriting")
n0 = len(bpy.data.objects)
if n0 != 217: fail("expected 217 objects, got %d" % n0)
miss = [n for n in KEEP if n not in bpy.data.objects]
if miss: fail("missing keep " + ",".join(miss))
xf = {n: tuple(round(v, 6) for row in bpy.data.objects[n].matrix_world for v in row) for n in KEEP}
fk = {n: len(bpy.data.objects[n].data.polygons) for n in KEEP if bpy.data.objects[n].type == 'MESH'}
for n in KEEP:
    p = bpy.data.objects[n].parent
    if p and p.name not in KEEP: fail("keep %s parented to deleted %s" % (n, p.name))
dead = [o for o in bpy.data.objects if o.name not in KEEP]
for o in list(bpy.data.objects):
    if o.name in KEEP:
        for m in getattr(o, "modifiers", []):
            for a in ("object", "target", "mirror_object", "offset_object"):
                t = getattr(m, a, None)
                if t is not None and getattr(t, "name", None) and t.name not in KEEP:
                    fail("keep %s modifier %s uses deleted %s" % (o.name, m.name, t.name))
nd = len(dead)
for o in dead: bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene; root = sc.collection
def coll(name, parent):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in parent.children: parent.children.link(c)
    return c
cR = coll("ChubbyBeagle_Reference", root); cV = coll("ChubbyBeagle_V5", root); cC = coll("Cameras", root)
def put(o, c):
    for u in list(o.users_collection): u.objects.unlink(o)
    c.objects.link(o)
for n in REF: put(bpy.data.objects[n], cR)
for n in CAMS: put(bpy.data.objects[n], cC)
# nest existing V5 subcollections under ChubbyBeagle_V5
for sub in ("V5_Body", "V5_Face", "V5_Hat", "V5_Connectors"):
    c = bpy.data.collections.get(sub)
    if c is None: continue
    for p in [root] + list(bpy.data.collections):
        if p is not cV and c.name in p.children: p.children.unlink(c)
    if c.name not in cV.children: cV.children.link(c)
for n in V5:
    o = bpy.data.objects[n]
    if not any(c.name in ("V5_Body","V5_Face","V5_Hat","V5_Connectors") for c in o.users_collection): put(o, cV)
# drop now-empty old collections
keepc = {"ChubbyBeagle_Reference","ChubbyBeagle_V5","Cameras","V5_Body","V5_Face","V5_Hat","V5_Connectors"}
for c in list(bpy.data.collections):
    if c.name not in keepc and len(c.all_objects) == 0: bpy.data.collections.remove(c)
used = {o.data.name for o in bpy.data.objects if o.data}
for m in bpy.data.meshes:
    if m.name not in used and m.use_fake_user: m.use_fake_user = False
bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
# verify
if len(bpy.data.objects) != len(KEEP): fail("object count %d != %d" % (len(bpy.data.objects), len(KEEP)))
for n in KEEP:
    o = bpy.data.objects[n]
    if tuple(round(v, 6) for row in o.matrix_world for v in row) != xf[n]: fail("transform changed " + n)
    if n in fk and len(o.data.polygons) != fk[n]: fail("faces changed " + n)
    if len(o.users_collection) != 1: fail("collections %s %d" % (n, len(o.users_collection)))
stray = [o.name for o in root.objects]
if stray: fail("stray in scene root " + ",".join(stray))
faces = sum(fk.values())
if len(bpy.data.meshes) > len(fk): fail("leftover meshes %d > %d" % (len(bpy.data.meshes), len(fk)))
print("METRICS objects %d->%d deleted %d keep_faces %d meshes %d collections %s" % (
    n0, len(bpy.data.objects), nd, faces, len(bpy.data.meshes), ",".join(sorted(c.name for c in bpy.data.collections))))
if DRY: print("DRY OK (nothing saved)"); sys.stdout.flush(); os._exit(0)
bpy.ops.wm.save_as_mainfile(filepath=OUT, check_existing=False)
if not os.path.exists(OUT): fail("not written")
print("WROTE %s %.0f MB" % (OUT, os.path.getsize(OUT) / 1e6)); print("PASS")
sys.stdout.flush(); os._exit(0)
