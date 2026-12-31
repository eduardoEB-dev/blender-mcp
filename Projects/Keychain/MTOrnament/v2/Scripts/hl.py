"""Headless Blender runner. python -I hl.py <file.blend> <script.py> [args...]
<file.blend> missing -> script runs on an empty factory scene (script must save_as).
Prints only lines starting with '@@' + errors. Exit 1 on any Python error."""
import os, subprocess, sys
EXE = os.environ.get("BLENDER_EXE", r"C:\Program Files\Blender Foundation\Blender 5.1\blender.exe")
blend, script, args = sys.argv[1], os.path.abspath(sys.argv[2]), sys.argv[3:]
cmd = [EXE, "-b"] + ([blend] if os.path.exists(blend) else ["--factory-startup"]) + ["--python-exit-code", "1", "--python", script, "--", blend] + args
p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
out = p.stdout + p.stderr
for ln in out.splitlines():
    if ln.startswith("@@") or "Error" in ln or "Traceback" in ln or ln.startswith("  File"):
        print(ln)
if p.returncode:
    print("@@ FAIL exit", p.returncode); print("\n".join(out.splitlines()[-25:])); sys.exit(1)
print("@@ OK")
