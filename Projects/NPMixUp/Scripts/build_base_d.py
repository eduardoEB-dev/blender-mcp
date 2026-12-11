"""Step D: drop tiny loose shells (slivers from the cut) on NP_Base / NP_Body."""
import bpy, bmesh
for name in ("NP_Base", "NP_Body"):
    o = bpy.data.objects[name]; bm = bmesh.new(); bm.from_mesh(o.data)
    seen = set(); shells = []
    for f in bm.faces:
        if f.index in seen: continue
        stack = [f]; comp = []; seen.add(f.index)
        while stack:
            x = stack.pop(); comp.append(x)
            for e in x.edges:
                for g in e.link_faces:
                    if g.index not in seen: seen.add(g.index); stack.append(g)
        vol = abs(sum(t.calc_area() * 0 for t in comp))
        vs = {v for t in comp for v in t.verts}
        xs = [v.co.x for v in vs]; ys = [v.co.y for v in vs]; zs = [v.co.z for v in vs]
        shells.append((len(comp), (max(xs)-min(xs), max(ys)-min(ys), max(zs)-min(zs)), comp))
    shells.sort(key=lambda s: -s[0])
    print(name, "shells", len(shells), [(n, tuple(round(d, 1) for d in dd)) for n, dd, _ in shells[:8]])
    kill = [f for n, dd, comp in shells[1:] if min(dd) < 1.5 or n < 200 for f in comp]
    bmesh.ops.delete(bm, geom=list(set(kill)), context="FACES")
    bm.to_mesh(o.data); o.data.update(); bm.free()
    print(name, "removed faces", len(set(kill)))
