# safe_tri(b): triangulate bmesh w/o duplicate edges (STL weld -> non-manifold edge w/ >2 faces).
# Quad/ngon is risky if two of its non-adjacent verts already share an edge or another face (that face's triangulation
# could make the same diagonal) -> poke it (new center vert, fan can't duplicate edges); rest BEAUTY. Returns (#poked, #multi).
def safe_tri(b):
    def risky(f):
        vs, fe = set(f.verts), set(f.edges)
        if any(e not in fe and e.other_vert(v) in vs for v in f.verts for e in v.link_edges): return True
        for g in {g for v in f.verts for g in v.link_faces} - {f}:
            sh = vs & set(g.verts)
            if len(sh) > 2 or (len(sh) == 2 and not any(set(e.verts) == sh for e in f.edges)): return True
        return False
    for _ in range(3):
        rf = [f for f in b.faces if len(f.verts) > 3 and risky(f)]
        if not rf: break
        bmesh.ops.poke(b, faces=rf, center_mode='MEAN_WEIGHTED')
    bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 3], quad_method='BEAUTY', ngon_method='BEAUTY')
    return len(rf), sum(1 for e in b.edges if len(e.link_faces) > 2)
