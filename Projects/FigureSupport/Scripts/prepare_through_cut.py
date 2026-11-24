from pathlib import Path

folder = Path(__file__).parent
code = (folder / 'engrave_bases.py').read_text()
code = code.replace('Peanuts Bases - Engraved', 'Peanuts Bases - Through Cut')
code = code.replace("'_Engraved'", "'_ThroughCut'")
code = code.replace('Peanuts_Bases_Engraved.blend', 'Peanuts_Bases_ThroughCut.blend')
code = code.replace('engraved_dimensions.json', 'through_cut_dimensions.json')
code = code.replace('3.2 + (world.z-low.z) * 1.1/(high.z-low.z)', '-1 + (world.z-low.z) * 6/(high.z-low.z)')
code = code.replace('PEANUTS recessed 0.8 mm', 'PEANUTS through cut')
code = code.replace("obj['engraving_depth_mm'] = 0.8", "obj['engraving_depth_mm'] = 4.0\n    obj['lettering_style'] = 'Through cut with 1.2 mm counter bridges'")
code = code.replace("'engraving_depth_mm':0.8", "'engraving_depth_mm':4.0")
code = code.replace("bpy.ops.object.select_all(action='DESELECT')\nfor obj in curves:", """# Identify enclosed counters (P and A) before converting the SVG.
counter_bridges = []
for curve in curves:
    if len(curve.data.splines) > 1:
        bounds = []
        for spline in curve.data.splines:
            points = [curve.matrix_world @ p.co for p in spline.bezier_points]
            if not points:
                points = [curve.matrix_world @ Vector(p.co[:3]) for p in spline.points]
            lo = Vector(tuple(min(p[i] for p in points) for i in range(3)))
            hi = Vector(tuple(max(p[i] for p in points) for i in range(3)))
            bounds.append((lo, hi))
        bounds.sort(key=lambda b:(b[1].x-b[0].x)*(b[1].y-b[0].y), reverse=True)
        for lo, hi in bounds[1:]:
            counter_bridges.append((bounds[0][0].x, (lo.x+hi.x)/2, (lo.y+hi.y)/2))
bpy.ops.object.select_all(action='DESELECT')
for obj in curves:""")
code = code.replace("    bm = bmesh.new(); bm.from_mesh(obj.data)\n    volume_before", """    # Leave a short solid bridge connecting each enclosed letter center.
    for outer_x, inner_x, bridge_y in counter_bridges:
        factor = logo_width/(high.x-low.x)
        left = obj.location.x + (outer_x-(low.x+high.x)/2)*factor - 1
        right = obj.location.x + (inner_x-(low.x+high.x)/2)*factor
        y = center_y + (bridge_y-(low.y+high.y)/2)*factor
        bpy.ops.mesh.primitive_cube_add(size=1, location=((left+right)/2,y,2))
        bridge = bpy.context.object
        bridge.dimensions = (right-left,1.2,8)
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        bpy.context.view_layer.objects.active = cutter
        mod = cutter.modifiers.new('Counter bridge', 'BOOLEAN')
        mod.operation = 'DIFFERENCE'; mod.solver = 'EXACT'; mod.object = bridge
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(bridge, do_unlink=True)
    bm = bmesh.new(); bm.from_mesh(obj.data)
    volume_before""")
code = code.replace("    volume_after = abs(bm.calc_volume()); bm.free()", """    volume_after = abs(bm.calc_volume())
    remaining = set(bm.verts)
    components = 0
    while remaining:
        components += 1
        pending = [remaining.pop()]
        while pending:
            v = pending.pop()
            for e in v.link_edges:
                other = e.other_vert(v)
                if other in remaining:
                    remaining.remove(other); pending.append(other)
    bm.free()
    if components != 1:
        raise RuntimeError(f'{obj.name}: {components} disconnected parts')""")
code = code.replace("bpy.data.objects.remove(template, do_unlink=True)", """bpy.data.objects.remove(template, do_unlink=True)
engraved = bpy.data.collections.get('Peanuts Bases - Engraved')
if engraved:
    for previous in engraved.objects:
        previous.hide_set(True); previous.hide_render = True""")
(folder / 'through_cut_bases.py').write_text(code)
