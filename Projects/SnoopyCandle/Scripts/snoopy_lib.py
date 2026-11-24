# Shared constants + helpers for SnoopyCandle scripts (exec'd by each part script). Units mm.
# Layout: z0 = bed, front (nose, feet) = -Y, width = X, figure centered on X=0.
# Proportions only from ExampleSTL/Snoopy1 (ratios); all geometry our own.
import bpy, bmesh, math
from mathutils import Vector, Matrix

# --- candle / bowl ---
JAR_D, JAR_H = 102.0, 95.0          # typical 3-wick jar (~4")
POCKET_CLR = 2.0                    # radial
POCKET_R = JAR_D / 2 + POCKET_CLR   # Ø106
POCKET_DEPTH = 12.0                 # jar seat depth (deeper = jar can't slide off)
BOWL_H = 45.0                       # v2: taller (ref bowl h ~0.38 x width)
BOWL_TOP_R = 62.0                   # Ø124 (pocket + 9 wall), taper ~0.92 like ref
BOWL_BOT_R = 67.5                   # Ø135 (real taper, wide end on head)
BOWL_RIM_R = 3.0                    # outer top edge round
BOWL_CHAMF = 0.6                    # bottom edge (elephant foot)
POCKET_CHAMF = 1.0
# side slot grooves (3, both sides +/-X)
SLOT_N, SLOT_H, SLOT_DEPTH, SLOT_PITCH, SLOT_ARC = 3, 3.0, 1.5, 8.0, 30.0
# paw-print emblem (front, -Y): recess in bowl + separate white inlay
PAW_RECESS = 1.5                    # depth into bowl wall
PAW_PROUD = 1.0                     # inlay stands proud of bowl surface
PAW_CLR = 0.15                      # per side outline + back gap
PAW_Z = 22.0                        # emblem center, rel. bowl bottom

# --- vertical stack (bottom up, option A = full ref proportions) ---
MAX_PART = 180.0                    # A1 mini
BODY_TOP_Z = 122.0                  # body shoulders (ref body x1.05)
COLLAR_Z0, COLLAR_H = BODY_TOP_Z, 10.0   # 122..132
COLLAR_R = 32.0                     # Ø64 outer
NECK_R = 24.0                       # Ø48 neck (part of head, blends into skull)
NECK_SHOW = 12.0                    # visible neck between collar top and skull underside
HEAD_SCALE = 1.05                   # ref-proportion head scaled so head+ears (~129 x s) ≈ bowl Ø135
HEAD_NECK_Z = COLLAR_Z0 + COLLAR_H  # 132: head part bottom (neck end) on collar
HEAD_BOT_Z = HEAD_NECK_Z + NECK_SHOW   # 144: skull underside
HEAD_TOP_Z = HEAD_BOT_Z + 102.5 * HEAD_SCALE   # ~251.6: flat cut just above eyes
BOWL_Z = HEAD_TOP_Z                 # bowl bottom on flat head top
OVERALL_H = BOWL_Z + BOWL_H         # ~296.6 bed -> bowl top (no jar)

# --- head placement ---
HEAD_D = 178.0                      # (layout guide) nose tip -> back of skull
HEAD_W = 120.0                      # (layout guide)
HEAD_CY = -28.0                     # head ref Y; skull (bowl axis) at y 0 = over footprint center
SKULL_Y = HEAD_CY + 28              # skull center Y = flat-top center = neck/spin axis
BOWL_Y = SKULL_Y                    # bowl + jar centered on flat head top

# --- head <-> bowl dowel (separate keyed part; keyed holes in head top + bowl bottom; glue) ---
BOWL_PEG_R, BOWL_PEG_H = 15.0, 10.0  # dowel Ø30, 10 into each part (20 long)
PEG_CLR = 0.2                       # per side (glue fit)
PEG_KEY_W, PEG_KEY_D = 6.0, 3.0     # key rib on dowel front (-Y) -> paw always faces front

# --- body (footprint > bowl for tip-over) ---
BASE_W, BASE_D = 170.0, 165.0       # footprint incl. feet
BODY_W = 136.0                      # belly max width ~ bowl

# --- colors (viewport) ---
COL = {"white": (0.92, 0.92, 0.9, 1), "black": (0.05, 0.05, 0.05, 1), "red": (0.8, 0.07, 0.06, 1),
       "guide": (0.4, 0.6, 1.0, 0.35)}


def coll(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


def clear_obj(name):
    o = bpy.data.objects.get(name)
    if o:
        bpy.data.objects.remove(o, do_unlink=True)


def link(obj, cname, color=None):
    for c in obj.users_collection:
        c.objects.unlink(obj)
    coll(cname).objects.link(obj)
    if color:
        obj.color = COL[color] if isinstance(color, str) else color
    return obj
