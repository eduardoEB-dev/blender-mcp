CARD 15 - one SUPPORTS line, split = no supports. Prev: card 14. Next: card 16 (test).

Now wrong: split run prints "SUPPORTS: ON (tree) for the cap (overhang 2688 ...)". User decision: split = NO supports.
Allowed: clicker3d.py ~306-308 only (SUP + its print).
- split (SPLIT_Z is not None): parse "BL overhang top (\d+) mm2, bottom (\d+)" from out.
  SUP = (a.supports == "on"). print ONE line: "SUPPORTS: off (split), overhang top <t> bottom <b> mm2"
  (if a.supports == "on": "SUPPORTS: ON (tree, --supports on), overhang top <t> bottom <b> mm2")
  if t > 40 or b > 40: print "WARNING: split half overhang top <t> bottom <b> mm2 (> 40)".
  ov = t + b (keeps the json/report field).
- none: old code unchanged.
CHECK: py_compile.
Append FIXLOG.md: "card 15 DONE: <lines> | check: <result>". Then next card.
