import bpy,bmesh,json
o=bpy.data.objects["Original_DogKnight"]; M=o.matrix_world
bm=bmesh.new(); bm.from_mesh(o.data); bm.edges.ensure_lookup_table()
def nxt(e,l):
    # l = loop of e's only face, l.vert -> l.link_loop_next.vert ; continue at v=end
    v=l.link_loop_next.vert
    # rotate around v: from loop l.link_loop_next (starts at v) go to radial
    ln=l.link_loop_next
    while True:
        ed=ln.edge
        if ed.is_boundary: return ed,ln
        # cross to other face over edge ln.edge... we want edge before: use ln.link_loop_radial_next.link_loop_next
        r=ln.link_loop_radial_next
        ln=r.link_loop_next
done=set(); loops=[]
for e in bm.edges:
    if not e.is_boundary or e.index in done: continue
    l=e.link_loops[0]; seq=[]
    cur_e,cur_l=e,l
    while cur_e.index not in done:
        done.add(cur_e.index); seq.append(list(M@cur_l.vert.co)+[cur_l.vert.index])
        cur_e,cur_l=nxt(cur_e,cur_l)
    loops.append(seq)
json.dump(loops,open(r"C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/60f3cfc1-8f49-4aaa-8220-d45937c3a35b/scratchpad/loops.json","w"))
print([len(s) for s in loops])
