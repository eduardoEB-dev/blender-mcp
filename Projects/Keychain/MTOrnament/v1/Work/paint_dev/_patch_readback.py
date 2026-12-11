import sys, os

path = r"G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\v1\Work\paint_dev\paint_image.py"
with open(path, "r", encoding="utf-8") as f:
    src = f.read()

old = """    # ---- read back via tmf_common ----
    sys.path.insert(0, opt_dir)
    import tmf_common as tc
    try:
        z, _ = tc.load(produced)
        painted = tc.painted_parts(z)
    except Exception as e:
        print("ERROR tmf_common readback: %s" % e)
        return 1

    # readback: each triangle's paint code must decode to its palette index from paint.npz
    ok = False
    detail = ""
    n_chk = 0
    n_bad = 0
    for oid, parts in painted.items():
        for verts, tris, codes in parts:
            for i, code in enumerate(codes):
                if code == "" or i >= len(code_arr):
                    continue
                actual = tc.paint_states(code)
                expected = {int(code_arr[i])}
                n_chk += 1
                if actual != expected:
                    n_bad += 1
                    if n_bad == 1:
                        detail = "tri %d expected %s actual %s" % (i, sorted(expected), sorted(actual))
    if n_chk == 0:
        detail = "no painted triangles read back (n_tri=%d)" % n_tri
    elif n_bad == 0:
        ok = True
        detail = "all %d triangles match paint.npz" % n_chk
    else:
        detail = "%d/%d mismatch: %s" % (n_bad, n_chk, detail)
    print("readback: %s" % detail)
    if not ok:
        print("ERROR readback mismatch")
        return 1"""

new = """    # ---- read back: parse <mesh> directly from 3D/3dmodel.model ----
    import re as _re
    import zipfile as _zip
    try:
        with _zip.ZipFile(produced) as _z:
            _m = _z.read("3D/3dmodel.model").decode("utf-8")
    except Exception as e:
        print("ERROR readback open 3mf: %s" % e)
        return 1

    def _decode_nibble(h):
        h = h.lower().replace("x", "")
        if len(h) == 1:
            return int(h, 16) >> 2
        n0 = int(h[1], 16) >> 2
        n1 = int(h[0], 16) >> 2
        return n0 if n0 else n1

    tri_pat = _re.compile(r'<triangle[^>]*paint_color="([^"]*)"[^>]*/>', _re.S)
    tris = tri_pat.findall(_m)

    ok = False
    detail = ""
    n_chk = 0
    n_bad = 0
    for i, code in enumerate(tris):
        if code == "" or i >= len(code_arr):
            continue
        actual = {_decode_nibble(code)}
        expected = {int(code_arr[i])}
        n_chk += 1
        if actual != expected:
            n_bad += 1
            if n_bad == 1:
                detail = "tri %d expected %s actual %s" % (i, sorted(expected), sorted(actual))
    if n_chk == 0:
        detail = "no painted triangles read back (n_tri=%d)" % n_tri
    elif n_bad == 0:
        ok = True
        detail = "all %d triangles match paint.npz" % n_chk
    else:
        detail = "%d/%d mismatch: %s" % (n_bad, n_chk, detail)
    print("readback: %s" % detail)
    if not ok:
        print("ERROR readback mismatch")
        return 1"""

# Handle CRLF
if "\r\n" in src:
    old = old.replace("\n", "\r\n")
    new = new.replace("\n", "\r\n")

if old not in src:
    print("ERROR: old block not found")
    sys.exit(1)

src = src.replace(old, new)
with open(path, "w", encoding="utf-8") as f:
    f.write(src)
print("patched OK")
