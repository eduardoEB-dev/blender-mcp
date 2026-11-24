import bpy, bmesh, math
o=bpy.data.objects['_SC_Rest_Rebuild']; mw=o.matrix_world; C=(234.3045,2.6945); ZT=298.0
bm=bmesh.new(); bm.from_mesh(o.data)
def sel(v,h):
    p=mw@v.co; a=math.degrees(math.atan2(p.y-C[1],p.x-C[0])); r=math.hypot(p.x-C[0],p.y-C[1])
    return abs(p.z-ZT)<h and -138<a<44 and r>55
vs=[v for v in bm.verts if sel(v,0.6)]
for it in range(15):
    bmesh.ops.smooth_vert(bm,verts=vs,factor=0.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
fs=list({f for v in vs for f in v.link_faces})
bmesh.ops.beautify_fill(bm,faces=fs,edges=list({e for f in fs for e in f.edges}))
nm=sum(1 for e in bm.edges if not e.is_manifold)
bm.to_mesh(o.data); o.data.update(); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
print('relaxed verts',len(vs),'nonmanifold',nm)
