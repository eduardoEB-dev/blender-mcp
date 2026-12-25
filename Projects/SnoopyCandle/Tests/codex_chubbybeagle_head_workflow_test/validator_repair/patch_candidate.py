from pathlib import Path
p=Path(__file__).with_name('self_intersect.py')
s=p.read_text()
s=s.replace('  neighbour - adjacent triangles meeting only at their shared vertex/edge (not counted).',
'''  neighbour - adjacent triangles meeting only at their shared vertex/edge (not counted).
  ambiguous - a pair contains a degenerate triangle or a collapsed weld signature whose
              geometric test did not establish a crossing or overlap.''')
s=s.replace('Vertices closer than `weld` count as shared, so unwelded seams are not reported as crossings.', 'Weld IDs use floor-quantized coordinate cells of width `weld`. Close points across a cell boundary can retain distinct IDs.')
s=s.replace('    if c == "contact" and len(set(sa.tolist()) & set(sb.tolist())):', '''    collapsed = len(set(sa)) < 3 or len(set(sb)) < 3
    if collapsed:
        # Repeated IDs do not define a vertex-to-vertex correspondence. Test the
        # original coordinates without snapping those vertices to either plane.
        c = _classify(a, b, np.arange(3), np.arange(3, 6), tol)
        return c if c in ("crossing", "overlap") else "ambiguous"
    c = _classify(a, b, sa, sb, tol)
    if c == "contact" and len(set(sa.tolist()) & set(sb.tolist())):''').replace('    c = _classify(a, b, sa, sb, tol)\n    collapsed', '    collapsed',1)
s=s.replace('return "none"  # degenerate triangle: qa_check reports those','return "ambiguous"')
s=s.replace('    for i, s in enumerate(sa):','    if k == 3:\n        if np.any(np.abs(da) > tol) or np.any(np.abs(db) > tol):\n            return "ambiguous"\n        return "overlap" if _tri2d_overlap(a, b, na, tol) else "ambiguous"\n    for i, s in enumerate(sa):',1)
s=s.replace('    if k >= 3:\n        return "overlap"\n','')
s=s.replace('    pairs = []\n    for i in range(len(triA)):\n        P = coA[triA[i]]','''    points_a = coA[triA]
    points_b = points_a if same else coB[triB]
    lo_b, hi_b = points_b.min(axis=1), points_b.max(axis=1)
    pairs = []
    candidate_count = 0
    for i, P in enumerate(points_a):''')
s=s.replace('''        for _, _, j, _ in tB.find_nearest_range(Vector(cen.tolist()), r):
            if same and j <= i:
                continue
            pairs.append((i, j))
    counts = {"crossing": 0, "overlap": 0, "contact": 0}''','''        candidates = [j for _, _, j, _ in tB.find_nearest_range(Vector(cen.tolist()), r)
                      if not same or j > i]
        candidate_count += len(candidates)
        if candidates:
            js = np.asarray(candidates)
            close = ((hi_b[js] + tol >= P.min(axis=0)) &
                     (lo_b[js] - tol <= P.max(axis=0))).all(axis=1)
            pairs.extend((i, int(j)) for j in js[close])
    counts = {"crossing": 0, "overlap": 0, "contact": 0, "ambiguous": 0}''')
s=s.replace('    return {"candidate_pairs": len(pairs), **counts, **({"by_tag": tags} if tags else {}), "pairs": listed}', '''    def degenerate_count(points):
        normals = np.cross(points[:, 1] - points[:, 0], points[:, 2] - points[:, 0])
        return int(np.count_nonzero(~normals.any(axis=1)))

    def collapsed_count(ids, triangles):
        welded = np.sort(ids[triangles], axis=1)
        return int(np.count_nonzero((welded[:, 1:] == welded[:, :-1]).any(axis=1)))

    degenerate = degenerate_count(points_a)
    collapsed = collapsed_count(idA, triA)
    if not same:
        degenerate += degenerate_count(points_b)
        collapsed += collapsed_count(idB, triB)
    return {"candidate_pairs": candidate_count, "classified_pairs": len(pairs), **counts,
            "degenerate_triangles": degenerate, "weld_collapsed_triangles": collapsed,
            **({"by_tag": tags} if tags else {}), "pairs": listed}''')
s=s.replace('        r.update({"triangles": int(len(tri)), "tol": t, "weld": w,\n                  "pass": r["crossing"] == 0 and r["overlap"] == 0})','''        defects = r["crossing"] or r["overlap"]
        uncertain = r["ambiguous"] or r["degenerate_triangles"] or r["weld_collapsed_triangles"]
        status = "FAIL" if defects else "UNVERIFIED" if uncertain else "PASS"
        r.update({"triangles": int(len(tri)), "tol": t, "weld": w,
                  "status": status, "pass": status == "PASS"})''')
p.write_text(s)
