CARD 14 - overhang in PRINT orientation. Prev: card 13. Next: card 15.

Now wrong: label says "bot as-built, top flipped" = backwards; top 1478 / bottom 1210 (bottom = the one-piece number).
Allowed: clicker3d_blender.py "def _ov_bot" / "def _ov_top" block (~315-340). --split none path: keep _ov_bot(cap) EXACTLY (must stay ~1210).
Split only, use WORLD coords (halves are at assembled height after card 12):
- top half: prints as assembled, split face on bed. zs_t = min world z of top.
  count face if normal.z < -0.7071 and center z > zs_t + 0.3
- bottom half: prints FLIPPED, split face on bed. zs_b = max world z of bot.
  down-facing after flip = normal.z > +0.7071 BEFORE flip. count face if normal.z > 0.7071 and center z < zs_b - 0.3
  (socket roof faces down before flip -> up after flip -> not counted automatically)
- print "BL overhang top <t> mm2, bottom <b> mm2 (print orientation: top as assembled, bottom flipped)" and total line as now.
Expect: both halves much smaller than 1210 (saucer split at widest). Report numbers, don't tune.
CHECK: py_compile.
Append FIXLOG.md: "card 14 DONE: <lines> | check: <result>". Then next card.
