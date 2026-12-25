"""Synthetic positive/negative tests for self_intersect.py. Builds throwaway objects in a factory scene.

Run: python <skills>/blender-core/scripts/run_in_blender.py <skills>/blender-asset-qa/scripts/test_self_intersect.py
Never run with a project .blend open: it creates and deletes objects.
"""
import os
import sys

import bmesh
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import self_intersect as si  # noqa: E402
from _bpyx import emit  # noqa: E402


def mk(name, verts, faces):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def prim(name, op, **kw):
    op(**kw)
    ob = bpy.context.active_object
    ob.name = name
    return ob


def res(r, key):
    return r["results"][key]


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    q = lambda **k: si.run(max_list=5, **k)  # noqa: E731
    cases = []

    def case(name, r, expect):
        got = {k: r[k] for k in ("crossing", "overlap")}
        ok = all((got[k] > 0) == v if isinstance(v, bool) else got[k] == v for k, v in expect.items())
        cases.append({"case": name, "ok": ok, "got": got, "expect": expect, "contact": r["contact"]})

    prim("cube", bpy.ops.mesh.primitive_cube_add, size=2)
    case("clean cube (negative)", res(q(objects=["cube"]), "cube"), {"crossing": 0, "overlap": 0})

    prim("sphere", bpy.ops.mesh.primitive_uv_sphere_add, segments=64, ring_count=32, radius=10)
    case("dense UV sphere, poles = many shared-vertex fans (negative)", res(q(objects=["sphere"]), "sphere"),
         {"crossing": 0, "overlap": 0})

    a = prim("two", bpy.ops.mesh.primitive_cube_add, size=2)
    b = prim("two_b", bpy.ops.mesh.primitive_cube_add, size=2, location=(1, 0.5, 0.3))
    bpy.ops.object.select_all(action="DESELECT")
    a.select_set(True)
    b.select_set(True)
    bpy.context.view_layer.objects.active = a
    bpy.ops.object.join()
    case("two joined interpenetrating cubes (positive)", res(q(objects=["two"]), "two"), {"crossing": True})

    mk("vfan_x", [(0, 0, 0), (1, 0, 0), (0, 1, 0), (0.3, 0.3, 1), (0.3, 0.3, -1)], [(0, 1, 2), (0, 3, 4)])
    case("shared-vertex crossing (positive)", res(q(objects=["vfan_x"]), "vfan_x"), {"crossing": 1})

    mk("vfan_ok", [(0, 0, 0), (1, 0, 0), (0, 1, 0), (-0.3, -0.3, 1), (-0.3, -0.3, -1)], [(0, 1, 2), (0, 3, 4)])
    case("shared vertex, other triangle points away (negative)", res(q(objects=["vfan_ok"]), "vfan_ok"),
         {"crossing": 0, "overlap": 0})

    mk("vfan_touch", [(0, 0, 0), (1, 0, 0), (0, 1, 0), (0.3, 0.3, 1), (0.6, 0.1, 1)], [(0, 1, 2), (0, 3, 4)])
    case("shared vertex, other triangle only above plane (negative)", res(q(objects=["vfan_touch"]), "vfan_touch"),
         {"crossing": 0, "overlap": 0})

    mk("fold", [(0, 0, 0), (1, 0, 0), (0, 1, 0), (0.5, 0.5, 0)], [(0, 1, 2), (1, 0, 3)])
    case("shared edge folded flat onto neighbour (positive overlap)", res(q(objects=["fold"]), "fold"), {"overlap": 1})

    mk("hinge", [(0, 0, 0), (1, 0, 0), (0, 1, 0), (0.5, -1, 0.2)], [(0, 1, 2), (1, 0, 3)])
    case("shared edge, normal hinge (negative)", res(q(objects=["hinge"]), "hinge"), {"crossing": 0, "overlap": 0})

    mk("dup", [(0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 0), (1, 0, 0), (0, 1, 0)], [(0, 1, 2), (3, 5, 4)])
    case("duplicate face on unwelded verts (positive overlap)", res(q(objects=["dup"]), "dup"), {"overlap": True})

    mk("pierce", [(0, 0, 0), (2, 0, 0), (0, 2, 0), (0.5, 0.5, -1), (0.6, 0.5, 1), (0.5, 0.6, 1)], [(0, 1, 2), (3, 4, 5)])
    case("nonadjacent piercing triangle (positive)", res(q(objects=["pierce"]), "pierce"), {"crossing": 1})

    mk("tvert", [(0, 0, 0), (2, 0, 0), (0, 2, 0), (0.5, 0.5, 0), (0.6, 0.5, 1), (0.5, 0.6, 1)], [(0, 1, 2), (3, 4, 5)])
    case("vertex resting on a face, no penetration (negative contact)", res(q(objects=["tvert"]), "tvert"),
         {"crossing": 0, "overlap": 0})

    split = prim("split", bpy.ops.mesh.primitive_cube_add, size=2, location=(20, 0, 0))
    bm = bmesh.new()
    bm.from_mesh(split.data)
    bmesh.ops.split_edges(bm, edges=bm.edges[:])
    bm.to_mesh(split.data)
    bm.free()
    case("unwelded cube seams, weld on (negative)", res(q(objects=["split"]), "split"), {"crossing": 0, "overlap": 0})

    prim("plug", bpy.ops.mesh.primitive_cylinder_add, radius=1, depth=4, location=(40, 0, 0))
    prim("block_touch", bpy.ops.mesh.primitive_cube_add, size=2, location=(42, 0, 0))
    case("mating parts touching face to cylinder side (negative, contact only)",
         res(q(objects=["plug"], against="block_touch"), "plug vs block_touch"), {"crossing": 0, "overlap": 0})
    prim("block_hit", bpy.ops.mesh.primitive_cube_add, size=2, location=(41.5, 0, 0))
    case("mating parts interfering (positive)", res(q(objects=["plug"], against="block_hit"), "plug vs block_hit"),
         {"crossing": True})

    emit({"ok": all(c["ok"] for c in cases), "passed": sum(c["ok"] for c in cases), "total": len(cases),
          "cases": cases})


main()
