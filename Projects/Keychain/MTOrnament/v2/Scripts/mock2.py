import bpy, json, sys
P = json.load(open(r"G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\v2\Scripts\place.json"))
bpy.data.objects["Bow"].location = P["Bow"]["loc"]; bpy.data.objects["School"].location = (P["School"]["loc"][0], -12, P["School"]["loc"][2])
for n in ("Base", "Bow", "School"): bpy.data.objects[n].hide_render = False
a = sys.argv[:sys.argv.index("--") + 1]; b = sys.argv[sys.argv.index("--") + 1]
sys.argv = a + [b, r"G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\Renders\2026-12-14_school-ribbon", "Base,Bow,School", "front", "mock_"]
exec(open(r"G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\v2\Scripts\render_views.py").read())
