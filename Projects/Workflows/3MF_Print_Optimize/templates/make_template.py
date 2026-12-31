# Build a printer template (project settings only) from a 3mf saved by Bambu Studio on that printer.
# python -I make_template.py <src.3mf> <NAME e.g. X2D_0.4> [--bed "Supertack Plate"]
# Writes templates/<NAME>.json = {"source", "bed", "settings"}. Also refreshes filament_keys.json
# (every key Bambu's system filament profiles define = per-filament keys in project settings).
import sys, os, json, glob, zipfile, argparse
ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("name"); ap.add_argument("--bed", default="Supertack Plate")  # user rule 2026-12-26: never Textured PEI
a = ap.parse_args()
here = os.path.dirname(os.path.abspath(__file__))
c = json.loads(zipfile.ZipFile(a.src).read("Metadata/project_settings.config"))
PROF = r"C:\Program Files\Bambu Studio\resources\profiles\BBL"
def resolve(kind, name):
    """System profile by name, inherits chain flattened (None if not found)."""
    idx = {}
    for p in glob.glob(os.path.join(PROF, kind, "**", "*.json"), recursive=True):
        try: j = json.load(open(p, encoding="utf-8")); idx[j.get("name")] = j
        except Exception: pass
    out, n = {}, name
    while n in idx:
        out = {**idx[n], **out}; n = idx[n].get("inherits")
    return out or None
d = c.get("different_settings_to_system") or []
if d and d[0]:
    sysp = resolve("process", c.get("print_settings_id"))
    for k in [k for k in d[0].split(";") if k]:
        if sysp and k in sysp:
            v = sysp[k]; v = v[0] if isinstance(v, list) else v
            old = c[k]; c[k] = [str(v)] * len(old) if isinstance(old, list) else str(v)
            print("reset template process diff %s: %s -> %s" % (k, old, c[k]))
        else: print("WARN template process diff %s kept (no system value)" % k)
for i, f in enumerate(d[1:-1]):
    if f: print("WARN template filament %d diffs kept: %s" % (i + 1, f))
if a.bed: c["curr_bed_type"] = a.bed
c.pop("different_settings_to_system", None)
json.dump({"source": os.path.abspath(a.src), "bed": c.get("curr_bed_type"), "settings": c},
          open(os.path.join(here, a.name + ".json"), "w", encoding="utf-8"), indent=1)
print("wrote", a.name, "|", c["printer_settings_id"], "|", c["print_settings_id"], "| filaments", c["filament_settings_id"],
      "| bed", c.get("curr_bed_type"))
prof = r"C:\Program Files\Bambu Studio\resources\profiles\BBL\filament"
keys = set()
for p in glob.glob(prof + r"\**\*.json", recursive=True):
    try: keys |= set(json.load(open(p, encoding="utf-8")))
    except Exception: pass
keys -= {"type", "name", "from", "instantiation", "inherits", "setting_id", "filament_id", "compatible_printers",
         "compatible_printers_condition", "compatible_prints", "compatible_prints_condition", "version", "description"}
if keys:
    json.dump(sorted(keys), open(os.path.join(here, "filament_keys.json"), "w"), indent=0)
    print("filament_keys.json:", len(keys), "keys")
