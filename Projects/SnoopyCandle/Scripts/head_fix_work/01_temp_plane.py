import bpy
cx,cy=231.85,10.76; h=(305.5-158.2)/2+25.4; z=265.95+0.01
name='_TEMP_HeadPlane'
if name in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[name])
me=bpy.data.meshes.new(name)
me.from_pydata([(cx-h,cy-h,z),(cx+h,cy-h,z),(cx+h,cy+h,z),(cx-h,cy+h,z)],[],[(0,1,2,3)])
o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
mat=bpy.data.materials.get(name) or bpy.data.materials.new(name)
mat.diffuse_color=(0.1,0.6,1.0,0.5); mat.use_nodes=True
b=mat.node_tree.nodes.get('Principled BSDF')
if b: b.inputs['Base Color'].default_value=(0.1,0.6,1.0,1); b.inputs['Alpha'].default_value=0.5
try: mat.surface_render_method='BLENDED'
except: mat.blend_method='BLEND'
me.materials.append(mat); o.show_wire=True
print(o.name,'side %.1f'%(2*h),'z',z, 'x %.1f..%.1f y %.1f..%.1f'%(cx-h,cx+h,cy-h,cy+h))
