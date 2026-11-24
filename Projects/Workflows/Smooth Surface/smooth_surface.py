# Smooth Surface workflow CLI (host Python, stdlib only). See Project.md.
#   python -I smooth_surface.py analyze "<file.blend>" --object NAME [--fit NAME] [--keys auto|none|"K1,K2"]
#   python -I smooth_surface.py smooth  "<file.blend>" --object NAME [--strength 30] [--voxel MM] [--keys ...] [--fit NAME [--fit-cut] [--pin [--pin-dist 0.4]]]
#   python -I smooth_surface.py apply   "<file.blend>" --object NAME [--delete "A,B"]
import argparse, glob, json, os, socket, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "bl_smooth.py")
RENDER = os.path.join(HERE, "bl_render.py")
PORT = 9876


def blender_exe():
    env = os.environ.get("BLENDER_EXE")
    if env: return env
    found = sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender *\blender.exe"))
    if not found: sys.exit("Blender not found; set BLENDER_EXE")
    return found[-1]


def parse(output):
    result = None
    for l in output.splitlines():
        if l.startswith("SS RESULT "): result = json.loads(l[10:])
        elif l.startswith("SS "): print(l[3:])
    if result is None: sys.exit("no result from Blender:\n" + output[-3000:])
    return result


def headless(blend, params):
    with tempfile.TemporaryDirectory(prefix="smoothsurf_") as td:
        pf = os.path.join(td, "params.json")
        with open(pf, "w", encoding="utf-8") as f: json.dump(params, f)
        cmd = [blender_exe(), "-b", "--disable-autoexec", blend, "--python-exit-code", "1", "--python", SCRIPT, "--", pf]
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode:
        print(p.stdout[-3000:], p.stderr[-3000:]); sys.exit("bl_smooth.py failed")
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
    code = "import json\nSS_PARAMS = json.loads(%r)\n" % json.dumps(params)
    return parse(send(code + open(SCRIPT, encoding="utf-8").read()))


def is_live(blend):
    p = subprocess.run(["powershell", "-NoProfile", "-c",
                        "(Get-Process blender -ErrorAction SilentlyContinue).MainWindowTitle"],
                       capture_output=True, text=True, errors="replace")
    in_title = os.path.basename(blend).lower() in p.stdout.lower()
    try:
        path = send("import bpy\nprint(bpy.data.filepath)", timeout=30).strip()
    except OSError:
        path = None
    if path and os.path.normcase(os.path.abspath(path)) == os.path.normcase(blend):
        return True
    if in_title:
        sys.exit("file is open in Blender but its socket is unreachable (or another Blender holds it): "
                 "click N panel > BlenderMCP > Connect, retry. Socket answered: %r" % path)
    return False


def run(blend, params):
    if is_live(blend):
        print("LIVE (open in Blender)"); return live(params)
    print("HEADLESS (file not open)"); params["save"] = True
    return headless(blend, params)


def outdir(blend, obj):
    d = os.path.join(tempfile.gettempdir(), "smooth_surface", "".join(c if c.isalnum() else "_" for c in obj))
    os.makedirs(d, exist_ok=True); return d


def render(npz, tag, d):
    cmd = [blender_exe(), "-b", "--factory-startup", "--python", RENDER, "--", npz, os.path.join(d, tag)]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode: print(p.stdout[-2000:]); return []
    return sorted(glob.glob(os.path.join(d, tag + "_*.png")))


def keys_arg(a):
    if a.keys in (None, "auto", "none"): return a.keys or "auto"
    return [k.strip() for k in a.keys.split(",") if k.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("op", choices=["analyze", "smooth", "apply"])
    ap.add_argument("blend"); ap.add_argument("--object", required=True)
    ap.add_argument("--strength", type=float, default=30); ap.add_argument("--voxel", type=float)
    ap.add_argument("--keys"); ap.add_argument("--fit"); ap.add_argument("--fit-cut", action="store_true")
    ap.add_argument("--pin", action="store_true"); ap.add_argument("--pin-dist", type=float, default=0.4)
    ap.add_argument("--clear", type=float, default=0.3); ap.add_argument("--depth-clear", type=float, default=0.2)
    ap.add_argument("--delete", default="")
    a = ap.parse_args()
    blend = os.path.abspath(a.blend)
    if not os.path.isfile(blend): sys.exit("no such file: " + blend)
    d = outdir(blend, a.object)
    P = dict(op=a.op, object=a.object, keys=keys_arg(a), fit=a.fit)
    if a.op == "analyze":
        r = run(blend, P)
    elif a.op == "smooth":
        P.update(strength=a.strength, voxel=a.voxel, fit_cut=a.fit_cut, pin=a.pin, pin_dist=a.pin_dist, clear=a.clear,
                 depth_clear=a.depth_clear, dump=os.path.join(d, "result.npz"))
        r = run(blend, P)
        r["renders"] = render(P["dump"], "after", d)
    else:
        bk = os.path.join(os.path.dirname(blend), "PreSmooth"); os.makedirs(bk, exist_ok=True)
        P.update(delete=[x.strip() for x in a.delete.split(",") if x.strip()],
                 backup_stl=os.path.join(bk, a.object + "_presmooth.stl"))
        r = run(blend, P)
        if r.get("verts") != r.get("expected"): print("FLAG vert count after apply %s != preview %s" % (r.get("verts"), r.get("expected")))
    print(json.dumps(r, indent=1))


main()
