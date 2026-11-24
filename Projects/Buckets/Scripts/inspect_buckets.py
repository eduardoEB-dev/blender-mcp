import bpy

for obj in bpy.data.objects:
    print("=" * 60)
    print("OBJECT:", obj.name, "type:", obj.type)
    print("  location:", tuple(obj.location))
    print("  rotation_euler:", tuple(obj.rotation_euler))
    print("  scale:", tuple(obj.scale))
    print("  dimensions:", tuple(obj.dimensions))
    if obj.parent:
        print("  parent:", obj.parent.name)
    print("  modifiers:", [(m.name, m.type) for m in obj.modifiers])
    if obj.type == 'MESH':
        me = obj.data
        print("  mesh:", me.name, "verts:", len(me.vertices), "edges:", len(me.edges), "polys:", len(me.polygons))
        print("  vertex_groups:", [vg.name for vg in obj.vertex_groups])
        # bounding box in local space
        bbox = [tuple(v) for v in obj.bound_box]
        xs = [v[0] for v in bbox]; ys = [v[1] for v in bbox]; zs = [v[2] for v in bbox]
        print("  local bbox min:", (min(xs), min(ys), min(zs)), "max:", (max(xs), max(ys), max(zs)))
