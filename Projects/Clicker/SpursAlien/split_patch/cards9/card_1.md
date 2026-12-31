CARD 1 - clicker3d.py: --separate argument + pass it to Blender prep. Prev: none. Next: card 2.

File: G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\clicker3d.py

A) ~line 48, now:
ap.add_argument("--badge-color", default="Black", help="badge letter color (a cap color name; plate = body color)")
ADD this line right AFTER it:
ap.add_argument("--separate", help='3D: model object (name part, e.g. "Alien Head") printed as its own part (plate 3), chin glued into a shallow pocket in the cap top')

B) ~line 66, now (end of the prep json.dump):
           "height_mm": a.height_mm, "max_tris": a.max_tris}, open(jp, "w"))
Change to:
           "height_mm": a.height_mm, "max_tris": a.max_tris, "separate": [a.separate] if a.separate else []}, open(jp, "w"))

CHECK: python -m py_compile "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\clicker3d.py" -> no output.
