"""Blender: turn a grip_field.py npz into a closed cutter solid.

Front face = heightfield r = R - depth; back face = r = R + back (ruled in z,
exact on the cylinder); flat side walls. Cutter is boolean-DIFFERENCED from
the body. Angles: 0 = front (-Y), 90 = +X.
"""
import bpy, bmesh
import numpy as np


def build_cutter(npz_path, name, center=(0.0, 0.0), mirror_x=False, back=2.0):
    d = np.load(npz_path)
    s, z, depth = d["s"], d["z"], d["depth"]
    R, ac = float(d["R"]), float(d["ac"])
    ns, nz = len(s), len(z)
    th = np.radians(ac) + s / R
    S_th, Z = np.meshgrid(th, z)
    r = R - depth
    fx = r * np.sin(S_th)
    fy = -r * np.cos(S_th)
    front = np.stack([fx, fy, Z], -1).reshape(-1, 3)
    rb = R + back
    bx, by = rb * np.sin(th), -rb * np.cos(th)
    back_bot = np.stack([bx, by, np.full(ns, z[0])], -1)
    back_top = np.stack([bx, by, np.full(ns, z[-1])], -1)
    verts = np.concatenate([front, back_bot, back_top])
    verts[:, 0] += center[0]
    verts[:, 1] += center[1]
    if mirror_x:
        verts[:, 0] = 2 * center[0] - verts[:, 0]

    F = lambda j, i: j * ns + i
    BB = lambda i: nz * ns + i
    BT = lambda i: nz * ns + ns + i
    faces = []
    jj, ii = np.meshgrid(np.arange(nz - 1), np.arange(ns - 1), indexing="ij")
    q = np.stack([F(jj, ii), F(jj, ii + 1), F(jj + 1, ii + 1), F(jj + 1, ii)], -1)
    faces = q.reshape(-1, 4).tolist()
    for i in range(ns - 1):
        faces.append([BB(i), BB(i + 1), BT(i + 1), BT(i)])           # back
        faces.append([F(0, i + 1), F(0, i), BB(i), BB(i + 1)])        # bottom
        faces.append([F(nz - 1, i), F(nz - 1, i + 1), BT(i + 1), BT(i)])  # top
    faces.append([F(j, 0) for j in range(nz)] + [BT(0), BB(0)])       # left
    faces.append([F(j, ns - 1) for j in reversed(range(nz))] + [BB(ns - 1), BT(ns - 1)])

    me = bpy.data.meshes.new(name)
    me.from_pydata(verts.tolist(), [], faces)
    me.validate()
    bm = bmesh.new()
    bm.from_mesh(me)
    big = [f for f in bm.faces if len(f.verts) > 4]
    bmesh.ops.triangulate(bm, faces=big, quad_method="BEAUTY", ngon_method="BEAUTY")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob
