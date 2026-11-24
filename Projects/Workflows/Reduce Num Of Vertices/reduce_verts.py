# Reduce Num Of Vertices workflow CLI (host Python, stdlib only). See Project.md.
#   python -I reduce_verts.py analyze "<file.blend|file.stl>" [--objects "A,B"] [--stl "<src.stl>"]
#   python -I reduce_verts.py reduce "<file.blend>" [--objects "A,B"] [--ratio 0.1 | --target-tris N] [--stl "<src.stl>"] [--fullres-dir <dir>]
#   python -I reduce_verts.py reduce "<file.stl>" [--ratio 0.1 | --target-tris N] [--out <file.stl>] [--force]
import argparse, glob, json, os, socket, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "bl_reduce.py")
PORT = 9876
DEV_FLAG_MM = 0.3   # p99 distance from old surface worth a look; see Rules in Project.md


def blender_exe():
    env = os.environ.get("BLENDER_EXE")
    if env: return env
    found = sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender *\blender.exe"))
    if not found: sys.exit("Blender not found; set BLENDER_EXE")
    return found[-1]


def parse(output):
    result = None
    for l in output.splitlines():
        if l.startswith("RV RESULT "): result = json.loads(l[10:])
        elif l.startswith("RV "): print(l[3:])
    return result


def headless(blend, params):
    """Runs bl_reduce.py with autorun off. Failure exits with Blender's log."""
    with tempfile.TemporaryDirectory(prefix="reduceverts_") as td:
        pf = os.path.join(td, "params.json")
        with open(pf, "w", encoding="utf-8") as f: json.dump(params, f)
        cmd = [blender_exe(), "-b", "--disable-autoexec"] + ([blend] if blend else [])
        cmd += ["--python-exit-code", "1", "--python", SCRIPT, "--", pf]
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode:
        print(p.stdout[-3000:], p.stderr[-3000:])
        sys.exit("bl_reduce.py failed")
    return parse(p.stdout)


def send(code, timeout=1800):
    s = socket.create_connection(("127.0.0.1", PORT), timeout=timeout)
    s.sendall(json.dumps({"type": "execute_code", "params": {"code": code}}).encode())
    buf, resp = b"", None
    while resp is None:
        chunk = s.recv(65536)
        if not chunk: break
        buf += chunk
        try: resp = json.loads(buf.decode())
        except ValueError: pass
    s.close()
    if resp is None: sys.exit("Blender closed the socket mid-reply")
    if resp.get("status") == "error": sys.exit("BLENDER ERROR: " + str(resp.get("message")))
    return resp.get("result", {}).get("result", "")


def live(params):
    code = "import json\nRV_PARAMS = json.loads(%r)\n" % json.dumps(params)
    return parse(send(code + open(SCRIPT, encoding="utf-8").read()))


def is_live(blend):
    """True: use the socket. False: file isn't open, safe to go headless. Exits if open but unreachable."""
    p = subprocess.run(["powershell", "-NoProfile", "-c",
                        "(Get-Process blender -ErrorAction SilentlyContinue).MainWindowTitle"],
                       capture_output=True, text=True, errors="replace")
    in_title = os.path.normcase(blend) in os.path.normcase(p.stdout)
    try:
        path = send("import bpy\nprint(bpy.data.filepath)", timeout=30).strip()
    except OSError:
        path = None
    if path is not None and os.path.normcase(os.path.abspath(path)) == os.path.normcase(blend):
        return True
    if in_title:
        sys.exit("file is open in Blender but its socket is unreachable: click N panel > BlenderMCP > Connect, retry")
    return False


def project_root(path):
    """Folder directly under Projects\\, else the file's folder."""
    d = p = os.path.dirname(os.path.abspath(path))
    while os.path.dirname(p) != p:
        if os.path.basename(os.path.dirname(p)).lower() == "projects": return p
        p = os.path.dirname(p)
    return d


