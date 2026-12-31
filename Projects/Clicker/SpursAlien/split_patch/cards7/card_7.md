CARD 7 - one render object per color named "Cap <Color>". Prev: card 6. Next: card 8.

Bug: split mode names the render copies "Cap Bot<Color>" / "Cap Top<Color>"; the render step only knows "Cap <Color>" -> "no color for".
File: clicker3d_blender.py, the render-copies loop ~380-389 (starts "for s in sorted(set().union(*cap_pain)):", ends "copies.append(oc)").
Allowed: replace ONLY that loop (keep its 4-space indent level) with:
for s in sorted(set().union(*cap_pain)):
    pcs = []
    for so, paint, tag in ([(cap, slots, "")] if cap_top is None else
                           [(bot, slots_bot, "Bot"), (top, slots_top, "Top")]):
        if s not in paint: continue
        bm = bmesh.new(); bm.from_mesh(so.data)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[f for i, f in enumerate(bm.faces) if paint[i] != s], context="FACES")
        m2 = bpy.data.meshes.new(f"Cap {FIL[s - 1]}{tag}"); bm.to_mesh(m2); bm.free()
        oc = bpy.data.objects.new(f"Cap {FIL[s - 1]}{tag}", m2); B.link(oc, asm); oc.matrix_world = so.matrix_world.copy()
        pcs.append(oc)
    oc = pcs[0]
    if len(pcs) > 1:
        with bpy.context.temp_override(active_object=oc, selected_editable_objects=pcs):
            bpy.ops.object.join()
    oc.name = f"Cap {FIL[s - 1]}"; oc.data.name = oc.name
    B.set_mat(oc, FIL[s - 1], HEX[FIL[s - 1]]); copies.append(oc)
Do NOT change the split preview loop (~428) except card 6's rename.
CHECK: py_compile.
