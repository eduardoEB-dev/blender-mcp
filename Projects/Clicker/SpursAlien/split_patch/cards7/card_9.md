CARD 9 - hide the top half like the bottom half. Prev: card 8. Next: card 10.

Bug: saved .blend has CapSplit_T VISIBLE in 'Scene Collection' (CapSplit_B is hidden in 'Assembled'). The render step then fails on it.
File: clicker3d_blender.py ~391-393, the block:
if cap_top is not None:
    co = bpy.data.objects.get("Cap")
    if co: bpy.data.objects.remove(co, do_unlink=True)
Allowed: add these 3 lines at the END of that block (same 4-space indent):
    for _c in list(top.users_collection): _c.objects.unlink(top)
    asm.objects.link(top)
    top.hide_render = True
CHECK: py_compile. Then delete G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_test_build and run the card 4 python line again,
log to G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\cards7\run_build3.txt. grep: "@@ part" check_3mf "SETTINGS OK" Saved ERROR Traceback FAIL.
Append FIXLOG.md "card 9 DONE | check: <grep lines>". Then STOP, tell user (Claude checks the .blend again).
