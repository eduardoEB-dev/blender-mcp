def comps_info(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    seen=set(); res=[]
    for f in bm.faces:
        if f in seen: continue
        st=[f]; seen.add(f); c=[]
        while st:
            g=st.pop(); c.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in seen: seen.add(h); st.append(h)
        vol=sum(h.calc_center_median().dot(h.normal)*h.calc_area() for h in c)/3
        cen=sum((h.calc_center_median() for h in c), c[0].calc_center_median()*0)/len(c)
        res.append((abs(vol),len(c),tuple(round(x,1) for x in cen),[h.index for h in c]))
    bm.free(); res.sort(key=lambda r:-r[0]); return res
