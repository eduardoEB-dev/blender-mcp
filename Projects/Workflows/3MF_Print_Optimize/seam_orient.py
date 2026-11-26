# Seam rule: painted art faces the FRONT (-Y), seam goes on the BACK (+Y).
#   python -I seam_orient.py report <file.3mf>
#       Read-only. For every painted object: where its art faces and the Z rotation that turns it to the front.
#   python -I seam_orient.py apply <src.3mf> <dst.3mf> "<id>:<deg>;<id>:<deg>"
#       Rotates those objects about Z around their own center (plate XY kept, paint kept). Model change: ASK first.
import sys, os, re, math, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, tmf_common as tc

def suggestions(z):
    ms = z.read("Metadata/model_settings.config").decode("utf-8")
    objs = tc.objects_cfg(ms); pp = tc.painted_parts(z); out = []
    plate_of = {oid: pn for pn, _, ids in tc.plates(ms) for oid in ids}
    for oid, parts in pp.items():
        r = tc.art_direction(parts)
        if not r: continue
        ang, strength = r
        if strength < 0.5: continue
        rot = (270 - ang + 180) % 360 - 180
        rot = 15 * round(rot / 15)                                 # whole 15 deg steps
        out.append((oid, objs.get(oid, {"meta": {}})["meta"].get("name", oid), plate_of.get(oid), ang, strength, rot))
    return out

def side(a):
    return {0: "right (+X)", 90: "BACK (+Y)", 180: "left (-X)", 270: "FRONT (-Y)"}[int(((a + 45) % 360) // 90) * 90]

if sys.argv[1] == "report":
    z = zipfile.ZipFile(sys.argv[2]); rows = suggestions(z)
    if not rows: print("no one-sided painted art found: nothing to rotate")
    for oid, name, pn, ang, st, rot in rows:
        ok = rot == 0
        print("obj %s '%s' plate %s: art faces %.0f deg = %s (strength %.2f) -> %s" % (
            oid, name, pn, ang, side(ang), st, "OK, already front" if ok else "rotate %+d deg about Z" % rot))
    todo = ";".join("%s:%d" % (r[0], r[5]) for r in rows if r[5])
    if todo:
        print("\nASK the user: rotate so the art faces the front and the back seam is hidden? If yes:")
        print('  python -I seam_orient.py apply "<src.3mf>" "<dst.3mf>" "%s"' % todo)
elif sys.argv[1] == "apply":
    src, dst, spec = sys.argv[2], sys.argv[3], sys.argv[4]
    if os.path.abspath(src) == os.path.abspath(dst): sys.exit("FAIL refusing to overwrite the source")
    z = zipfile.ZipFile(src); W = tc.world_parts(z); main = z.read("3D/3dmodel.model").decode("utf-8")
    for e in [e for e in spec.split(";") if e.strip()]:
        oid, deg = e.split(":"); th = math.radians(float(deg))
        m = re.search(r'<item objectid="%s"[^>]*?transform="([^"]+)"' % oid, main)
        if not m: sys.exit("FAIL object %s not found" % oid)
        M = tc._mat(m.group(1)); V = np.vstack([p[1] for p in W[oid]]); c = (V.min(0) + V.max(0)) / 2
        R = np.array([[math.cos(th), -math.sin(th), 0], [math.sin(th), math.cos(th), 0], [0, 0, 1]])
        L = R @ M[:3, :3]; T = R @ (M[:3, 3] - c) + c; T[2] = M[2, 3]
        tr = " ".join("%.9g" % x for x in list(L.T.reshape(-1)) + list(T))
        main = main.replace(m.group(0), m.group(0).replace(m.group(1), tr))
        print("obj %s rotated %+g deg about Z (center %.1f, %.1f kept)" % (oid, float(deg), c[0], c[1]))
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as o:
        for i in z.infolist():
            if re.search(r"\.gcode(\.md5)?$|\.md5$", i.filename): continue
            o.writestr(i.filename, main.encode("utf-8") if i.filename == "3D/3dmodel.model" else z.read(i.filename))
    print("wrote", dst, "| now run check_3mf.py (rotation can change gaps to other parts)")
else:
    sys.exit(__doc__ or "usage: report <3mf> | apply <src> <dst> <spec>")
