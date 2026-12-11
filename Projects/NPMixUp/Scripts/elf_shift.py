"""Both elves -> home spot turned elf_rot deg CCW (front view) round elf_pivot + moved elf_dx / elf_dz (Scripts/placement.json). Home = where boy_ / tripo_elf_cut.py put them (XL 38, z 88), kept in o["home_loc"]; safe to run again. Elf colour scripts + Work/*_elf_* data stay in HOME coordinates:
before re-dumping elf colours run with `HOME = 1` as line 1, afterwards run again without it. A freshly rebuilt elf has no home_loc -> its current spot = home. Run via bx.py."""
import bpy, json, math, numpy as np
from mathutils import Matrix, Vector
J = json.load(open("G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/placement.json")); home = globals().get("HOME", 0)
px, pz = J["elf_pivot"]; M = Matrix.Identity(4) if home else Matrix.Translation((px + J["elf_dx"], 0, pz + J["elf_dz"])) @ Matrix.Rotation(-math.radians(J["elf_rot"]), 4, "Y") @ Matrix.Translation((-px, 0, -pz))
for n in ("NP5_Elf", "NP6_Elf"):
    o = bpy.data.objects[n]
    if "home_loc" not in o:
        l = o.location.copy(); l.x = o.get("home_x", l.x); o["home_loc"] = list(l)
        if "home_x" in o: del o["home_x"]
    o.matrix_world = M @ Matrix.Translation(Vector(o["home_loc"])) @ Matrix.Diagonal((*o.scale, 1)); bpy.context.view_layer.update()
    me = o.data; n_ = len(me.vertices); c = np.empty(n_ * 3, "f4"); at = me.attributes.get("home_co")      # right sleeve tucked in (world x, placement.json "sleeve") so it does not cut the machine's lower pipe; untouched verts kept in "home_co"
    if at is None: me.vertices.foreach_get("co", c); at = me.attributes.new("home_co", "FLOAT_VECTOR", "POINT"); at.data.foreach_set("vector", c)
    at.data.foreach_get("vector", c); c = c.reshape(-1, 3).astype(float)
    if not home:
        Q = np.array(o.matrix_world); S = J["sleeve"]; t = lambda v: np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1)); w = c @ Q[:3, :3].T + Q[:3, 3]
        w[:, 0] -= S["girl" if n == "NP5_Elf" else "boy"] * t((w[:, 0] - S["x0"]) / (S["x1"] - S["x0"])) * t((S["z1"] - w[:, 2]) / (S["z1"] - S["z0"])); c = (w - Q[:3, 3]) @ np.linalg.inv(Q[:3, :3]).T
    me.vertices.foreach_set("co", c.astype("f4").ravel()); me.update()
    W = [o.matrix_world @ v.co for v in o.data.vertices]; print(n, "home", [round(v, 2) for v in o["home_loc"]], "now", [(round(min(v[i] for v in W), 1), round(max(v[i] for v in W), 1)) for i in range(3)])
