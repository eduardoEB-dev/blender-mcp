import bpy,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(r'D:\Blender\blender-mcp\Projects\SnoopyCandle')
d=np.load(root/'Scripts/brim_original_loft.npz')
print('keys',list(d.keys()))
anchor=np.array([240.71409606933594,0,0])
def transform(v):return (v-anchor-np.array([0,0,80]))*1.5+anchor
for key in ['brim_V','hat_V','rul_T','rul_B']:
 v=d[key];print(key,v.shape,'original bounds',np.c_[v.min(0),v.max(0)].tolist())
 if key=='brim_V':
  V=transform(v);F=d['brim_F'];bv=BVHTree.FromPolygons(V.tolist(),F.tolist(),all_triangles=True)
  for p in [(199.3288,-52.2416,266.5467),(199.7182,-9.0609,270.3534),(301.7883,23.9,267.528),(300.4982,29.1798,274.3233)]:
   q,n,idx,dist=bv.find_nearest(Vector(p));print('original crescent distance',p,dist,'inside', (Vector(p)-q).dot(n)<0)
  me=bpy.data.meshes.new('_ProtectedBrimOriginal');me.from_pydata(V.tolist(),[],F.tolist());me.update()
  ob=bpy.data.objects.new('_ProtectedBrimOriginal',me);bpy.context.scene.collection.objects.link(ob);ob.hide_set(True);ob.hide_render=True
