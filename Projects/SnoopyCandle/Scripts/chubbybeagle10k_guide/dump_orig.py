import bpy, numpy as np
o=bpy.data.objects['ChubbyBeagle_FULL_ORIGINAL_Scaled']; me=o.data; M=np.array(o.matrix_world)
v=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
rng=np.random.default_rng(0); s=v[rng.choice(len(v),min(len(v),300000),replace=False)]
np.savez_compressed(r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/chubbybeagle10k_guide/orig_pts.npz',v=s,M=M,n=len(v))
print('ORIG verts',len(v),'bbox',v.min(0).round(2),v.max(0).round(2),'hide',o.hide_get())
