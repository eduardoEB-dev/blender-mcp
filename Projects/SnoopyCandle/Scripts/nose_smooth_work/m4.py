import bpy, numpy as np, bmesh
o=bpy.data.objects["V5_PlushNose"]; mw=o.matrix_world
fr=np.load(r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\nose_smooth_work\frame.npy"); n=fr[9:12]; d0=fr[12]
V=np.array([mw@v.co for v in o.data.vertices]); dv=V@n-d0
bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
m3=mw.to_3x3()
for f in bm.faces:
    nn=np.array(m3@f.normal); c=np.array(mw@f.calc_center_median())
    if nn@n<-0.999 and abs(c@n-d0-0.235)<0.05:
        print("negface", [ (round(dv[v.index],3)) for v in f.verts], c.round(2))
print("verts d> 0.01:", (dv>0.01).sum(), "d in(-0.3,-0.01):",((dv<-0.01)&(dv>-0.3)).sum())
# connected flat region: faces with |n-dot|>0.999 and centers at d0
flat=[f for f in bm.faces if abs(np.array(m3@f.normal)@n-1)<1e-3 and abs(np.array(mw@f.calc_center_median())@n-d0)<0.02]
fv=set(v.index for f in flat for v in f.verts)
print("flat faces",len(flat),"verts",len(fv))
