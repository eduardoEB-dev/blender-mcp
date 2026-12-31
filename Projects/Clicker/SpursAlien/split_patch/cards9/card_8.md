CARD 8 - clicker3d_blender.py: head into the 3MF records, render copies, section preview. Prev: card 7. Next: card 9.

File: G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\clicker3d_blender.py

A) ~line 449-450, now (end of the badge record loop):
    rr = B.part_record(o, "Badge", col); rr["name"] = nm_; recs.append(rr)
B.place_print(recs)
INSERT between those two lines:
if head is not None:                                  # own 3MF object "Head" = plate 3, upright
    nm, vol, sh = B.bm_stats(head); dg = B.degenerate(head)
    print(f"@@ part Head: tris {len(head.data.polygons)} vol {vol:.1f} mm3 shells {sh} nonmanifold {nm} degenerate {dg}")
    if len(head_paint) != len(head.data.polygons): raise SystemExit("ERROR: head triangles changed after painting (runner bug)")
    recs.append(B.part_record(head, "Head", J["base_color"], paint=head_paint))

B) ~line 472-473, now (end of the per-color cap copies loop):
    B.set_mat(oc, FIL[s - 1], HEX[FIL[s - 1]]); copies.append(oc)
# split mode: the full pre-split cap was only a probe object - drop it from the scene
INSERT between those two lines:
if head is not None:                                  # per-color render copies "Head <Color>" (assembled, on the cap)
    for s in sorted(set(head_paint)):
        bm = bmesh.new(); bm.from_mesh(head.data); bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[f for i, f in enumerate(bm.faces) if head_paint[i] != s], context="FACES")
        m2 = bpy.data.meshes.new(f"Head {FIL[s - 1]}"); bm.to_mesh(m2); bm.free()
        oc = bpy.data.objects.new(f"Head {FIL[s - 1]}", m2); B.link(oc, asm); oc.matrix_world = head.matrix_world.copy()
        B.set_mat(oc, FIL[s - 1], HEX[FIL[s - 1]]); copies.append(oc)

C) ~line 536, now:
cut = B.section_copy(([bot, top] if cap_top is not None else [cap]) + [body] + prox, J["center"][1])
Change to:
cut = B.section_copy(([bot, top] if cap_top is not None else [cap]) + ([head] if head is not None else []) + [body] + prox, J["center"][1])

CHECK: python -m py_compile "<same file>" -> no output.