def stl_tris(path):
    """Tri count of a binary STL, None if it's ASCII or damaged."""
    try:
        with open(path, "rb") as f: n = int.from_bytes(f.read(84)[80:84], "little")
    except OSError:
        return None
    return n if os.path.getsize(path) == 84 + 50 * n else None


def find_stls(root, extra):
    paths = [os.path.join(d, f) for d, _, fs in os.walk(root) for f in fs if f.lower().endswith(".stl")]
    for e in extra or []:
        if not os.path.isfile(e): sys.exit(f"no such file: {e}")
        if stl_tris(e) is None: sys.exit(f"not a binary STL: {e}")
        paths.append(os.path.abspath(e))
    return [[p, stl_tris(p)] for p in paths if stl_tris(p)]


def script_hits(root, names):
    hits = {}
    for d, _, fs in os.walk(root):
        for f in fs:
            if not f.endswith(".py"): continue
            p = os.path.join(d, f)
            with open(p, encoding="utf-8", errors="replace") as h: t = h.read()
            for n in names:
                if n in t: hits.setdefault(n, []).append(os.path.relpath(p, root))
    return hits


def object_list(a):
    return [s.strip() for s in (a.objects or "").split(",") if s.strip()]


def amount(a):
    if a.ratio is not None and a.target_tris: sys.exit("use --ratio or --target-tris, not both")
    r = 0.1 if a.ratio is None else a.ratio
    if not 0 < r < 1: sys.exit("--ratio must be between 0 and 1")
    return dict(ratio=r, target_tris=a.target_tris)


def show(results):
    for r in results:
        if "skipped" in r:
            print(f"{r['object']}: skipped, {r['tris_before']:,} tris, {r['skipped']}")
            continue
        m, p99, mx = r["dev_mean_p99_max"]
        print(f"{r['object']}: verts {r['verts_before']:,} -> {r['verts_after']:,}, "
              f"tris {r['tris_before']:,} -> {r['tris_after']:,} (ratio {r['ratio']}), {r['secs']} s")
        print(f"  moved mm: mean {m}, p99 {p99}, max {mx}; size {r['size_before']} -> {r['size_after']}")
        print(f"  open/non-manifold edges: {r['open_before']} -> {r['open_after']}")
        print(f"  full res: {r['fullres']}: {r['fullres_path']}")
        if p99 > DEV_FLAG_MM: print(f"  FLAG moved p99 > {DEV_FLAG_MM} mm: check detail on screen")
        if r["open_after"][1] > r["open_before"][1] or r["open_after"][0] > r["open_before"][0]:
            print("  FLAG more open/non-manifold edges than before: repair before booleans or print")
        if r.get("sharing"): print(f"  FLAG mesh shared, also reduced: {r['sharing']}")


def cmd_analyze(a):
    path = os.path.abspath(a.file)
    if not os.path.isfile(path): sys.exit(f"no such file: {path}")
    if path.lower().endswith(".stl"):
        print(f"{path}\n  {stl_tris(path)} tris (None = ASCII/damaged), {os.path.getsize(path) / 1e6:.1f} MB")
        return
    names, root = object_list(a), project_root(path)
    params = dict(task="analyze", objects=names, stls=find_stls(root, a.stl))
    on = is_live(path)
    r = live(params) if on else headless(path, params)
    print(f"{r['file']}\n  read from: {'LIVE Blender' if on else 'saved file'}, unsaved changes: {r['dirty'] if on else 'n/a'}")
    print(f"  {os.path.getsize(path) / 1e6:.0f} MB, project {root}")
    rows = sorted(r["meshes"], key=lambda m: -m["tris"])
    for m in rows if names else rows[:25]:
        if names and m["name"] not in names: continue
        extra = "".join([" HIDDEN" * m["hidden"], f" mode={m['mode']}" * (m["mode"] != "OBJECT"),
                         f" users={m['users']}" * (m["users"] > 1), f" mods={m['mods']}" * bool(m["mods"]),
                         " SHAPE-KEYS" * m["shape_keys"]])
        print(f"  {m['name']}: {m['verts']:,} v, {m['tris']:,} tris, {m['collections']}{extra}")
        if m["name"] in names:
            print(f"    source STL: {m['source'] or 'none matches, full res gets exported first'}")
    if not names and len(rows) > 25: print(f"  ... {len(rows) - 25} smaller meshes not shown")
    for n, fs in script_hits(root, names).items():
        print(f"  FLAG {n} named in {len(fs)} scripts: {fs[:6]}")
    missing = [n for n in names if n not in [m["name"] for m in rows]]
    if missing: print(f"  FLAG no such mesh: {missing}")


