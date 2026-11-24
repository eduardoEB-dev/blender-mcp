import bpy,bmesh,numpy as np
h=bpy.data.objects['PlushDog'];source=bpy.data.objects['head_UNDER_NOSE_BACKUP'];s=np.load(r'D:\Blender\blender-mcp\scratch\under_nose_patch_source.npz');bm=bmesh.new();bm.from_mesh(source.data);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table();bm.normal_update();fs={bm.faces[int(i)] for i in s['faces']};N=h.matrix_world.to_3x3().inverted().transposed();keep=[];clips=[];pins=set()
for e in bm.edges:
 if len(e.link_faces)!=2 or not all(f in fs for f in e.link_faces):continue
 a,b=[v.index for v in e.verts];mid=(s['w'][a]+s['w'][b])*.5
 if abs(mid[0]-242.86794281)>1.5:continue
 faces=sorted(e.link_faces,key=lambda f:(h.matrix_world@f.calc_center_median()).x);nl=(N@faces[0].normal).normalized();nr=(N@faces[1].normal).normalized()
 if not (nl.x>.05 and nr.x<-.05 and nl.y<-.1 and nr.y<-.1):continue
 za,zb=s['w'][[a,b],2]
 if za<211.4 and zb<211.4:keep.append([a,b]);pins.update([a,b])
 elif (za<211.4)!=(zb<211.4):
  t=(211.4-za)/(zb-za);p=s['w'][a]+t*(s['w'][b]-s['w'][a]);lo=a if za<211.4 else b;clips.append((lo,p));pins.add(lo)
print('actual lower crease edges',keep,'crossing',len(clips),'pinned source vertices',[(i,s['w'][i].round(3).tolist()) for i in pins])
d=np.load(r'D:\Blender\blender-mcp\scratch\under_nose_patch_detail.npz');np.savez(r'D:\Blender\blender-mcp\scratch\under_nose_patch_detail.npz',tri=d['tri'],verts=d['verts'],keepedges=np.array(keep,dtype=int).reshape(-1,2),creasepins=np.array(sorted(pins),dtype=int))
np.savez(r'D:\Blender\blender-mcp\scratch\under_nose_fixed_segments.npz',lower=np.array([c[0] for c in clips],dtype=int),world=np.array([c[1] for c in clips]).reshape(-1,3));bm.free()
