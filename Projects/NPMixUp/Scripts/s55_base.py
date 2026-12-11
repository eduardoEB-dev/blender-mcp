"""55 % base, headless. Runs build_base_v2.py with every size x 0.55; fits keep their real gaps. Full-size files untouched.
blender -b --factory-startup -P Scripts/s55_base.py  -> STL/Size55/Base/NPMixUp55_Base.stl + Blender/NPMixUp_Size55.blend
World = full-size world x 0.55 (about the origin). Tab that goes in the slot (backing): 55 x 4.0 x 6.0, front face y -39.05."""
import bpy, re, numpy as np
R = "G:/Blender/blender-mcp/Projects/NPMixUp/"; K = .55
bpy.ops.wm.read_factory_settings(use_empty=True)
s = open(R + "Scripts/build_base_v2.py", encoding="utf-8").read()
def sub(a, b):
    global s
    assert s.count(a) == 1, a; s = s.replace(a, b)
sub("LOC = Vector((-34.4607, -61.7056, -4.1859))", f"LOC = Vector((-34.4607, -61.7056, -4.1859)) * {K}")
sub("Z0, ZP, ZT = -4.1859, 2.5, 22.614", f"Z0, ZP, ZT = [v * {K} for v in (-4.1859, 2.5, 22.614)]")
sub("CH = 0.8 ", "CH = 0.5 ")
sub("CX, HF, HB, HC = 112.75, 56.0, 61.5, 58.5", f"CX, HF, HB, HC = [v * {K} for v in (112.75, 56.0, 61.5, 58.5)]")
s = re.sub(r"TOP = \[.*?\](?=   #)", f"TOP = [(CX - HF, -88.0 * {K}), (CX + HF, -88.0 * {K}), (CX + HB, -51.5 * {K}), (CX + HC, -48.0 * {K}), (CX - HC, -48.0 * {K}), (CX - HB, -51.5 * {K})]", s, count=1)
sub("OFF_BLOCK = [3.0, 11.1, 8.5, 4.0, 8.5, 11.1]", f"OFF_BLOCK = [v * {K} for v in (3.0, 11.1, 8.5, 4.0, 8.5, 11.1)]")
sub("OFF_PLINTH = [2.5, 2.5, 2.5, 1.5, 2.5, 2.5]", f"OFF_PLINTH = [v * {K} for v in (2.5, 2.5, 2.5, 1.5, 2.5, 2.5)]")
sub("POCKET = (96.3, 18.9, 4.0, 1.2)", f"POCKET = (96 * {K} + .3, 18.6 * {K} + .3, 4.0 * {K}, 0.82)")          # plate 52.8 x 10.23, 0.15 gap per side
sub("SLOT = dict(x=112.75, L=100.4, y0=-71.2, y1=-64.8, depth=10.2)", f"SLOT = dict(x=CX, L=55.4, y0=-71 * {K} - .2, y1=-71 * {K} + 4.2, depth=6.2)")   # tab 55 x 4 x 6, 0.2 gap per side
exec(compile(s, "base55", "exec"))
o = base; me = o.data; me.calc_loop_triangles(); V = np.array([o.matrix_world @ v.co for v in me.vertices]) if False else np.array([tuple(v.co + LOC) for v in me.vertices]); T = np.array([t.vertices[:] for t in me.loop_triangles])
V = V - [CX, (V[:, 1].min() + V[:, 1].max()) / 2, Z0]; a = V[T]; n = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
rec = np.zeros(len(T), np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")])); rec["n"] = n; rec["v"] = a.reshape(-1, 9)
open(R + "STL/Size55/Base/NPMixUp55_Base.stl", "wb").write(b"\0" * 80 + np.uint32(len(T)).tobytes() + rec.tobytes())
print("STL size", np.ptp(V, axis=0).round(2)); bpy.ops.wm.save_as_mainfile(filepath=R + "Blender/NPMixUp_Size55.blend")
