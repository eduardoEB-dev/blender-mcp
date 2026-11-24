import bpy, bmesh
s = bpy.context.scene
print("UNITS", s.unit_settings.system, s.unit_settings.scale_length, s.unit_settings.length_unit)
for c in bpy.data.collections:
    print("COLL", c.name, [o.name for o in c.objects])
for o in bpy.data.objects:
    info = ""
    if o.type == "MESH":
        bm = bmesh.new(); bm.from_mesh(o.data)
        info = f"v={len(bm.verts)} f={len(bm.faces)} nonmanifold={sum(not e.is_manifold for e in bm.edges)} mats={[m.name for m in o.data.materials if m]} mods={[m.type for m in o.modifiers]}"
    print("OBJ", o.name, o.type, "loc", tuple(round(v,3) for v in o.location), "rot", tuple(round(v,3) for v in o.rotation_euler), "scale", tuple(round(v,3) for v in o.scale), "dims", tuple(round(v,3) for v in o.dimensions), info)
