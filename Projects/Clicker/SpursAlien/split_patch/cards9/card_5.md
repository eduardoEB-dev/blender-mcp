CARD 5 - clicker3d_blender.py: cut the head pocket into the cap. Prev: card 4. Next: card 6.

File: G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\clicker3d_blender.py ~line 208-209, now:
B.socket_cut(cap, J, z0)
B.clean(cap); B.finalize(cap)                         # topology final from here on: slots follow polygon order
INSERT between those two lines:
HD = J.get("head")
if HD:                                                # --separate: shallow pocket in the cap top, the part's flat chin sits in it (glued)
    B.boolean(cap, B.slab("Head pocket", HD["pocket"], HD["z_cut"], HD["z_pad"] + 0.5))
    print(f"BL head pocket: {HD['z_pad'] - HD['z_cut']:.1f} deep, cap open edges {B.open_edges(cap)}")

CHECK: python -m py_compile "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\clicker3d_blender.py" -> no output.
