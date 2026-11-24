import bpy,bmesh,numpy as np
h=bpy.data.objects['PlushDog'];s=np.load(r'D:\Blender\blender-mcp\scratch\under_nose_patch_source.npz');bm=bmesh.new();bm.from_mesh(h.data);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table();fs={bm.faces[int(i)] for i in s['faces']};clips=[]
for e in bm.edges:
 if not all(f in fs for f in e.link_faces):continue
 a,b=[v.index for v in e.verts];za=s['w'][a,2];zb=s['w'][b,2]
 if (za<211.4)!=(zb<211.4):
  t=(211.4-za)/(zb-za);p=s['w'][a]+t*(s['w'][b]-s['w'][a]);clips.append((a if za<211.4 else b,p))
np.savez(r'D:\Blender\blender-mcp\scratch\under_nose_fixed_segments.npz',lower=np.array([c[0] for c in clips]),world=np.array([c[1] for c in clips]));bm.free();print('clipped lower groove/skin constraints',len(clips))
