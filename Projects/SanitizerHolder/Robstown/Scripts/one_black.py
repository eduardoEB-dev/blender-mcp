"""Robstown: backing (slot 1, grey placeholder) + creases (slot 2) -> ONE black filament. 5 slots -> 4 (Black, Red, Green, White).
Works on the holder build's Work/<base>_seed.3mf, then converts + validates like sanitizer_holder.py and replaces the built 3MF.
Casing = white (slot 4) when the 4th argument is "white" (user choice v2 + v3), else black.
Run: python -I one_black.py <vN folder> [printer] [nozzle] [white]"""
import glob, json, os, re, subprocess, sys, zipfile
OUT = sys.argv[1]; PR = sys.argv[2] if len(sys.argv) > 2 else "X2D"; NZ = sys.argv[3] if len(sys.argv) > 3 else "0.4"
WF = r"G:\Blender\blender-mcp\Projects\Workflows"
seed = glob.glob(os.path.join(OUT, "Work", "*_seed.3mf"))[0]; base = os.path.basename(seed)[:-len("_seed.3mf")]
fixed, staged = (os.path.join(OUT, "Work", f"{base}_{k}.3mf") for k in ("oneblack", "oneblack_staged"))
WHITE = len(sys.argv) > 4 and sys.argv[4] == "white"
MAP = {1: 1, 2: 1, 3: 2, 4: 3, 5: 4}
with zipfile.ZipFile(seed) as z, zipfile.ZipFile(fixed, "w", zipfile.ZIP_DEFLATED) as o:
    for n in z.namelist():
        d = z.read(n)
        if n.endswith("model_settings.config"):
            d = re.sub(r'(key="extruder" value=")(\d+)"', lambda m: f'{m[1]}{MAP[int(m[2])]}"', d.decode())
            if WHITE: d = re.sub(r'<object id="\d+">\s*<metadata key="name" value="[^"]* - Casing"/>.*?</object>', lambda m: re.sub(r'(key="extruder" value=")\d+"', r'\g<1>4"', m[0]), d, flags=re.S)
            d = d.encode()
        elif n.endswith("project_settings.config"):
            c = json.loads(d); col = c["filament_colour"]; assert len(col) == 5, col
            new = ["#000000"] + col[2:]
            for k in ("filament_settings_id", "filament_colour_type", "filament_type"): c[k] = c[k][:4]
            c["filament_colour"], c["filament_multi_colour"] = new, new
            c["different_settings_to_system"] = c["different_settings_to_system"][:6]; d = json.dumps(c, indent=4).encode()
        o.writestr(n, d)
if os.path.exists(staged): os.remove(staged)
r = subprocess.run([sys.executable, "-I", WF + r"\3MF_Print_Optimize\convert_printer.py", fixed, staged, "--printer", PR, "--nozzle", NZ], capture_output=True, text=True)
if r.returncode or not os.path.exists(staged): sys.exit("ERROR convert:\n" + r.stdout[-1500:] + r.stderr[-1500:])
if subprocess.run([sys.executable, "-I", WF + r"\SVG Can Opener\validate_3mf.py", staged]).returncode: sys.exit("ERROR validation")
os.replace(staged, os.path.join(OUT, base + ".3mf")); print("wrote", os.path.join(OUT, base + ".3mf"), new)
