# Run ON the assembled file. Saves it as ChubbyBeagleCandle_V2.blend (overlays on); current V2 -> ChubbyBeagleCandle_V2.blend1; deletes the _assembled file.
# Usage: blender -b <DIR>\ChubbyBeagleCandle_V2_ckpt_2026-11-29_assembled.blend --python promote_assembled.py -- [DRY]
import bpy, os, sys
args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
DRY = "DRY" in args
ASM = bpy.data.filepath; DIR = os.path.dirname(ASM)
V2 = os.path.join(DIR, "ChubbyBeagleCandle_V2.blend"); BAK = V2 + "1"
def fail(m): print("FAIL", m); sys.stdout.flush(); os._exit(1)
if os.path.basename(ASM) != "ChubbyBeagleCandle_V2_ckpt_2026-11-29_assembled.blend": fail("wrong file open " + ASM)
D = bpy.data.objects
if len(D) != 28 or "V5_PlushEarL" in D: fail("assembled unexpected (%d objects)" % len(D))
if (D["V5_PlushTongue"].location - __import__("mathutils").Vector((220, 0, 0))).length > 1e-3: fail("tongue not placed")
def names(p):
    with bpy.data.libraries.load(p) as (src, dst): return list(src.objects)
if not os.path.exists(V2): fail("missing " + V2)
nv = names(V2)
if len(nv) != 29 or "V5_PlushEarL" not in nv: fail("V2 unexpected (%d objects)" % len(nv))
if os.path.exists(BAK):
    nb = names(BAK)
    if len(nb) != 29 or "V5_PlushEarL" not in nb: fail("V2.blend1 unexpected, not overwriting")
n = 0
for sc in bpy.data.screens:
    for a in sc.areas:
        if a.type == 'VIEW_3D':
            for s in a.spaces:
                if s.type == 'VIEW_3D' and not s.overlay.show_overlays: s.overlay.show_overlays = True; n += 1
print("CHECK assembled 28 objects, V2 29 objects, overlays turned on in %d views" % n)
if DRY: print("DRY OK (nothing saved)"); sys.stdout.flush(); os._exit(0)
os.replace(V2, BAK)
bpy.ops.wm.save_as_mainfile(filepath=V2, check_existing=False)
if os.path.normcase(bpy.data.filepath) != os.path.normcase(V2) or not os.path.exists(V2) or len(bpy.data.objects) != 28: fail("V2 save check")
os.remove(ASM)
if os.path.exists(ASM): fail("assembled not removed")
print("SAVED %s = assembled (overlays on); previous V2 = %s; removed %s" % (os.path.basename(V2), os.path.basename(BAK), os.path.basename(ASM)))
print("PASS"); sys.stdout.flush(); os._exit(0)
