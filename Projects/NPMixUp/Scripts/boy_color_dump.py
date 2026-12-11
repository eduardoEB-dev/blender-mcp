"""NP6_Elf (before RibbonClip) -> Work/boy_color_in.npz: V world mm, T tris, UV per corner, + basecolor texture png. Run via bx.py."""
import bpy, numpy as np
W = "G:/Blender/blender-mcp/Projects/NPMixUp/Work/"
o = bpy.data.objects["NP6_Elf"]; me = o.data; me.calc_loop_triangles(); n = len(me.vertices); t = len(me.loop_triangles)
c = np.empty(n * 3); me.vertices.foreach_get("co", c); M = np.array(o.matrix_world); V = c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
T = np.empty(t * 3, "i4"); me.loop_triangles.foreach_get("vertices", T); L = np.empty(t * 3, "i4"); me.loop_triangles.foreach_get("loops", L)
P = np.empty(t, "i4"); me.loop_triangles.foreach_get("polygon_index", P)
u = np.empty(len(me.loops) * 2, "f4"); me.uv_layers[0].data.foreach_get("uv", u); UV = u.reshape(-1, 2)[L].reshape(-1, 3, 2)
np.savez(W + "boy_color_in.npz", V=V, T=T.reshape(-1, 3), UV=UV.astype("f4"), P=P, npoly=len(me.polygons))
im = bpy.data.images["elf_boy_character_3d_model_basecolor.jpg"]; a = np.empty(im.size[0] * im.size[1] * 4, "f4"); im.pixels.foreach_get(a)
np.save(W + "boy_tex.npy", (a.reshape(im.size[1], im.size[0], 4)[:, :, :3] * 255).round().astype("u1"))   # row 0 = v 0
print("tris", t, "polys", len(me.polygons), "cs", im.colorspace_settings.name, "uv", UV.min(0), UV.max(0))
