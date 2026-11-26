#!/usr/bin/env python3
"""Clear residual P1S/X1C fields in both output 3MF files.

Fields to blank out (set to empty string) so Bambu Studio uses X2D defaults:
- change_filament_gcode
- machine_start_gcode
- machine_end_gcode
- default_filament_profile (array elements)
- default_print_profile
- print_settings_id

Strategy: for each of these, replace the JSON value with "" (empty string),
or for array elements, replace each entry with "".
"""
import json, os, zipfile

FILES = [
    "HW_CAN25_x2d_optimized.3mf",
    "HW_CAN33_x2d_optimized.3mf",
]

# Keys that should be cleared to empty string
CLEAR_KEYS = {
    "change_filament_gcode",
    "machine_start_gcode",
    "machine_end_gcode",
    "default_print_profile",
    "print_settings_id",
}

for fname in FILES:
    path = os.path.join(".", fname)
    print(f"\n=== {fname} ===")

    # Read all entries
    zin = zipfile.ZipFile(path, 'r')
    entries = {}
    for info in zin.infolist():
        entries[info.filename] = zin.read(info.filename)
    zin.close()

    ps_key = "Metadata/project_settings.config"
    ps = json.loads(entries[ps_key].decode('utf-8'))

    changed = []

    def clear_key(obj, path_str):
        """Clear a key in a nested dict."""
        for k in list(obj.keys()):
            if k in CLEAR_KEYS:
                old = obj[k]
                obj[k] = ""
                changed.append(f"{path_str}.{k}")
            # Check nested dicts
            if isinstance(obj[k], dict):
                clear_key(obj[k], f"{path_str}.{k}")
            # Check arrays of dicts
            elif isinstance(obj[k], list):
                for i, item in enumerate(obj[k]):
                    if isinstance(item, dict):
                        clear_key(item, f"{path_str}[{i}]")

    # Top-level clear
    clear_key(ps, "$")

    # default_filament_profile is an array of strings - clear each
    if "default_filament_profile" in ps and isinstance(ps["default_filament_profile"], list):
        if ps["default_filament_profile"]:
            old = ps["default_filament_profile"]
            ps["default_filament_profile"] = [""] * len(old)
            changed.append("$.default_filament_profile (cleared array)")

    # Per-object filament refs (CAN25 specific: objects array)
    if "objects" in ps:
        for i, obj in enumerate(ps["objects"]):
            for k in list(obj.keys()):
                if "filament" in k.lower() and "profile" in k.lower():
                    if obj[k]:
                        obj[k] = ""
                        changed.append(f"$.objects[{i}].{k}")

    # Write back
    if changed:
        new_ps = json.dumps(ps, indent=2, ensure_ascii=False)
        tmp = path + ".tmp"
        zout = zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED)
        for name, data in entries.items():
            if name == ps_key:
                zout.writestr(name, new_ps.encode('utf-8'))
            else:
                zout.writestr(name, data)
        zout.close()
        os.replace(tmp, path)
        print(f"Cleared {len(changed)} field(s):")
        for c in changed:
            print(f"  - {c}")
    else:
        print("No fields to clear")

    # Verify zip integrity
    z = zipfile.ZipFile(path)
    bad = z.testzip()
    print(f"Zip OK: {bad is None}, entries: {len(z.namelist())}")
    z.close()

print("\nDone.")
