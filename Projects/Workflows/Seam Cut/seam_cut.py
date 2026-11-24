# Seam Cut workflow CLI. See Project.md.
#   python -I seam_cut.py setup                                  (once: makes .venv with numpy scipy scikit-image pyamg)
#   python -I seam_cut.py check   "<picks.md>" [--drop "34,66"]
#   python -I seam_cut.py preview "<file.blend>" --object NAME --picks "<picks.md>" --piece NEWNAME
#                                 [--side smaller|larger|x,y,z] [--level 0.3] [--voxel 0.3] [--move 0,0,70] [--drop ...]
#   python -I seam_cut.py apply   "<file.blend>" --object NAME --piece NEWNAME
#   python -I seam_cut.py discard "<file.blend>" --object NAME --piece NEWNAME
import argparse, glob, json, os, socket, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
VENV_PY = os.path.join(HERE, ".venv", "Scripts", "python.exe")
SCRIPT = os.path.join(HERE, "bl_cut.py"); RENDER = os.path.join(HERE, "bl_render.py")
PORT = 9876


def ensure_venv():
    if os.path.normcase(sys.executable) == os.path.normcase(VENV_PY): return
    if not os.path.exists(VENV_PY): sys.exit("run 'python -I seam_cut.py setup' first")
    sys.exit(subprocess.call([VENV_PY, "-I", os.path.abspath(__file__)] + sys.argv[1:]))


def setup():
    if not os.path.exists(VENV_PY): subprocess.check_call([sys.executable, "-m", "venv", os.path.join(HERE, ".venv")])
    subprocess.check_call([VENV_PY, "-m", "pip", "install", "-q", "numpy", "scipy", "scikit-image", "pyamg", "imageio"])
    print("venv ready:", VENV_PY)


def blender_exe():
    env = os.environ.get("BLENDER_EXE")
    if env: return env
    found = sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender *\blender.exe"))
    if not found: sys.exit("Blender not found; set BLENDER_EXE")
    return found[-1]


def parse(out):
    res = None
    for l in out.splitlines():
        if l.startswith("SC RESULT "): res = json.loads(l[10:])
        elif l.startswith("SC "): print(l[3:])
    if res is None: sys.exit("no result from Blender:\n" + out[-3000:])
    if "error" in res: sys.exit("BLENDER: " + json.dumps(res))
    return res


def send(code, timeout=1800):
    s = socket.create_connection(("127.0.0.1", PORT), timeout=timeout)
    s.sendall(json.dumps({"type": "execute_code", "params": {"code": code}}).encode())
    buf, resp = b"", None
    while resp is None:
        c = s.recv(1 << 20)
        if not c: break
        buf += c
        try: resp = json.loads(buf.decode())
        except ValueError: pass
    s.close()
    if resp is None: sys.exit("Blender closed the socket mid-reply")
    if resp.get("status") == "error": sys.exit("BLENDER ERROR: " + str(resp.get("message")))
    return resp.get("result", {}).get("result", "")


def is_live(blend):
    p = subprocess.run(["powershell", "-NoProfile", "-c", "(Get-Process blender -ErrorAction SilentlyContinue).MainWindowTitle"],
                       capture_output=True, text=True, errors="replace")
    in_title = os.path.basename(blend).lower() in p.stdout.lower()
    try: path = send("import bpy\nprint(bpy.data.filepath)", timeout=30).strip()
    except OSError: path = None
    if path and os.path.normcase(os.path.abspath(path)) == os.path.normcase(blend): return True
    if in_title:
        sys.exit("file is open in Blender but socket unreachable (or another Blender holds 9876): "
                 "N panel > BlenderMCP > Connect, close other Blender, retry. Socket answered: %r" % path)
    return False


