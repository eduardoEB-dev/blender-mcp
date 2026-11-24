import bpy,bmesh,numpy as np
s=np.load(r'D:\Blender\blender-mcp\scratch\eye_side_adjustment.npz');src=np.load(r'D:\Blender\blender-mcp\scratch\EyeL_black_side_source.npz');n=src['n'];o=bpy.data.objects['EyeL_black'];backup=bpy.data.objects['EyeL_black_SIDE_BACKUP'];o.data=backup.data.copy();bpy.data.objects['EyeR_black'].data=bpy.data.objects['EyeR_black_SIDE_BACKUP'].data.copy()
bm=bmesh.new();bm.from_mesh(backup.data);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table();bm.normal_update();M=o.matrix_world.to_3x3().inverted().transposed()
fs=set()
for f in bm.faces:
 norm=(M@f.normal).normalized()
 if all(s['closest'][v.index]<.12 for v in f.verts) and not all((o.matrix_world@v.co).dot(__import__('mathutils').Vector(n))>float((src['w']@n).max())-.003 for v in f.verts):fs.add(f)
bd=[e for e in bm.edges if sum(f in fs for f in e.link_faces)==1]
ad={}
for e in bd:
 a,b=e.verts;ad.setdefault(a,[]).append(b);ad.setdefault(b,[]).append(a)
from collections import Counter
print('wallfaces',len(fs),'bd',len(bd),'degree',dict(Counter(map(len,ad.values()))))
remaining=set(ad);comps=[]
while remaining:
 seen={next(iter(remaining))};stack=list(seen)
 while stack:
  for v in ad[stack.pop()]:
   if v not in seen:seen.add(v);stack.append(v)
 remaining-=seen;comps.append(seen)
print('boundary comps',[(len(c),min((o.matrix_world@v.co).dot(__import__('mathutils').Vector(n)) for v in c),max((o.matrix_world@v.co).dot(__import__('mathutils').Vector(n)) for v in c)) for c in comps])
np.savez(r'D:\Blender\blender-mcp\scratch\eye_wall_patch_source.npz',faces=np.array([f.index for f in fs]),boundary=np.array([[v.index for v in e.verts] for e in bd]))
bm.free()
