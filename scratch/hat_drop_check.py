import bpy,bmesh,json,numpy as np
obj=bpy.data.objects['_SC_Rest_Rebuild'];print('scale',list(obj.scale));bm=bmesh.new();bm.from_mesh(obj.data);M=obj.matrix_world
areas=np.array([f.calc_area() for f in bm.faces]);print('area',np.percentile(areas,[0, .1,1,50]).tolist());tiny=[f for f in bm.faces if f.calc_area()<1e-10];print('tinyworldbb',np.min([tuple(M@v.co) for f in tiny for v in f.verts],axis=0).tolist(),np.max([tuple(M@v.co) for f in tiny for v in f.verts],axis=0).tolist());bm.free()
