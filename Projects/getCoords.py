import bpy, bmesh
obj = bpy.context.active_object
bm = bmesh.from_edit_mesh(obj.data)

# Extract coordinates of selected vertices
selected_coords = [list(obj.matrix_world @ v.co) for v in bm.verts if v.select]

# Use Blender's native window manager to copy to clipboard instead of tkinter
bpy.context.window_manager.clipboard = str(selected_coords)

print(f"Successfully copied {len(selected_coords)} vertex locations to your clipboard!")
