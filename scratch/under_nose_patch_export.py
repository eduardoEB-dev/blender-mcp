import bpy,bmesh,numpy as np
h=bpy.data.objects['PlushDog'];s=np.load(r'G:\Blender\blender-mcp\scratch\under_nose_patch_source.npz');faces=set(int(i) for i in s['faces']);me=bpy.data.objects['head_UNDER_NOSE_BACKUP'].data;me.calc_loop_triangles();tris=np.array([t.vertices[:] for t in me.loop_triangles if t.polygon_index in faces]);bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table();fs={bm.faces[i] for i in faces};patchverts={v.index for f in fs for v in f.verts};keepedges=[]
for e in bm.edges:
 if all(f in fs for f in e.link_faces) and all((h.matrix_world@v.co).z<211.4 for v in e.verts):keepedges.append([v.index for v in e.verts])
np.savez(r'G:\Blender\blender-mcp\scratch\under_nose_patch_detail.npz',tri=tris,verts=np.array(sorted(patchverts)),keepedges=np.array(keepedges));bm.free();print('patch vertices',len(patchverts),'triangles',len(tris),'fixed lower edges',len(keepedges))
