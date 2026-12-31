"""blender -b x.blend --python 4_hash.py -- out.json : one hash per object (mesh, matrix, materials, visibility)"""
import bpy,sys,json,hashlib,numpy as np
r={}
for o in bpy.data.objects:
    h=hashlib.sha256(repr(([list(x) for x in o.matrix_world],o.type,o.hide_viewport,o.hide_render,[m.name if m else None for m in o.material_slots.values()] if 0 else [s.name for s in o.material_slots],[c.name for c in o.users_collection])).encode())
    if o.type=="MESH":
        m=o.data; a=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get("co",a); b=np.empty(len(m.loops),np.int32); m.loops.foreach_get("vertex_index",b); c=np.empty(len(m.polygons),np.int32); m.polygons.foreach_get("loop_total",c); d=np.empty(len(m.polygons),np.int32); m.polygons.foreach_get("material_index",d)
        for x in(a,b,c,d): h.update(x.tobytes())
    r[o.name]=h.hexdigest()
json.dump(r,open(sys.argv[-1],"w"))
