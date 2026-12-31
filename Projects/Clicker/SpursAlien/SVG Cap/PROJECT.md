# SVG Cap

Started 2026-12-13. Workflow: G:\gimp-mcp\Projects\Workflow\SVG Creation\SVG_Creation_Workflow.md

## Goal
- What it's for: UFO clicker v6 cap paint -> crisp SVG regions (--cap-svg-top / --cap-svg-bottom), replaces per-triangle paint (zigzag in Bambu).
- Size: 45 x 45 mm = cap XY frame (model_cap.npz, center 0,0, x right, y up). Bottom set = seen THROUGH from the top (not mirrored).
- Colors: Black #090C1A, Red #FE026B, LightBlue #00F3E3, White #FAFCFE, Orange #FE8600 (v6 filaments).
- Keep / drop: source = user art Images\Saucer-Views.png Top/Bottom panels (aligned to the model paint: top 90% / bottom 99% label match; bottom = vertical flip).
  Top center inside the white ring = model's cyan disc (art there = dome, replaced by the alien head). Green #00FF00 outside the disc = background.
  Source PNGs made by ..\Scripts\cap_views.py (model renders) + inline crop/align (Source\*_art.png).

## Versions

| Version | Date | What changed | Command |
|---|---|---|---|
| CapTop_v1 | 2026-12-13 | first build | python -I image_to_layers.py "Images\CapTop_art.png" "Drafts\CapTop_v1" --name CapTop --colors "Black=#090C1A,Red=#FE026B,LightBlue=#00F3E3,White=#FAFCFE,Orange=#FE8600" --bg color --width-mm 45 --keep all --min-blob 30 --debug "Drafts\CapTop_v1\_labels.png" |
| CapBottom_v1 | 2026-12-13 | first build | python -I image_to_layers.py "Images\CapBottom_art.png" "Drafts\CapBottom_v1" --name CapBottom --colors "Black=#090C1A,Red=#FE026B,LightBlue=#00F3E3,White=#FAFCFE,Orange=#FE8600" --bg color --width-mm 45 --keep all --min-blob 30 --debug "Drafts\CapBottom_v1\_labels.png" |

Checker: CapTop Black thin<0.4mm 33% (thin ring lines, as in the model paint); CapBottom LightBlue thin 17% (outer rim line). Widths are top-view; on the sloped surface they are wider.

## Final
- Final\CapTop\ <- Drafts\CapTop_v1 (2026-12-13)
- Final\CapBottom\ <- Drafts\CapBottom_v1 (2026-12-13)