def cmd_reduce_stl(a, path):
    out = os.path.abspath(a.out or os.path.splitext(path)[0] + "_reduced.stl")
    if out == path: sys.exit("refusing to overwrite the source STL")
    if os.path.exists(out) and not a.force: sys.exit(f"exists: {out}\nuse --force or --out")
    r = headless(None, dict(task="stl", src=path, out=out, **amount(a)))
    show(r)
    if "skipped" not in r[0]:
        got = stl_tris(out)
        if got != r[0]["tris_after"]: sys.exit(f"output check failed: {got} tris in {out}")
        print(f"output {out}, {os.path.getsize(out) / 1e6:.1f} MB, {got:,} tris, checked")


def cmd_reduce_blend(a, path):
    root = project_root(path)
    fdir = os.path.abspath(a.fullres_dir) if a.fullres_dir else (
        os.path.join(root, "STL", "FullRes") if os.path.isdir(os.path.join(root, "STL")) else os.path.join(root, "FullRes"))
    params = dict(task="reduce", objects=object_list(a), stls=find_stls(root, a.stl), fullres_dir=fdir, **amount(a))
    before = os.path.getsize(path)
    on = is_live(path)
    tmp = os.path.splitext(path)[0] + "_reducing.blend"
    if on:
        print("LIVE: running in the open Blender, saves there (unsaved changes in that session get saved too)")
        r = live(params)
    else:
        print("HEADLESS: file isn't open in Blender")
        if os.path.exists(tmp): sys.exit(f"leftover from a failed run, look at it and remove: {tmp}")
        r = headless(path, dict(params, save_as=tmp))
    show(r)
    done = [x for x in r if "skipped" not in x]
    if not done:
        if os.path.exists(tmp): os.remove(tmp)
        print("nothing reduced")
        return
    saved = path if on else tmp
    got = headless(saved, dict(task="counts", objects=[x["object"] for x in done]))
    for x in done:
        if got[x["object"]][0] != x["verts_after"]:
            sys.exit(f"saved file check failed on {x['object']}: {got[x['object']]} vs {x['verts_after']}; "
                     + ("" if on else f"source left as is, new file at {tmp}"))
    if not on:
        os.replace(path, path + "1")
        os.replace(tmp, path)
    print(f"saved + checked from disk: {path}, {before / 1e6:.0f} -> {os.path.getsize(path) / 1e6:.0f} MB; "
          f"previous version in {os.path.basename(path)}1 until the next save")


def cmd_reduce(a):
    path = os.path.abspath(a.file)
    if not os.path.isfile(path): sys.exit(f"no such file: {path}")
    (cmd_reduce_stl if path.lower().endswith(".stl") else cmd_reduce_blend)(a, path)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    an = sub.add_parser("analyze")
    an.add_argument("file"); an.add_argument("--objects"); an.add_argument("--stl", action="append")
    an.set_defaults(fn=cmd_analyze)
    rd = sub.add_parser("reduce")
    rd.add_argument("file"); rd.add_argument("--objects"); rd.add_argument("--stl", action="append")
    rd.add_argument("--ratio", type=float); rd.add_argument("--target-tris", type=int)
    rd.add_argument("--fullres-dir"); rd.add_argument("--out"); rd.add_argument("--force", action="store_true")
    rd.set_defaults(fn=cmd_reduce)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
