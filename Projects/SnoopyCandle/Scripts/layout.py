# Step 1: proportion blockout (guides only, not print geometry) in collection "Layout".
import bpy

C = "Layout"


def ellipsoid(name, loc, size, color):
    clear_obj(name)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1, location=loc)
    o = bpy.context.active_object; o.name = name; o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    return link(o, C, color)


def cone(name, z0, h, r0, r1, color, y=0):
    clear_obj(name)
    bpy.ops.mesh.primitive_cone_add(vertices=96, radius1=r0, radius2=r1, depth=h, location=(0, y, z0 + h / 2))
    o = bpy.context.active_object; o.name = name
    return link(o, C, color)


# candle jar (ghost) + bowl
cone("L_Jar", OVERALL_H - POCKET_DEPTH, JAR_H, JAR_D / 2, JAR_D / 2, (1, 0.95, 0.8, 1), y=BOWL_Y)
cone("L_Bowl", BOWL_Z, BOWL_H, BOWL_BOT_R, BOWL_TOP_R, "red", y=BOWL_Y)

# head: skull + muzzle, flat top cut at BOWL_Z
skull = ellipsoid("L_Skull", (0, SKULL_Y, 138), (HEAD_W, 120, 104), "white")
muz = ellipsoid("L_Muzzle", (0, HEAD_CY - 18, 124), (108, 124, 76), "white")
for o in (skull, muz):
    b = o.modifiers.new("cut", 'BOOLEAN'); b.operation = 'DIFFERENCE'
cutter = cone("L_HeadCut", BOWL_Z, 80, 150, 150, (0, 0, 0, 0))
cutter.hide_render = True; cutter.display_type = 'WIRE'; cutter.hide_set(True)   # boolean helper only
skull.modifiers["cut"].object = cutter; muz.modifiers["cut"].object = cutter
ellipsoid("L_Nose", (0, SKULL_Y - 100.5 * HEAD_SCALE, HEAD_BOT_Z + 36 * HEAD_SCALE), (30, 20, 25), "black")   # round nose on snout tip
for s in (-1, 1):   # big teardrop ears, head+ears ~152 = 1.13 x bowl bottom
    ellipsoid(f"L_Ear{'LR'[s > 0]}", (s * 57, SKULL_Y + 17 * HEAD_SCALE, HEAD_BOT_Z + 40 * HEAD_SCALE), (22, 79, 126), "black")

# collar + neck
cone("L_Collar", COLLAR_Z0, COLLAR_H, COLLAR_R, COLLAR_R, "red", y=SKULL_Y)   # on spin axis
cone("L_Neck", COLLAR_Z0 - 10, 25, NECK_R, NECK_R, "white", y=SKULL_Y)

# body (pear), feet forward, footprint guide
ellipsoid("L_Body", (0, 15, 28), (BODY_W, 126, 66), "white")   # top under collar (guide)
for s in (-1, 1):
    ellipsoid(f"L_Foot{'LR'[s > 0]}", (s * 50, -48, 24), (66, 74, 48), "white")
    ellipsoid(f"L_Arm{'LR'[s > 0]}", (s * 64, -12, 36), (26, 32, 48), "white")
ellipsoid("L_Tail", (0, 84, 16), (24, 42, 22), "white")
ellipsoid("L_Spot", (0, 73, 34), (44, 14, 36), "black")   # centered on back
fp = cone("L_Footprint", 0, 0.5, 1, 1, "guide")
fp.scale = (BASE_W / 2, BASE_D / 2, 1)

# body guides superseded by Ref_Body (proportion ref) until body step
for n in ("L_Body", "L_FootL", "L_FootR", "L_ArmL", "L_ArmR", "L_Tail", "L_Spot"):
    bpy.data.objects[n].hide_set(True); bpy.data.objects[n].hide_render = True
print("layout ok")
