"""points of head_new.npz into V5_Head (same mesh). in.blend -- out.blend"""
import bpy,sys,numpy as np
o=bpy.data.objects["V5_Head"]; c=np.load("head_new.npz")["c"]; M=np.array(o.matrix_world.inverted()); assert len(c)==len(o.data.vertices); o.data.vertices.foreach_set("co",(c@M[:3,:3].T+M[:3,3]).ravel()); o.data.update()
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1],compress=False,copy=True); print("[ WROTE")
