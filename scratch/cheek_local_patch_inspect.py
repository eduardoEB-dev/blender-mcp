import bpy,bmesh,numpy as np
h=bpy.data.objects['PlushDog'];source=bpy.data.objects['head_CHEEK_BACKUP'];s=np.load(r'D:\Blender\blender-mcp\scratch\cheek_triangle_source.npz');a=np.load(r'D:\Blender\blender-mcp\scratch\cheek_triangle_adjustment.npz');bm=bmesh.new();bm.from_mesh(source.data);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table();seeds=set(int(i) for i in a['ids']);fs={f for f in bm.faces if any(v.index in seeds for v in f.verts)};bd=[e for e in bm.edges if sum(f in fs for f in e.link_faces)==1];ad={}
for e in bd:
 i,j=[v.index for v in e.verts];ad.setdefault(i,[]).append(j);ad.setdefault(j,[]).append(i)
print('patch faces',len(fs),'boundary edges',len(bd),'degrees',__import__('collections').Counter(map(len,ad.values())))
loop=[next(iter(ad))];prev=-1
while True:
 nxt=next(v for v in ad[loop[-1]] if v!=prev)
 if nxt==loop[0]:break
 prev=loop[-1];loop.append(nxt)
assert len(loop)==len(ad),'Multiple boundary loops'
np.savez(r'D:\Blender\blender-mcp\scratch\cheek_local_patch_source.npz',faces=np.array([f.index for f in fs]),loop=loop,vertices=np.array(sorted({v.index for f in fs for v in f.verts})));bm.free();print('source patch exported')
