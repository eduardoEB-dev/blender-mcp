import bpy, numpy as np, ast
p=np.array(ast.literal_eval(bpy.context.window_manager.clipboard))
o=bpy.data.objects['_TEMP_HeadPlane']; z=(o.matrix_world @ o.data.vertices[0].co).z
d=p[:,2]-z; i=np.abs(d).argmax()
print('n',len(p),'planeZ',z,'far',p[i].tolist(),'d',d[i],'min d',d.min(),'max d',d.max(),'mean',d.mean())
print('xrange',p[:,0].min(),p[:,0].max(),'y',p[:,1].min(),p[:,1].max())
