"""NP7_Backing_Girl only (boy + machine not touched); needs Work/girl_machine_backing.json. Run via bx.py."""
import bpy
h = {o.name: o.hide_get() for o in bpy.data.objects}
s = open("G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/machine_build_backing.py", encoding="utf-8").read(); k = '(("boy", "NP7_Backing_Boy"), ("girl", "NP7_Backing_Girl"))'; assert k in s
exec(compile(s.replace(k, '(("girl", "NP7_Backing_Girl"),)'), "machine_build_backing", "exec"), {})
