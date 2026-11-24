import bpy, numpy as np
c=np.array([234.296,2.686])
for nm in ['HatCuff','_SC_Piece','_SC_Rest']:
    o=bpy.data.objects[nm]; me=o.data; n=len(me.vertices)
    co=np.empty(n*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    M=np.array(o.matrix_world); W=co@M[:3,:3].T+M[:3,3]
    r=np.hypot(*(W[:,:2]-c).T)
    m=(r<62)&(W[:,2]>300)
    print(nm, m.sum(), W[:,2].max())
    if nm=='_SC_Rest':
        nn=np.empty(n*3); me.vertices.foreach_get('normal',nn)
        np.save('D:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/rim_bevel_work/hat_n.npy',nn.reshape(-1,3)@np.linalg.inv(M[:3,:3]))
        print(M)
