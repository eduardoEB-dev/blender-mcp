import bpy,hashlib,numpy as np
for o in sorted(bpy.data.objects,key=lambda o:o.name):
    h="-";n=0
    if o.type=="MESH":
        m=o.data;a=np.empty(len(m.vertices)*3,"f");m.vertices.foreach_get("co",a);l=np.empty(len(m.loops),"i");m.loops.foreach_get("vertex_index",l);h=hashlib.md5(a.tobytes()+l.tobytes()).hexdigest()[:10];n=len(m.polygons)
    print("[",o.name,o.type,n,h,[round(x,4) for r in o.matrix_world for x in r][:12],len(o.modifiers),o.hide_render)
