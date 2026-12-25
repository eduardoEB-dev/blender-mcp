from pathlib import Path
p=Path(__file__).with_name('test_self_intersect.py')
s=p.read_text().replace('import bpy','import bpy\nimport numpy as np',1)
s=s.replace('got = {k: r[k] for k in ("crossing", "overlap")}','got = {k: r[k] for k in expect}')
i=s.index('    emit({"ok": all')
s=s[:i]+'''    mk("degenerate", [(0, 0, 0), (1, 0, 0), (2, 0, 0)], [(0, 1, 2)])
    case("isolated collinear triangle", res(q(objects=["degenerate"]), "degenerate"),
         {"degenerate_triangles": 1, "status": "UNVERIFIED", "crossing": 0})
    mk("nonmanifold", [(0, 0, 0), (1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1)],
       [(0, 1, 2), (1, 0, 3), (0, 1, 4)])
    case("three faces on one edge, no crossing", res(q(objects=["nonmanifold"]), "nonmanifold"),
         {"crossing": 0, "overlap": 0, "ambiguous": 0})
    unit = np.array([(0, 0, 0), (1, 0, 0), (0, 1, 0)], dtype=float)
    ids = np.arange(3)
    pairs = [
        ("coincident opposite winding", unit, unit[::-1], ids, ids[::-1], 1e-5, "overlap"),
        ("shared vertex coplanar overlap", unit, unit * .5, ids, np.array([0, 3, 4]), 1e-5, "overlap"),
        ("shared vertex opposite coplanar wedges", unit, -unit, ids, np.array([0, 3, 4]), 1e-5, "neighbour"),
        ("coarse weld merges distinct parallel faces", unit, unit + [0, 0, .01], ids, ids, 1e-5, "ambiguous"),
        ("degenerate candidate pair", unit, unit[[0, 1, 1]], ids, ids[[0, 1, 1]], 1e-5, "ambiguous"),
        ("ChubbyBeagle repeated weld ID with nonzero raw area",
         np.array([[453.8021240234375, -56.05607604980469, 165.8225555419922],
                   [454.06671142578125, -56.26087188720703, 165.63609313964844],
                   [454.06671142578125, -56.26085662841797, 165.63612365722656]]),
         np.array([[453.8021240234375, -56.05607604980469, 165.8225555419922],
                   [454.06671142578125, -56.26085662841797, 165.63612365722656],
                   [454.06671142578125, -56.260841369628906, 165.63612365722656]]),
         np.array([44389, 44525, 44526]), np.array([44389, 44526, 44526]),
         3.3190454525809974e-5, "ambiguous"),
    ]
    for name, a, b, sa, sb, tol, expected in pairs:
        got = si.classify(a, b, sa, sb, tol)
        reverse = si.classify(b, a, sb, sa, tol)
        cases.append({"case": name, "ok": got == reverse == expected,
                      "got": got, "reverse": reverse, "expect": expected})

'''+s[i:]
p.write_text(s)
