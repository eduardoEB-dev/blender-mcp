import bpy, sys
exec(open(r"G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\v2\Scripts\place_mock.py").read())
sys.argv = sys.argv[:sys.argv.index("--")+1] + [sys.argv[sys.argv.index("--")+1], r"G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\Renders\2026-12-14_v2-import", "Base,Bow", "front,side,oblique", "mock_"]
exec(open(r"G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\v2\Scripts\render_views.py").read())
