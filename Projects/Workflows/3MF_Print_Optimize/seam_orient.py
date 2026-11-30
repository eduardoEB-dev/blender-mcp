# Seam rule: painted art faces the FRONT (-Y), seam goes on the BACK (+Y).
# Lids (round, flat, straw hole): the straw hole goes to the BACK, so the seam sits at the hole.
#   python -I seam_orient.py report <file.3mf>
#       Read-only. For every painted object: where its art faces and the Z rotation that turns it to the front.
#   python -I seam_orient.py apply <src.3mf> <dst.3mf> "<id>:<deg>;<id>:<deg>"
#       Rotates those objects about Z around their own center (plate XY kept, paint kept). Model change: ASK first.
import sys, os, re, math, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, tmf_common as tc

def lid_hole(parts, step=0.5):
    """Round lid lying flat with one off-centre through-hole (straw hole): returns (angle deg, offset/R) or None."""
    V = np.vstack([p[1] for p in parts]); lo, hi = V.min(0), V.max(0); w, h = (hi - lo)[:2]; H = (hi - lo)[2]
    if not (w > 50 and abs(w - h) < 0.05 * w and H < 0.5 * w): return None
    ctr = (lo + hi) / 2; R = w / 2; z0 = lo[2]
    n = int(np.ceil(w / step)) + 1; cov = np.zeros((n, n), bool)
    gx = lo[0] + np.arange(n) * step; gy = lo[1] + np.arange(n) * step
    for p in parts:
        v, t = p[1], p[2]; tri = v[t]
        bed = (tri[:, :, 2].max(1) < z0 + 0.05)
        for a, b, c in tri[bed][:, :, :2]:
            x0, x1 = np.searchsorted(gx, min(a[0], b[0], c[0])), np.searchsorted(gx, max(a[0], b[0], c[0]))
            y0, y1 = np.searchsorted(gy, min(a[1], b[1], c[1])), np.searchsorted(gy, max(a[1], b[1], c[1]))
            if x1 <= x0 or y1 <= y0: continue
            X, Y = np.meshgrid(gx[x0:x1], gy[y0:y1], indexing="ij")
            d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(d) < 1e-12: continue
            l1 = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / d
            l2 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / d
            cov[x0:x1, y0:y1] |= (l1 >= -1e-6) & (l2 >= -1e-6) & (l1 + l2 <= 1 + 1e-6)
    X, Y = np.meshgrid(gx, gy, indexing="ij"); r = np.hypot(X - ctr[0], Y - ctr[1])
    hole = (~cov) & (r < 0.8 * R)
    if hole.sum() * step * step < 5: return None                 # no hole (< 5 mm2)
    if cov[(r < 0.8 * R)].mean() < 0.8: return None              # not a mostly solid disc on the bed
    hx, hy = X[hole].mean() - ctr[0], Y[hole].mean() - ctr[1]
    off = np.hypot(hx, hy) / R
    if off < 0.15: return None                                   # centred hole: no direction
    return float(np.degrees(np.arctan2(hy, hx)) % 360), float(off), float(hole.sum() * step * step)

def suggestions(z):
    """[(oid, name, plate, angle, strength, rot, kind)]. kind 'lid': round lid with a straw hole -> hole to the BACK
    (the seam goes there; lid art is on the flat face, so the art rule does not apply). kind 'art': art to the FRONT."""
    ms = z.read("Metadata/model_settings.config").decode("utf-8")
    objs = tc.objects_cfg(ms); pp = tc.painted_parts(z); W = tc.world_parts(z); out = []
    plate_of = {oid: pn for pn, _, ids in tc.plates(ms) for oid in ids}
    name = lambda oid: objs.get(oid, {"meta": {}})["meta"].get("name", oid)
    lids = set(); skip = tc.snapin_skip(objs)
    for oid, parts in W.items():
        if oid in skip: continue
        h = lid_hole(parts)
        if not h: continue
        lids.add(oid); rot = 15 * round(((90 - h[0] + 180) % 360 - 180) / 15)
        out.append((oid, name(oid), plate_of.get(oid), h[0], h[1], rot, "lid"))
    for oid, parts in pp.items():
        if oid in lids or oid in skip: continue
        r = tc.art_direction(parts)
        if not r: continue
        ang, strength = r
        if strength < 0.5: continue
        rot = (270 - ang + 180) % 360 - 180
        rot = 15 * round(rot / 15)                                 # whole 15 deg steps
        out.append((oid, name(oid), plate_of.get(oid), ang, strength, rot, "art"))
    return out

def side(a):
    return {0: "right (+X)", 90: "BACK (+Y)", 180: "left (-X)", 270: "FRONT (-Y)"}[int(((a + 45) % 360) // 90) * 90]

if sys.argv[1] == "report":
    z = zipfile.ZipFile(sys.argv[2]); rows = suggestions(z)
    if not rows: print("no one-sided painted art found: nothing to rotate")
    for oid, name, pn, ang, st, rot, kind in rows:
        ok = rot == 0
        if kind == "lid":
            print("obj %s '%s' plate %s: lid, straw hole faces %.0f deg = %s -> %s" % (
                oid, name, pn, ang, side(ang), "OK, already back (seam at the hole)" if ok else "rotate %+d deg about Z" % rot))
            continue
        print("obj %s '%s' plate %s: art faces %.0f deg = %s (strength %.2f) -> %s" % (
            oid, name, pn, ang, side(ang), st, "OK, already front" if ok else "rotate %+d deg about Z" % rot))
    todo = ";".join("%s:%d" % (r[0], r[5]) for r in rows if r[5])
    if todo:
        print("\nrotate (art to the front, lid straw hole to the back; standing yes from the user):")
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
