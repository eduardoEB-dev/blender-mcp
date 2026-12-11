"""Replace load_svg (from 'def load_svg(path):' through the first '    g = None') in a cup_append.py copy.
Usage: python -I patch_load_svg.py <cup_append.py copy> <load_svg_new.txt>"""
import sys
p, new = sys.argv[1], open(sys.argv[2], encoding="utf-8").read()
s = open(p, encoding="utf-8").read()
if "potrace <g transform" in s: sys.exit("ALREADY PATCHED")
i = s.index("def load_svg(path):"); j = s.index("    g = None\n", i) + len("    g = None\n")
open(p, "w", encoding="utf-8", newline="\n").write(s[:i] + new + s[j:])
print("PATCHED", p)
