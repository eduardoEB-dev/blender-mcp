import bpy,bmesh,numpy as np
s=np.load(r'D:\Blender\blender-mcp\scratch\eye_wall_patch_source.npz');o=bpy.data.objects['EyeL_black'];bm=bmesh.new();bm.from_mesh(bpy.data.objects['EyeL_black_SIDE_BACKUP'].data);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table();fs={bm.faces[int(i)] for i in s['faces']}
ad={}
for a,b in s['boundary']:ad.setdefault(int(a),[]).append(int(b));ad.setdefault(int(b),[]).append(int(a))
remaining=set(ad);loops=[]
while remaining:
 seed=next(iter(remaining));loop=[seed];prev=-1
 while True:
  nxt=next(v for v in ad[loop[-1]] if v!=prev)
  if nxt==seed:break
  prev=loop[-1];loop.append(nxt)
 remaining-=set(loop);loops.append(loop)
small=next(l for l in loops if len(l)==3)
fs.update(f for f in bm.faces if all(v.index in small for v in f.verts))
loops=[l for l in loops if len(l)>3];n=np.load(r'D:\Blender\blender-mcp\scratch\EyeL_black_side_source.npz')['n'];loops.sort(key=lambda l:np.mean([(o.matrix_world@bm.verts[i].co).dot(__import__('mathutils').Vector(n)) for i in l]))
np.savez(r'D:\Blender\blender-mcp\scratch\eye_wall_loops.npz',faces=np.array([f.index for f in fs]),front=loops[0],back=loops[1]);bm.free();print('clean annulus',len(fs),'front',len(loops[0]),'back',len(loops[1]))
