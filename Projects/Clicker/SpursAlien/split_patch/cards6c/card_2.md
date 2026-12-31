CARD 2 - one SUPPORTS line (fix 5b)
File: clicker3d.py, grep "SUPPORTS:" (~291-292).
- split: ONE line "SUPPORTS: off (split), overhang top <n> bottom <n> mm2" (parse "BL overhang top/bottom").
  Either half > 40 -> also print "WARNING: split half overhang".
- none: the old line only ("SUPPORTS: ... for the cap (overhang <n> mm2 ...)").
CHECK: py_compile. grep shows the two prints are in an if/else, never both.
