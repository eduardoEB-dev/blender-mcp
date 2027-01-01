import bpy
print('FILE',repr(bpy.data.filepath),'dirty',bpy.data.is_dirty,'mode',bpy.context.mode,'n',len(bpy.data.objects))
print('VIS',[o.name for o in bpy.data.objects if o.visible_get()][:60])
o=bpy.data.objects.get('TMP_UpperBody')
if o:
    import json,bmesh
    from mathutils.kdtree import KDTree
    from collections import Counter
    d=json.load(open(r'G:\Blender\blender-mcp\Projects\BeagleCape\Scripts\shoulder_r\arm_wrap_sel.json'))
    print('KEYS',{k:(len(v) if hasattr(v,'__len__') else v) for k,v in d.items()})
    co=d.get('co') or d.get('world') or next(v for k,v in d.items() if k!='idx' and isinstance(v,list) and isinstance(v[0],list) and len(v[0])==3)
    bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bm.verts.ensure_lookup_table()
    kd=KDTree(len(bm.verts)); [kd.insert(v.co,v.index) for v in bm.verts]; kd.balance()
    h=[kd.find(c) for c in co]; print('MATCH max dist',max(x[2] for x in h),'unique',len({x[1] for x in h}))
    S={x[1] for x in h}
    F=[f for f in bm.faces if all(v.index in S for v in f.verts)]; print('faces all-sel',len(F),'faces touching',sum(any(v.index in S for v in f.verts) for f in bm.faces))
    # islands
    seen=set(); isl=[]
    for v in bm.verts:
        if v.index in seen: continue
        st=[v]; seen.add(v.index); c=[]
        while st:
            a=st.pop(); c.append(a.index)
            for e in a.link_edges:
                b=e.other_vert(a)
                if b.index not in seen: seen.add(b.index); st.append(b)
        isl.append((len(c),sum(i in S for i in c)))
    print('ISLANDS size,sel',sorted(isl,reverse=True)[:12])
    print('OPEN edges',sum(e.is_boundary for e in bm.edges),'nonman',sum(len(e.link_faces)>2 for e in bm.edges)); bm.free()
