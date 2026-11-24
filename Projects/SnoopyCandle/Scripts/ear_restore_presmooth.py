# Restore EAR mesh from Blender/PreSmooth/<EAR>_presmooth.stl (world coords), welding by exact position.
import bpy, numpy as np, struct, bmesh
EAR=globals()['EAR']; p=rf"D:\Blender\blender-mcp\Projects\SnoopyCandle\Blender\PreSmooth\{EAR}_presmooth.stl"
raw=open(p,'rb').read()
if raw[:5]==b'solid' and b'facet' in raw[:300]:
    import re; tri=np.array(re.findall(rb'vertex\s+(\S+)\s+(\S+)\s+(\S+)',raw),float).reshape(-1,3,3)
else:
    n=struct.unpack('<I',raw[80:84])[0]; a=np.frombuffer(raw[84:84+n*50],dtype=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')])); tri=a['v'].astype(float)
pts=tri.reshape(-1,3); u,inv=np.unique(pts,axis=0,return_inverse=True); f=inv.reshape(-1,3)
o=bpy.data.objects[EAR]; Mi=np.array(o.matrix_world.inverted()); loc=u@Mi[:3,:3].T+Mi[:3,3]
me=bpy.data.meshes.new(EAR); me.from_pydata(loc.tolist(),[],f.tolist()); me.update()
old=o.data; o.data=me; assert o.data==me; bpy.data.meshes.remove(old)
bm=bmesh.new(); bm.from_mesh(me); print(EAR,'restored verts',len(me.vertices),'tris',len(f),'bad',sum(not e.is_manifold for e in bm.edges)); bm.free()
