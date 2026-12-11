# Task

SVG Cup Append — Spurs_v4 art (6 colors) onto cooler cup front, raised relief, cup only.

## Inputs
- SVG layer set: `G:\gimp-mcp\Projects\Spurs\Final\Spurs_v4` (6 layers: Teal #008EA9, Pink #EB2F84, Orange #ED9119, Black #111111, White #FFFFFF, Grey #989697; 138.23×70.00 mm; viewBox 6655×3370)
- Base 3MF: `G:\Blender\blender-mcp\Projects\NewCupProject\Final\Cooler Coozie Cup Base - Final.3mf`

## Output
- `G:\Blender\blender-mcp\Projects\NewCupProject\Final\Spurs Coozie Cup - Final.3mf`

## Decisions
- Target: cup only
- Outline color: White
- Art size: native 138 mm overflows 60 mm grip guard → `--width-mm 60`
- Work folder: `G:\Blender\blender-mcp\Projects\NewCupProject\SpursCup`

## Command template
```
python -I cup_append.py "G:\gimp-mcp\Projects\Spurs\Final\Spurs_v4" "G:\Blender\blender-mcp\Projects\NewCupProject\Final\Cooler Coozie Cup Base - Final.3mf" "G:\Blender\blender-mcp\Projects\NewCupProject\Final\Spurs Coozie Cup - Final.3mf" --work "G:\Blender\blender-mcp\Projects\NewCupProject\SpursCup" --outline White --width-mm 60 --dry-run
```
(from `G:\gimp-mcp\Projects\Workflow\SVG Cup Append\`)
