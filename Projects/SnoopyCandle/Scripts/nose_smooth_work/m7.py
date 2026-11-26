import bpy, bmesh, numpy as np
WD=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\nose_smooth_work"
pl=np.load(WD+r"\plane.npy"); n=pl[:3]; d0=pl[3]
for name in ["V5_PlushNose","_TMP_V5_PlushNose_BackSmooth","PlushNose"]:
    o=bpy.data.objects[name]; bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
    # components
    seen=set(); comps=[]
    for v in bm.verts:
        if v in seen: continue
        st=[v]; seen.add(v); c=[]
        while st:
            x=st.pop(); c.append(x)
            for e in x.link_edges:
                y=e.other_vert(x)
                if y not in seen: seen.add(y); st.append(y)
        comps.append(c)
    print(name,"verts",len(bm.verts),"comps",[len(c) for c in comps][:10],"vol",round(bm.calc_volume(signed=True),2))
    if name=="PlushNose": continue
    for c in comps:
        if len(c)<200:
            P=np.array([list(v.co) for v in c]); print("  small comp d range",(P@n-d0).min().round(3),(P@n-d0).max().round(3), "x",P[:,0].min().round(2),P[:,0].max().round(2))
    bm.free()
