import bpy,bmesh,numpy as np,json
x=bpy.data.objects['PlushDog'];x.data=bpy.data.meshes[x['seat_filled_surface_mesh']].copy();x['seat_boolean_report']='Eye and nose cuts undone; clean filled surface restored'
o=bpy.data.objects['PlushNose'];bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();bm.normal_update()
w=np.array([(o.matrix_world@v.co)[:] for v in bm.verts]);n=np.array([.01191,.91359,-.40647]);n/=np.linalg.norm(n);v=n@w.T
sharp=[e for e in bm.edges if e.is_manifold and e.calc_face_angle()>np.deg2rad(28)]
print('NOSE',len(w),'normal depth range',v.min(),v.max(),'percentiles',np.percentile(v,[0,10,50,90,95,99,100]))
print('sharp',len(sharp),'bounds',w.min(0),w.max(0))
areas=sorted(bm.faces,key=lambda f:f.calc_area(),reverse=True)
for f in areas[:8]:print('face',len(f.verts),'normal',list(o.matrix_world.to_3x3().inverted().transposed()@f.normal),'area',f.calc_area()*347.499176**2)
np.savez(r'D:\Blender\blender-mcp\scratch\nose_outline_source.npz',w=w,edges=np.array([[v.index for v in e.verts] for e in bm.edges]),sharp=np.array([[v.index for v in e.verts] for e in sharp]),n=n,M=np.array(o.matrix_world))
bm.free()
