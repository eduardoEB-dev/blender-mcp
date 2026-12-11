# Numeric gates for MTOrnament 3MF (Bambu Studio hang fix)
# Usage: python gates_3mf.py <file.3mf>
# Exit 0 = all pass, 1 = any fail
import sys, re, zipfile, math
import numpy as np

def _mat(t):
    v = [float(x) for x in t.split()]
    m = np.eye(4)
    m[:3, :3] = np.array(v[:9]).reshape(3, 3).T
    m[:3, 3] = np.array(v[9:12])
    return m

def main(path):
    z = zipfile.ZipFile(path)
    names = set(z.namelist())
    model = z.read("3D/3dmodel.model").decode("utf-8")
    ms_raw = ""
    for n in names:
        if n.endswith("model_settings.config"):
            ms_raw = z.read(n).decode("utf-8")
            break

    results = []  # (label, pass_bool, detail)

    # --- Gate 1: no object references itself as component ---
    self_ref = False
    for m in re.finditer(r'<object id="(\d+)"[^>]*>(.*?)</object>', model, re.S):
        oid = int(m.group(1))
        body = m.group(2)
        for cm in re.finditer(r'<component objectid="(\d+)"', body):
            if int(cm.group(1)) == oid:
                self_ref = True
    results.append(("1 no self-component", not self_ref,
                    "FAIL self-ref" if self_ref else "PASS"))

    # --- Gate 2: no object has both <components> and <mesh> ---
    both = False
    for m in re.finditer(r'<object id="(\d+)"[^>]*>(.*?)</object>', model, re.S):
        body = m.group(2)
        if "<components>" in body and "<mesh>" in body:
            both = True
    results.append(("2 no components+mesh", not both,
                    "FAIL obj has both" if both else "PASS"))

    # --- Gate 3: build transform (item transform) 3x3 == identity ---
    item_tr = None
    im = re.search(r'<item objectid="1"[^>]*transform="([^"]+)"', model)
    if im:
        item_tr = im.group(1)
    M = _mat(item_tr) if item_tr else np.eye(4)
    R = M[:3, :3]
    ident_ok = bool(np.allclose(R, np.eye(3), atol=1e-6))
    g3_det = ("PASS t=(%s)" % " ".join([str(M[0, 3]), str(M[1, 3]), str(M[2, 3])])) if ident_ok \
             else ("FAIL %s" % np.array2string(R, precision=4))
    results.append(("3 build transform identity", ident_ok, g3_det))

    # --- Gate 4: after-transform bbox ---
    # Parse all vertices from mesh(es) in model
    verts = []
    for vm in re.finditer(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', model):
        verts.append([float(vm.group(1)), float(vm.group(2)), float(vm.group(3))])
    if not verts:
        results.append(("4 bbox", False, "FAIL no vertices found"))
        # print summary
        for label, ok, det in results:
            print("%-30s %s  %s" % (label, "PASS" if ok else "FAIL", det))
        print("RESULT FAIL")
        sys.exit(1)

    V = np.array(verts)
    Vt = np.hstack([V, np.ones((len(V), 1))]) @ M.T
    mn = Vt.min(axis=0)
    mx = Vt.max(axis=0)
    extents = sorted((mx - mn).tolist(), reverse=True)
    expected = [150.0, 139.8, 18.2]
    bbox_ok = all(abs(extents[i] - expected[i]) <= 0.5 for i in range(3))
    minz_ok = abs(float(mn[2]) - 0.0) <= 0.01
    inside_ok = all(v >= -0.01 and v <= 256.01 for v in mn.tolist() + mx.tolist())
    g4_ok = bbox_ok and minz_ok and inside_ok
    results.append(("4 bbox extents", g4_ok,
                    "FAIL" if not g4_ok else
                    "x=%.1f y=%.1f z=%.1f minz=%.4f inside=%s" %
                    (extents[0], extents[1], extents[2], mn[2], "ok" if inside_ok else "NO")))

    # --- Gate 5: model_settings transform == build transform ---
    g5_ok = False
    g5_det = ""
    ms_m = re.search(r'model_instance[^>]*object_id="1"[^>]*transform="([^"]+)"', ms_raw)
    if ms_m:
        M2 = _mat(ms_m.group(1))
        g5_ok = bool(np.allclose(M[:3, :], M2[:3, :], atol=1e-6))
        g5_det = "FAIL ms=%s" % ms_m.group(1) if not g5_ok else "PASS %s" % ms_m.group(1)
    else:
        g5_det = "FAIL no model_instance transform in model_settings"
    results.append(("5 ms==build transform", g5_ok, g5_det))

    # --- Print ---
    all_ok = True
    print("gate report: MTOrnament_paint X2D 3MF")
    print("bbox: %.1f x %.1f x %.1f mm  minz=%.4f" % (extents[0], extents[1], extents[2], mn[2]))
    print("build transform: %s" % (item_tr or "MISSING"))
    ms_tr = ms_m.group(1) if ms_m else "MISSING"
    print("model_settings transform: %s" % ms_tr)
    for label, ok, det in results:
        if not ok:
            all_ok = False
        print("  %-30s %s  %s" % (label, "PASS" if ok else "FAIL", det))
    print("RESULT %s" % ("PASS" if all_ok else "FAIL"))
    sys.exit(0 if all_ok else 1)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: python gates_3mf.py <file.3mf>")
        sys.exit(1)
    main(sys.argv[1])
