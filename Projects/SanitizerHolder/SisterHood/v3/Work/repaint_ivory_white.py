#!/usr/bin/env python3
"""Recolor the Ivory part of SisterHood_v3 to White.

In this 3MF, color is determined by per-part extruder metadata in
Metadata/model_settings.config:
  extruder 1 = White (#FFFFFF)
  extruder 2 = Navy   (#2E3548)
  extruder 3 = Ivory  (#F4EDE5)
  extruder 4 = White  (#FFFFFF)  -- already a valid extruder (White part uses it)

The White part already uses extruder 4, so we simply reassign the Ivory part
to extruder 4. No new extruder is added.
"""

import shutil
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


def find_3mf(input_dir: Path) -> Path:
    candidates = sorted(input_dir.glob("*.3mf"))
    if not candidates:
        sys.exit(f"No .3mf files found in {input_dir}")
    if len(candidates) > 1:
        sys.exit(f"Multiple .3mf files found: {[c.name for c in candidates]}")
    return candidates[0]


def patch_model_settings(xml_bytes: bytes) -> bytes:
    """Change the Ivory part's extruder from 3 to 4."""
    root = ET.fromstring(xml_bytes)
    patched = 0
    for part in root.iter("part"):
        name_md = part.find("metadata[@key='name']")
        part_name = name_md.get("value") if name_md is not None else "?"
        ext_md = part.find("metadata[@key='extruder']")
        if ext_md is None:
            continue
        if part_name == "Ivory" and ext_md.get("value") == "3":
            print(f"  Patching part '{part_name}': extruder 3 -> 4")
            ext_md.set("value", "4")
            patched += 1
        else:
            print(f"  Leaving part '{part_name}': extruder {ext_md.get('value')}")
    if patched != 1:
        sys.exit(f"Expected to patch exactly 1 part, patched {patched}")
    return ET.tostring(root, xml_declaration=True, encoding="UTF-8")


def main() -> None:
    base = Path(__file__).resolve().parent
    input_dir = base.parent
    input_3mf = find_3mf(input_dir)
    out_name = input_3mf.name.replace(".3mf", "_ivory_white.3mf")
    output_path = input_dir / out_name

    if output_path.exists():
        sys.exit(f"Output already exists: {output_path}. Remove it or use a different name.")

    print(f"Input:  {input_3mf}")
    print(f"Output: {output_path}")

    with zipfile.ZipFile(input_3mf, "r") as src:
        entries = {info.filename: src.read(info.filename) for info in src.infolist()}

    if "Metadata/model_settings.config" not in entries:
        sys.exit("Metadata/model_settings.config not found in 3MF archive")

    print("Patching model_settings.config:")
    entries["Metadata/model_settings.config"] = patch_model_settings(
        entries["Metadata/model_settings.config"]
    )

    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as dst:
        for name, data in entries.items():
            dst.writestr(name, data)

    print(f"Wrote: {output_path}")
    print("Done. The Ivory part is now assigned to extruder 4 (White).")


if __name__ == "__main__":
    main()
