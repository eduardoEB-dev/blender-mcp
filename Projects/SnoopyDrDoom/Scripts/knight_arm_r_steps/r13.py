import numpy as np
SC='D:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/'
PICK_KEY='arm_r_circle'
exec(open(SC+'knight_arm_circle.py').read())
lc=bpy.context.view_layer.layer_collection.children['Work'];lc.hide_viewport=False
S=bpy.data.objects['_S'];cw,R,r=circle_frame();M=to_world_mat(cw,R)
Dk=prism('_D',M,r+.0,-0.6,0.0);C=copy_obj(S,'_C','Work');bpy.context.view_layer.update()
bool_apply(C,Dk,'DIFFERENCE');print(len(C.data.vertices),health(C),len(islands(C)))
m=C.data;V=np.zeros(len(m.vertices)*3);m.vertices.foreach_get('co',V);V=V.reshape(-1,3)
m.calc_loop_triangles();F=np.zeros(len(m.loop_triangles)*3,int);m.loop_triangles.foreach_get('vertices',F);F=F.reshape(-1,3)
np.savez(SP+'/c6.npz',V=V,F=F)
lc.hide_viewport=True
