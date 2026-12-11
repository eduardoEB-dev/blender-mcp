p = r'G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\v1\Work\paint_dev\paint_image.py'
s = open(p,'r',encoding='utf-8').read()

old = '''def _decode_nibble(h):
        # Bambu TriangleSelector: hex read backwards, one nibble per node
        nib = [int(c, 16) for c in reversed(h.lower().replace("x", ""))]
        out, i = set(), 0
        while i < len(nib):
            n = nib[i]; i += 1
            if n & 3: continue
            s = n >> 2
            if s == 3 and i < len(nib):
                s = 3 + nib[i]; i += 1
            out.add(s)
        return out
'''
new = '''def _decode_nibble(h):
        # Bambu TriangleSelector: hex read backwards, one nibble per node
        nib = [int(c, 16) for c in reversed(h.lower().replace("x", ""))]
        out, i = set(), 0
        while i < len(nib):
            n = nib[i]; i += 1
            if n & 3: continue
            s = n >> 2
            if s == 3 and i < len(nib):
                s = 3 + nib[i]; i += 1
            out.add(s)
        return out
'''
# fix: change `actual = {_decode_nibble(code)}` to `actual = _decode_nibble(code)`
old2 = "actual = {_decode_nibble(code)}"
new2 = "actual = _decode_nibble(code)"
assert old2 in s, "marker not found"
s = s.replace(old2, new2)
open(p,'w',encoding='utf-8').write(s)
print("fixed actual = _decode_nibble(code)")
