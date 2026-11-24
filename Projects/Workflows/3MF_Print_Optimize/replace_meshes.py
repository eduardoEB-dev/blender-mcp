# Swap single-part object meshes in a Bambu 3mf with new STLs (same print orientation); keeps XY placement, drops to bed.
# python -I replace_meshes.py <src.3mf> <dst.3mf> <stl dir> <part numbers, e.g. 03,05,06 | exact STL names, e.g. Body.stl>
# (number: object renamed to new STL name; exact name: same-named STL swapped in)
import zipfile, re, sys, struct, numpy as np
src, dst, stldir = sys.argv[1], sys.argv[2], sys.argv[3]
ARGS = sys.argv[4].split(",")
EXACT = {a for a in ARGS if a.lower().endswith(".stl")}                 # exact STL names
PREFIX = tuple(p + "_" for p in ARGS if p not in EXACT)   # part numbers, e.g. "03,05,06": STL in stldir starting "05_"
import os
STLS = {f.split("_")[0] + "_": f for f in os.listdir(stldir) if f.lower().endswith(".stl")}
z = zipfile.ZipFile(src)
main = z.read("3D/3dmodel.model").decode(); ms = z.read("Metadata/model_settings.config").decode()
def stl(p):
    b = open(p, "rb").read(); n = struct.unpack("<I", b[80:84])[0]
    a = np.frombuffer(b[84:84 + n * 50], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))["v"].reshape(-1, 3).astype(float)
    v, t = np.unique(a.round(5), axis=0, return_inverse=True)
    return v, t.reshape(-1, 3)
files = {}
for oid, name in re.findall(r'<object id="(\d+)">\s*<metadata key="name" value="([^"]+\.stl)"/>', ms):
    if name in EXACT: new = name
    elif PREFIX and name.startswith(PREFIX): new = STLS[name.split("_")[0] + "_"]
    else: continue
    v, t = stl(f"{stldir}/{new}")
    lo, hi = v.min(0), v.max(0); c = (lo + hi) / 2; v = v - c; h = hi[2] - lo[2]
    path, sub = re.search(r'<object id="%s"[^>]*>.*?p:path="/([^"]+)" objectid="(\d+)"' % oid, main, re.S).groups()
    x = z.read(path).decode()
    vx = "".join(f'     <vertex x="{p[0]:.6f}" y="{p[1]:.6f}" z="{p[2]:.6f}"/>\n' for p in v)
    tx = "".join(f'     <triangle v1="{a}" v2="{b}" v3="{c_}"/>\n' for a, b, c_ in t)
    x = re.sub(r'(<object id="%s"[^>]*>\s*<mesh>\s*<vertices>\n).*?(\s*</vertices>\s*<triangles>\n).*?(\s*</triangles>)' % sub,
               lambda m: m.group(1) + vx.rstrip("\n") + m.group(2) + tx.rstrip("\n") + m.group(3), x, flags=re.S)
    files[path] = x.encode()
    main = re.sub(r'(<item objectid="%s"[^>]*transform="(?:\S+ ){11})\S+"' % oid, lambda m: m.group(1) + f'{h / 2:.8f}"', main)
    blk = re.search(r'<object id="%s">.*?</object>' % oid, ms, re.S).group(0)
    nb = re.sub(r'face_count="\d+"', f'face_count="{len(t)}"', blk).replace(name, new)
    nb = re.sub(r'(source_offset_z" value=")[^"]+', lambda m: m.group(1) + f"{h / 2:.6f}", nb)
    ms = ms.replace(blk, nb)
    print(f"[{oid}] {name} -> {new}: {len(t)} tris, {tuple((hi - lo).round(2))}, z {h / 2:.3f}")
files["3D/3dmodel.model"] = main.encode(); files["Metadata/model_settings.config"] = ms.encode()
with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as o:
    for i in z.infolist():
        if i.filename.endswith(".gcode") or i.filename.startswith("Metadata/plate_") and i.filename.endswith(".gcode.md5"): continue
        o.writestr(i, files.get(i.filename, z.read(i.filename)))
print("written", dst)
