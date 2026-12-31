CARD 7 - clicker3d_blender.py: head pocket probes. Prev: card 6. Next: card 8.

File: G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\clicker3d_blender.py (~line 385, inside the "if HD:" block card 6 added), now:
    head.location.z = _capz_loc; B.link(head, asm); head.hide_render = True
INSERT right AFTER that line (same 4-space indent, still inside "if HD:"):
    bpy.context.view_layer.update()
    po = cap_top if cap_top is not None else cap
    hx, hy = HD["c"]
    ok &= B.probe("head pocket", po, (hx, hy, (HD["z_cut"] + HD["z_pad"]) / 2 + _capz_loc), False)
    ok &= B.probe("head pocket floor", po, (hx, hy, HD["z_cut"] - 0.3 + _capz_loc), True)
    hz = min((head.matrix_world @ v.co).z for v in head.data.vertices)
    print(f"@@ probe head on pocket floor: z {hz:.3f} vs {HD['z_cut'] + _capz_loc:.3f} {'OK' if abs(hz - HD['z_cut'] - _capz_loc) < 0.02 else 'FAIL'}")

CHECK: python -m py_compile "<same file>" -> no output.
