import bpy, bmesh, numpy as np
P='D:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/rim_bevel_work/'
o=bpy.data.objects['_SC_Rest']; D=np.load(P+'hat_fillet.npz'); V,F=D['V'],D['F']
M=np.array(o.matrix_world); L=(V-M[:3,3])@np.linalg.inv(M[:3,:3]).T
me=bpy.data.meshes.new(o.name); me.vertices.add(len(L)); me.vertices.foreach_set('co',L.ravel())
me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel().astype(np.int32))
me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,3,dtype=np.int32)); me.update()
for mat in o.data.materials: me.materials.append(mat)
old=o.data; o.data=me; bpy.data.meshes.remove(old)
bm=bmesh.new(); bm.from_mesh(me); bad=sum(not e.is_manifold for e in bm.edges); vol=abs(bm.calc_volume())*o.matrix_world.to_scale()[0]**3; bm.free()
print(len(me.vertices),'bad',bad,'vol',round(vol,1))
bpy.data.objects['_SC_Rest'].data.shade_flat()
