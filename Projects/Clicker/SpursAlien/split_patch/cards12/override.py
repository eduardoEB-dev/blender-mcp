"""Rebuild a released version in place. python -I override.py start v7 [v8] | finish v7 "<Title>"
start : moves the old version (+ an unreleased draft version) to SpursAlien\\_old_<vN>, so step.py init can reuse the number.
finish: only after the new release is checked (biscuits in the description, Final 3MF = new release 3MF): deletes _old_<vN>."""
import filecmp, glob, json, os, re, shutil, sys
ROOT = r"G:\Blender\blender-mcp\Projects\Clicker\SpursAlien"; FINAL = r"G:\Blender\blender-mcp\Projects\Clicker\Final"
def die(m): sys.exit("ERROR: " + m)
if len(sys.argv) > 1 and sys.argv[1] == "--root": ROOT, FINAL = sys.argv[2:4]; del sys.argv[1:4]      # tests only
if len(sys.argv) < 3 or sys.argv[1] not in ("start", "finish") or sys.argv[2] not in ("v5", "v7"): die("usage: override.py start v5|v7 [v8] | finish v5|v7 \"<Title>\"")
cmd, ver = sys.argv[1:3]; cur = os.path.join(ROOT, ver); old = os.path.join(ROOT, "_old_" + ver)
def joint(d):
    p = os.path.join(d, "Work", "build.json")
    return json.load(open(p)).get("split_joint") if os.path.exists(p) else None
if cmd == "start":
    if os.path.exists(old): die(f"{old} exists: start already ran. Nothing changed")
    if not os.path.isfile(os.path.join(cur, "Work", "build.json")): die(f"{cur} has no build. Nothing changed")
    if joint(cur) == "biscuits": die(f"{cur} already has biscuits. Nothing changed")
    draft = os.path.join(ROOT, sys.argv[3]) if len(sys.argv) > 3 else None
    if draft and sys.argv[3] != "v8": die("draft can only be v8. Nothing changed")
    if draft and glob.glob(os.path.join(draft, "Release", "*.3mf")): die(f"{draft} is already released: ask the user. Nothing changed")
    moves = [(cur, old)] + ([(draft, os.path.join(old, "draft_v8"))] if draft and os.path.isdir(draft) else [])
    for a, b in moves:
        try: os.rename(a, b)
        except OSError as e: die(f"cannot move {a}: {e}. Close Bambu Studio / Blender / Explorer on that folder")
        print(f"MOVED {a} -> {b}")
    print(f"START OK {ver}: now step.py init --version {ver[1:]}")
else:
    if len(sys.argv) < 4: die("finish needs the title")
    title = sys.argv[3]; rel = os.path.join(cur, "Release"); fin = os.path.join(FINAL, title)
    if not os.path.isdir(old): die(f"{old} not found: nothing to delete")
    if joint(cur) != "biscuits": die(f"{cur} is not a biscuit build")
    new = glob.glob(os.path.join(glob.escape(rel), "*.3mf")); htm = glob.glob(os.path.join(glob.escape(rel), "*.html"))
    if not new or len(htm) != 1: die(f"no release 3MF + html in {rel}")
    for f in new + htm:
        g = os.path.join(fin, os.path.basename(f))
        if not os.path.isfile(g) or not filecmp.cmp(f, g, False): die(f"{g} is not the new release file")
    if {os.path.basename(f) for f in new} != {os.path.basename(f) for f in glob.glob(os.path.join(glob.escape(fin), "*.3mf"))}: die(f"other 3MFs in {fin}: ask the user")
    t = open(htm[0], encoding="utf-8").read()
    if "2 small printed biscuits" not in t or "locating pins" in t: die("description still has the filament pins")
    shutil.rmtree(old); print(f"DELETED {old}"); print(f"FINISH OK {ver}: {fin} has the biscuit version only")
