import bpy,numpy as np,sys
from mathutils import Vector
def W(o):
    m=o.data; v=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',v); v=v.reshape(-1,3)
    M=np.array(o.matrix_world); return v@M[:3,:3].T+M[:3,3]
D=bpy.data.objects
f=W(D['V5_PlushFeet']); b=W(D['V5_Body']); h=W(D['_TMP_Hat_GreenCurve'])
np.savez('g.npz',feet=f,body=b,hat=h)
