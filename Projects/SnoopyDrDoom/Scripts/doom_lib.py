# Shared constants + helpers for SnoopyDrDoom scripts (exec'd by each part script via run.py). Units mm.
# Layout: z0 = bed, front (nose) = -Y, width = X, figure centered on X=0.
import bpy, bmesh, math
from mathutils import Vector, Matrix

CANDLE_V3 = r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Blender\SnoopyCandle_V3.blend"
SNOOPY1 = r"G:\Blender\blender-mcp\Projects\SnoopyCandle\ExampleSTL\Snoopy1.stl"
REMIX_S = 8.7                       # candle remix: Snoopy1 x8.7, neck center -> x0 y0 (remix.py)
NECK_C = (-7.75, -12.8)
CANDLE_CUT_Z = 190.0                # candle head flat-top cut
FIG_S = 0.5                         # user 2026-11-02: head ~half of candle head
MAX_PART = 180.0                    # A1 mini

COL = {"white": (0.92, 0.92, 0.9, 1), "black": (0.05, 0.05, 0.05, 1), "green": (0.1, 0.45, 0.15, 1),
       "silver": (0.6, 0.6, 0.62, 1), "gold": (0.85, 0.65, 0.1, 1), "brown": (0.4, 0.22, 0.1, 1),
       "guide": (0.4, 0.6, 1.0, 0.35)}


def coll(name):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    return c


def link(obj, cname, color=None):
    for c in obj.users_collection:
        c.objects.unlink(obj)
    coll(cname).objects.link(obj)
    if color:
        obj.color = COL[color] if isinstance(color, str) else color
    return obj


def bbox(o):
    P = [o.matrix_world @ v.co for v in o.data.vertices]
    return [round(min(p[i] for p in P), 1) for i in range(3)], [round(max(p[i] for p in P), 1) for i in range(3)]


def boolean(o, cutter, op, solver='EXACT'):
    m = o.modifiers.new("b", 'BOOLEAN'); m.operation = op; m.object = cutter; m.solver = solver
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=m.name)


def copy_obj(src, name, cname, color=None):
    o = bpy.data.objects.get(name)
    if o:
        bpy.data.objects.remove(o, do_unlink=True)
    o = bpy.data.objects.new(name, src.data.copy()); o.data.name = name
    o.matrix_world = src.matrix_world.copy()
    bpy.context.scene.collection.objects.link(o)
    return link(o, cname, color)


def mesh_obj(name, bm, cname, color=None):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    return link(o, cname, color)


def health(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    r = (sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary))
    bm.free(); return r