def run(blend, P):
    P["blend"] = blend
    if is_live(blend):
        print("LIVE (open in Blender)")
        return parse(send("import json\nSC_PARAMS = json.loads(%r)\n" % json.dumps(P) + open(SCRIPT, encoding="utf-8").read()))
    print("HEADLESS (file not open)"); P["save"] = True
    with tempfile.TemporaryDirectory(prefix="seamcut_") as td:
        pf = os.path.join(td, "p.json"); json.dump(P, open(pf, "w", encoding="utf-8"))
        p = subprocess.run([blender_exe(), "-b", "--disable-autoexec", blend, "--python-exit-code", "1", "--python", SCRIPT, "--", pf],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode: print(p.stdout[-3000:], p.stderr[-3000:]); sys.exit("bl_cut.py failed")
    return parse(p.stdout)


def workdir(piece):
    d = os.path.join(tempfile.gettempdir(), "seam_cut", "".join(c if c.isalnum() else "_" for c in piece))
    os.makedirs(d, exist_ok=True); return d


def render(npz, tag, d):
    p = subprocess.run([blender_exe(), "-b", "--factory-startup", "--python", RENDER, "--", npz, os.path.join(d, tag)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return sorted(glob.glob(os.path.join(d, tag + "_*.png"))) if not p.returncode else []


def drops(s):
    return [int(x) for x in s.replace(" ", "").split(",") if x] if s else []


def check(a, core):
    r = core.order_picks(a.picks, drops(a.drop)); Q = r.pop("points")
    r["n_used"] = len(r["seq"]); r["closed"] = bool(core.closed_loop(Q)); del r["seq"]
    print(json.dumps(r, indent=1)); return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("op", choices=["setup", "check", "preview", "apply", "discard"])
    ap.add_argument("target", nargs="?"); ap.add_argument("--object"); ap.add_argument("--picks"); ap.add_argument("--piece")
    ap.add_argument("--side", default="smaller"); ap.add_argument("--level", type=float, default=0.3)
    ap.add_argument("--voxel", type=float, default=0.3); ap.add_argument("--move", default="0,0,70"); ap.add_argument("--drop", default=""); ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    if a.op == "setup": return setup()
    ensure_venv()
    sys.path.insert(0, HERE)
    import numpy as np, sc_core as core
    if a.op == "check":
        a.picks = a.target; return check(a, core)
    blend = os.path.abspath(a.target)
    if not os.path.isfile(blend): sys.exit("no such file: " + blend)
    if not (a.object and a.piece): sys.exit("--object and --piece needed")
    d = workdir(a.piece); state = os.path.join(d, "state.json")
    move = [float(x) for x in a.move.split(",")]

    if a.op == "preview":
        if not a.picks: sys.exit("--picks needed")
        pr = check(a, core)
        if not pr["closed"]: sys.exit("picks do not close into a ring: send more picks across the gaps listed above")
        r0 = run(blend, dict(op="dump", object=a.object, out=os.path.join(d, "src.npz")))
        print("source", json.dumps(r0))
        if r0["bad_edges"]: print("FLAG source has %d bad edges: cut may fail or leak" % r0["bad_edges"])
        V, F = core.load_mesh(os.path.join(d, "src.npz"))
        Q = core.order_picks(a.picks, drops(a.drop))["points"]
        far = float(np.max(core.cKDTree(V).query(Q)[0]))
        if far > 0.05: print("FLAG picks up to %.3f mm off the mesh" % far)
        if far > 0.5 and not a.force: sys.exit("picks up to %.2f mm off the mesh: mesh changed since picking or wrong object (--force to go on)" % far)
        s = core.trace_seam(V, F, Q)
        print("seam", json.dumps({k: v for k, v in s.items() if k not in ("path", "lab")}))
        if s["components"] != 2: sys.exit("seam does not split the mesh in 2 (got %d regions)" % s["components"])
        regs = s["regions"][:2]
        if a.side == "smaller": lab = min(regs, key=lambda r: r["area"])["label"]
        elif a.side == "larger": lab = max(regs, key=lambda r: r["area"])["label"]
        else:
            p = np.array([float(x) for x in a.side.split(",")]); fc = V[F].mean(1)
            lab = int(s["lab"][core.cKDTree(fc).query(p)[1]])
        piece = s["lab"] == lab
        v, f, cs = core.build_cutter(V, F, piece, h=a.voxel, level=a.level)
        np.savez(os.path.join(d, "cutter.npz"), v=v, f=f)
        P = dict(op="preview", object=a.object, nv=r0["verts"], cutter=os.path.join(d, "cutter.npz"), move=move,
                 piece_npz=os.path.join(d, "piece.npz"), rest_npz=os.path.join(d, "rest.npz"))
        r = run(blend, P); r["cutter"] = cs
        pc = np.load(P["piece_npz"]); lo, hi = pc["V"].min(0) - 4, pc["V"].max(0) + 4
        rs = np.load(P["rest_npz"]); RF = rs["F"][np.all((rs["V"][rs["F"]].mean(1) > lo) & (rs["V"][rs["F"]].mean(1) < hi), 1)]
        u, inv = np.unique(RF, return_inverse=True); np.savez(os.path.join(d, "rest_crop.npz"), V=rs["V"][u], F=inv.reshape(-1, 3))
        r["vol_check"] = round(r["piece"]["vol"] + r["rest"]["vol"] - r["source"]["vol"], 1)
        r["renders"] = render(P["piece_npz"], "piece", d) + render(os.path.join(d, "rest_crop.npz"), "rest", d)
        json.dump(dict(nv=r0["verts"], move=move, blend=blend), open(state, "w"))
    elif a.op == "apply":
        if not os.path.exists(state): sys.exit("no preview state for %s: run preview first" % a.piece)
        st = json.load(open(state))
        r = run(blend, dict(op="apply", object=a.object, piece=a.piece, nv=st["nv"], move=st["move"]))
    else:
        r = run(blend, dict(op="discard", object=a.object))
    print(json.dumps(r, indent=1))


main()
