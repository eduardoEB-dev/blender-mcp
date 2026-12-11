import io

path = r"G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\v1\Work\paint_dev\paint_image.py"
data = io.open(path, "rb").read()

old = b"""def _decode_nibble(h):
        h = h.lower().replace("x", "")
        if len(h) == 1:
            return int(h, 16) >> 2
        n0 = int(h[1], 16) >> 2
        n1 = int(h[0], 16) >> 2
        return n0 if n0 else n1"""
# CRLF variant
old_crlf = old.replace(b"\n", b"\r\n")
new_crlf = b"""def _decode_nibble(h):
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
        return out""".replace(b"\n", b"\r\n")

if old_crlf in data:
    data = data.replace(old_crlf, new_crlf, 1)
    print("patched OK (CRLF)")
elif old in data:
    data = data.replace(old, new_crlf.replace(b"\r\n", b"\n"), 1)
    print("patched OK (LF)")
else:
    print("ERROR: old block not found")
    raise SystemExit(1)

io.open(path, "wb").write(data)
print("written")
