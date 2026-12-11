# CarKeychain

Started 2026-12-04. Workflow: G:\gimp-mcp\Projects\Workflow\SVG Creation\SVG_Creation_Workflow.md

## Goal
- What it's for: Two separate Bambu Lab P1S keychains, one per source image.
- Size: Initial SVG drafts use the workflow default of 70 mm artwork height.
- Colors: Red bodywork, black outlines and tires, silver-gray glass and trim. Charcoal preserves the Spitfire's interior details.
- Keep / drop: Keep the full car silhouette and drawn details. Exclude the transparent background and flatten shading.

## Versions

| Version | Date | What changed | Command |
|---|---|---|---|
| RedConvertible_v1 | 2026-12-04 | Initial flat-color trace | `python -I "G:/gimp-mcp/Projects/Workflow/SVG Creation/image_to_layers.py" "G:/Blender/blender-mcp/Projects/Keychain/CarKeychain/Images/Matte red convertible with black seam lines.png" "G:/Blender/blender-mcp/Projects/Keychain/CarKeychain/Drafts/RedConvertible_v1" --name RedConvertible --colors "Red=#F90101,Black=#030101,Silver=#9C9B9B" --bg alpha --height-mm 70 --up 2 --debug "G:/Blender/blender-mcp/Projects/Keychain/CarKeychain/Drafts/RedConvertible_v1/_labels.png"` |
| TriumphSpitfire_v1 | 2026-12-04 | Initial flat-color trace | `python -I "G:/gimp-mcp/Projects/Workflow/SVG Creation/image_to_layers.py" "G:/Blender/blender-mcp/Projects/Keychain/CarKeychain/Images/Matte red Triumph Spitfire decal.png" "G:/Blender/blender-mcp/Projects/Keychain/CarKeychain/Drafts/TriumphSpitfire_v1" --name TriumphSpitfire --colors "Red=#FA0201,Black=#040303,Silver=#ACABAB,Charcoal=#3D3D3C" --bg alpha --height-mm 70 --up 2 --debug "G:/Blender/blender-mcp/Projects/Keychain/CarKeychain/Drafts/TriumphSpitfire_v1/_labels.png"` |

| TriumphSpitfire_v2 | 2026-12-04 | Simplified small shaded regions while retaining charcoal seat lines | `python -I "G:/gimp-mcp/Projects/Workflow/SVG Creation/image_to_layers.py" "G:/Blender/blender-mcp/Projects/Keychain/CarKeychain/Images/Matte red Triumph Spitfire decal.png" "G:/Blender/blender-mcp/Projects/Keychain/CarKeychain/Drafts/TriumphSpitfire_v2" --name TriumphSpitfire --colors "Red=#FA0201,Black=#040303,Silver=#ACABAB,Charcoal=#3D3D3C" --bg alpha --height-mm 70 --up 1 --island 36 --flat 3 --flat-skip Black,Charcoal --debug "G:/Blender/blender-mcp/Projects/Keychain/CarKeychain/Drafts/TriumphSpitfire_v2/_labels.png"` |

| RedConvertible_v2 | 2026-12-04 | Cleaned color boundaries and closed interior gaps | `python -I "G:/gimp-mcp/Projects/Workflow/SVG Creation/image_to_layers.py" "G:/Blender/blender-mcp/Projects/Keychain/CarKeychain/Images/Matte red convertible with black seam lines.png" "G:/Blender/blender-mcp/Projects/Keychain/CarKeychain/Drafts/RedConvertible_v2" --name RedConvertible --colors "Red=#F90101,Black=#030101,Silver=#9C9B9B" --bg alpha --height-mm 70 --up 3 --island 45 --grow "Black=1.5" --map "#A80202=Red,#4F0101=Black" --debug "G:/Blender/blender-mcp/Projects/Keychain/CarKeychain/Drafts/RedConvertible_v2/_labels.png"` |
| TriumphSpitfire_v3 | 2026-12-04 | Cleaned color boundaries and closed interior gaps | `python -I "G:/gimp-mcp/Projects/Workflow/SVG Creation/image_to_layers.py" "G:/Blender/blender-mcp/Projects/Keychain/CarKeychain/Images/Matte red Triumph Spitfire decal.png" "G:/Blender/blender-mcp/Projects/Keychain/CarKeychain/Drafts/TriumphSpitfire_v3" --name TriumphSpitfire --colors "Red=#FA0201,Black=#040303,Silver=#ACABAB,Charcoal=#3D3D3C" --bg alpha --height-mm 70 --up 2 --island 45 --grow "Black=1.5" --map "#7A0201=Red,#777676=Silver" --debug "G:/Blender/blender-mcp/Projects/Keychain/CarKeychain/Drafts/TriumphSpitfire_v3/_labels.png"` |

## Final

- Current part: Approved SVGs finalized as `Final/RedConvertible` and `Final/TriumphSpitfire`. Both P1S 0.4 mm v1 builds passed the mesh, ironing, and 3MF checks. The standalone workflow command completed the builds in UTF-8 mode after the step runner hit a Windows decoding error.
- P1S nozzle variants: Both designs have validated 0.4 mm and 0.2 mm files in their v1 folders. The 0.2 mm files use the project-local template built from the installed Bambu Studio P1S presets, with 0.12 mm layers and top ironing.
- Renders: One tabletop image per design at `v1/Ad Images/Drafts/thumb_logo.png` in each keychain folder.
- Release: Both nozzle variants per design are packaged in each design's `v1/Release` folder with embedded tabletop covers, three linked thumbnail sizes, and a matching HTML description. All four passed the release discrepancy, settings, and mesh checks.
- Next: Confirm the 0.2 mm slice previews in Bambu Studio and test print as needed.

