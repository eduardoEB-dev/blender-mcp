"""Bulk: X2D aux (side) fans OFF in every existing X2D 3mf (user rule 2026-12-04, see tmf_common.x2d_fan_off).
  python -I x2d_fan_off_bulk.py                      dry run over G:\\Blender\\blender-mcp + G:\\gimp-mcp (writes nothing)
  python -I x2d_fan_off_bulk.py --apply              edit in place; backs up the changed settings entries first
  python -I x2d_fan_off_bulk.py --restore <backup>   put the backed-up entries back
  [--root <dir> ...] limits the search.
Sets first_x_layer_fan_speed, first_x_layer_optional_fan_speed, additional_cooling_fan_speed, optional_cooling_fan_speed = 0
on every filament in Metadata/project_settings.config (+ Metadata/filament_settings_N.config if present). Part fan untouched.
Every other zip entry is copied byte-for-byte. Skips: sliced files (gcode inside would still run the fans: re-slice by hand),
non-X2D, non-Bambu, locked (open in Bambu Studio). Result lines: WOULD / FIXED / SKIP / LOCKED / ERROR / SUMMARY."""
import os, sys, json, zipfile, argparse, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from tmf_common import X2D_AUX_FAN

ap = argparse.ArgumentParser()
ap.add_argument("--apply", action="store_true"); ap.add_argument("--restore", default="")
ap.add_argument("--root", action="append", default=[])
a = ap.parse_args()
ROOTS = a.root or [r"G:\Blender\blender-mcp", r"G:\gimp-mcp"]
PS = "Metadata/project_settings.config"

def rewrite(path, new_entries):
    """Replace some entries of the zip at path, copy the rest byte-for-byte, then swap in atomically."""
    tmp = path + ".fanoff.tmp"
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w") as zout:
        for it in zin.infolist():
            zi = zipfile.ZipInfo(it.filename, it.date_time); zi.external_attr = it.external_attr
            zout.writestr(zi, new_entries.get(it.filename, zin.read(it.filename)), compress_type=it.compress_type)
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp) as z2:
        if z2.testzip() is not None or zin.namelist() != z2.namelist(): raise RuntimeError("verify: zip broken")
        for n in z2.namelist():
            if z2.read(n) != new_entries.get(n, zin.read(n)): raise RuntimeError("verify: entry %s differs" % n)
    try: os.replace(tmp, path)
    except Exception:
        os.remove(tmp); raise

if a.restore:
    man = json.load(open(os.path.join(a.restore, "manifest.json"), encoding="utf-8")); n = 0
    for e in man:
        ents = {name: open(os.path.join(a.restore, e["dir"], str(i)), "rb").read() for i, name in enumerate(e["entries"])}
        try: rewrite(e["path"], ents); n += 1; print("RESTORED", e["path"])
        except PermissionError: print("LOCKED", e["path"], "(close it in Bambu Studio, re-run --restore)")
        except Exception as x: print("ERROR", e["path"], x)
    print("SUMMARY restored %d / %d" % (n, len(man))); sys.exit(0)

def fix(cfg):
    """Zero the aux-fan keys; returns changed key names."""
    ch = [k for k in X2D_AUX_FAN if isinstance(cfg.get(k), list) and any(str(v) != "0" for v in cfg[k])]
    for k in ch: cfg[k] = ["0"] * len(cfg[k])
    return ch

bdir = os.path.join(HERE, "backups", "fan_off_" + time.strftime("%Y%m%d_%H%M%S"))
manifest, cnt = [], {"would": 0, "fixed": 0, "already": 0, "sliced": 0, "locked": 0, "error": 0, "other": 0}
for root in ROOTS:
    for r, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "node_modules", "backups")]
        for f in files:
            if not f.lower().endswith(".3mf"): continue
            p = os.path.join(r, f)
            try:
                with zipfile.ZipFile(p) as z:
                    names = z.namelist(); cfg = json.loads(z.read(PS))
                    if "X2D" not in str(cfg.get("printer_model", "")): cnt["other"] += 1; continue
                    orig = {PS: z.read(PS)}
                    for n in names:
                        if n.startswith("Metadata/filament_settings_") and n.endswith(".config"): orig[n] = z.read(n)
            except Exception: cnt["other"] += 1; continue
            ch = fix(cfg)
            if not ch: cnt["already"] += 1; continue
            if any(n.endswith(".gcode") for n in names):
                cnt["sliced"] += 1; print("SKIP sliced (gcode inside; re-slice by hand):", p); continue
            d = cfg.get("different_settings_to_system")      # mark per-filament change like apply_3mf.py does
            if isinstance(d, list):
                for i in range(1, min(1 + len(cfg.get("filament_type", [])), len(d))):
                    d[i] = ";".join(sorted(set(x for x in d[i].split(";") if x) | set(ch)))
            new = {PS: json.dumps(cfg, indent=4).encode("utf-8")}
            for n in orig:
                if n == PS: continue
                try:
                    fc = json.loads(orig[n])
                    if fix(fc): new[n] = json.dumps(fc, indent=4).encode("utf-8")
                except Exception: pass                      # not JSON: leave as is
            if not a.apply:
                cnt["would"] += 1; print("WOULD", p, "|", ", ".join(ch)); continue
            k = len(manifest); os.makedirs(os.path.join(bdir, str(k)), exist_ok=True)
            for i, n in enumerate(new): open(os.path.join(bdir, str(k), str(i)), "wb").write(orig[n])
            try:
                rewrite(p, new)
                manifest.append({"path": p, "dir": str(k), "entries": list(new)}); cnt["fixed"] += 1; print("FIXED", p)
            except PermissionError: cnt["locked"] += 1; print("LOCKED (open in Bambu Studio?):", p)
            except Exception as x: cnt["error"] += 1; print("ERROR", p, x)
if a.apply and manifest:
    json.dump(manifest, open(os.path.join(bdir, "manifest.json"), "w", encoding="utf-8"), indent=1)
    print("BACKUP", bdir, "(undo: python -I x2d_fan_off_bulk.py --restore \"%s\")" % bdir)
print("SUMMARY", " ".join("%s %d" % kv for kv in cnt.items()), "| dry run, add --apply" if not a.apply else "")
