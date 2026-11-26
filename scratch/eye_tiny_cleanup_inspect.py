import bpy,bmesh,numpy as np
src=bpy.data.objects['EyeL_black'];bm=bmesh.new();bm.from_mesh(src.data);bm.verts.ensure_lookup_table();a=np.load(r'G:\Blender\blender-mcp\scratch\eye_side_adjustment.npz');p=np.load(r'G:\Blender\blender-mcp\scratch\eye_wall_loops.npz');ss=bmesh.new();ss.from_mesh(bpy.data.objects['EyeL_black_SIDE_BACKUP'].data);ss.faces.ensure_lookup_table();ids={v.index for i in p['faces'] for v in ss.faces[int(i)].verts};ss.free();bmesh.ops.remove_doubles(bm,verts=[bm.verts[i] for i in ids],dist=.0001/347.499176)
bad=[e for e in bm.edges if not e.is_manifold];print('bad edges',len(bad),'valence',__import__('collections').Counter(len(e.link_faces) for e in bad))
for e in bad[:10]:print('bad',e.calc_length()*347.499176,'faceareas',[f.calc_area()*347.499176**2 for f in e.link_faces])
bm.free()
