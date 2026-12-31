CARD 2 - put the halves side by side on plate 1. Prev: card 1. Next: card 3.

File: clicker3d.py, section "5. 3MF" ~323, right AFTER the line that loads mesh.json (parts = mesh["parts"]) and BEFORE groups = [...].
Allowed: insert these lines only (4-space indents as shown):
if any(p["object"] in ("CapB", "CapT") for p in parts):
    for key, sgn in (("CapB", -1), ("CapT", 1)):
        rs = [p for p in parts if p["object"] == key]
        xs = [v[0] for r in rs for v in r["vertices"]]
        dx = sgn * ((max(xs) - min(xs)) / 2 + 4.0)
        for r in rs:
            r["vertices"] = [[x + dx, y, z] for x, y, z in r["vertices"]]
            r["object"] = "Cap"
Do NOT change groups, sets, assign or anything else.
CHECK: python -I -m py_compile on the file.
