CARD 10 - clicker3d_blender.py: head mesh arrives open (PREP decimation splits seams) -> weld, then voxel remesh fallback. Prev: card 9 (FAIL: 1272 open edges). Next: card 11.

File: G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\clicker3d_blender.py ~line 376, grep for this ONE line, now:
    if B.open_edges(head): raise SystemExit(f"ERROR: --separate part has {B.open_edges(head)} open edges (needs a closed mesh)")
REPLACE that one line with (4 spaces = inside "if HD:"):
    oe = B.open_edges(head)
    if oe:                                            # PREP decimation splits seams: weld first (keeps shape)
        bm = bmesh.new(); bm.from_mesh(head.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-3); bm.to_mesh(head.data); bm.free(); head.data.update()
        print(f"BL head had {oe} open edges -> weld 0.001 mm, now open {B.open_edges(head)}")
    if B.open_edges(head):                            # still open: voxel remesh like the model
        oe = B.open_edges(head)
        m = head.modifiers.new("v", "REMESH"); m.mode = "VOXEL"; m.voxel_size = J["voxel"]
        with bpy.context.temp_override(object=head, active_object=head): bpy.ops.object.modifier_apply(modifier=m.name)
        sp = B.drop_specks(head)
        print(f"BL head had {oe} open edges -> voxel remesh {J['voxel']} mm ({len(head.data.polygons)} faces, {sp} specks dropped), now open {B.open_edges(head)}")
        if B.open_edges(head): raise SystemExit(f"ERROR: --separate part still has {B.open_edges(head)} open edges after remesh")

Next line after your paste must still be:
    B.boolean(head, B.slab("head below", J["big_box"], HD["z_cut"] - 500.0, HD["z_cut"], "#000000"))

CHECK: python -m py_compile "<same file>" -> no output. grep -c "BL head had" "<same file>" -> 2.
