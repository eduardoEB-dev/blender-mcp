# SVG

Started 2026-12-14. Workflow: G:\gimp-mcp\Projects\Workflow\SVG Creation\SVG_Creation_Workflow.md

## Goal
- School panel ornament from v1/Images/Ornament.jpg
- Combined canvas 16.5 mm wide, estimated from the 100 mm base
- Navy dancer and two gold stars, transparent background
- Current part complete. Next, verify scale against the panel before extrusion.

## Versions

| Version | Date | What changed | Command |
|---|---|---|---|
| Ornament_v1 | 2026-12-14 | Approved manual redraw, aligned layers | python -I "G:/gimp-mcp/Projects/Workflow/SVG Creation/svg_to_layers.py" "G:/Blender/blender-mcp/Projects/Keychain/MTOrnament/v2/Images/SVG/Images/Ornament.svg" "G:/Blender/blender-mcp/Projects/Keychain/MTOrnament/v2/Images/SVG/Drafts/Ornament_v1" --name Ornament --colors 'Navy=#101E54,Gold=#EDAE19' --width-mm 16.22 |
| Ornament_v2 | 2026-12-14 | Curved hands, thumbs and pointed feet. | python -I "$w/svg_to_layers.py" "$o/Ornament.svg" $o --name Ornament --colors 'Navy=#101E54,Gold=#EDAE19' --width-mm 16.22 |
| Ornament_v3 | 2026-12-14 | Smaller hands, unchanged feet. Approved. | python -I "$w/svg_to_layers.py" "$o/Ornament.svg" $o --name Ornament --colors 'Navy=#101E54,Gold=#EDAE19' --width-mm 16.22 |

## Final

2026-12-14 — Approved Ornament_v3 copied to Final/Ornament. Use Ornament.svg for the combined artwork or Ornament_Navy.svg and Ornament_Gold.svg for aligned layers.

