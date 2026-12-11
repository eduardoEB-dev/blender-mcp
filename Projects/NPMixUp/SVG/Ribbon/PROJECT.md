# NPMixUp ribbon SVG layer set

## Goal

Bambu Studio SVGs for the NPMixUp ribbon, retaining the existing 115.78 × 59.82 mm canvas. Use separate files for the front red panel, both back red tails together, gold, and cream. Keep the large star and attached gold trim.

## Versions

| Date | Draft | Result |
|---|---|---|
| 2026-12-09 | Ribbon_v1 | Four aligned files and all-colors preview. Checker flagged small red islands and 0.15% overlap. Audit verified file completeness and stopped when Pillow tried to open the SVG source. |

```powershell
python -I "G:\gimp-mcp\Projects\Workflow\SVG Creation\svg_to_layers.py" "G:\Blender\blender-mcp\Projects\NPMixUp\SVG\Ribbon.svg" "G:\Blender\blender-mcp\Projects\NPMixUp\SVG\Ribbon\Drafts\Ribbon_v1" --name Ribbon --colors "Red=#C91319,BackRed=#A70D12,Gold=#FFCD12,Cream=#FFF1D6"
```

## Star and swoosh update

Ribbon_v1 now has six aligned files, including the large star and attached swoosh as independent gold parts. The combined preview and checker image were regenerated.

```powershell
python -I "G:\gimp-mcp\Projects\Workflow\SVG Creation\svg_to_layers.py" "G:\Blender\blender-mcp\Projects\NPMixUp\SVG\Ribbon.svg" "G:\Blender\blender-mcp\Projects\NPMixUp\SVG\Ribbon\Drafts\Ribbon_v1" --name Ribbon --colors "Red=#C91319,BackRed=#A70D12,Gold=#FFCD12,Cream=#FFF1D6,Star=#FFD42B,Swoosh=#F2BA12"
```
