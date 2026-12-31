CARD 4 - clicker3d.py: head supports + plate 3 "Head" in the 3MF + build.json. Prev: card 3. Next: card 5.

File: G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\clicker3d.py

A) ~line 378, now:
    print(f"SUPPORTS: {'ON (tree)' if SUP else 'off'} for the cap (overhang {ov:.0f} mm2{', --supports ' + a.supports if a.supports != 'auto' else ', auto: on above 40'})")
if a.dry_run:
INSERT between those two lines:
SUP_H = False
if HEAD:
    oh = int(re.search(r"BL head overhang (\d+)", out).group(1))
    SUP_H = a.supports == "on" or (a.supports == "auto" and oh > 40)
    print(f"SUPPORTS head: {'ON (tree)' if SUP_H else 'off'} (overhang {oh} mm2, prints upright on its flat chin, plate 3)")

B) ~line 403, now:
groups = [("Cap", [i for i, p in enumerate(parts, 1) if p["object"] == "Cap"], "Cap"),
          ("Body", [i for i, p in enumerate(parts, 1) if p["object"] == "Body"], "Body")]
Change the 2nd line to:
          ("Body", [i for i, p in enumerate(parts, 1) if p["object"] == "Body"], "Body")] + (
         [("Head", [i for i, p in enumerate(parts, 1) if p["object"] == "Head"], "Head")] if HEAD else [])

C) ~line 407-408, now:
sets = {f"{BASE} - Cap": C.support_on(FIL.index(BODYC) + 1) if SUP else dict(C.NOSUP), f"{BASE} - Body": dict(C.NOSUP)}
outs = C.optimize(seed, OUT, BASE, a.printers, ["0.4"], sets, len(FIL), a.force, C.SUPPORT_GLOBAL if SUP else None)
Change to:
sets = {f"{BASE} - Cap": C.support_on(FIL.index(BODYC) + 1) if SUP else dict(C.NOSUP), f"{BASE} - Body": dict(C.NOSUP)}
if HEAD: sets[f"{BASE} - Head"] = C.support_on(FIL.index(BODYC) + 1) if SUP_H else dict(C.NOSUP)
outs = C.optimize(seed, OUT, BASE, a.printers, ["0.4"], sets, len(FIL), a.force, C.SUPPORT_GLOBAL if SUP or SUP_H else None)

D) ~line 413-416 (build.json), now:
           "badge": a.badge,
           "assign": dict([(f"Cap {n}", i + 1) for i, n in enumerate(FIL)] + [("Body", FIL.index(BODYC) + 1)]
                          + ([("Badge", FIL.index(BODYC) + 1), ("Badge Text", FIL.index(a.badge_color) + 1)] if BADGE else [])),
Change to:
           "badge": a.badge, "separate": a.separate, "head_supports": SUP_H,
           "assign": dict([(f"Cap {n}", i + 1) for i, n in enumerate(FIL)] + [("Body", FIL.index(BODYC) + 1)]
                          + ([("Badge", FIL.index(BODYC) + 1), ("Badge Text", FIL.index(a.badge_color) + 1)] if BADGE else [])
                          + ([(f"Head {n}", i + 1) for i, n in enumerate(FIL)] if HEAD else [])),

CHECK: python -m py_compile "<same file>" -> no output.
