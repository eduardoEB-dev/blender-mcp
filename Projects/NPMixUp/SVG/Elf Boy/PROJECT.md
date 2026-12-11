# Surprised Cartoon Elf Boy

## Goal

Prepare matching SVG layers for the NPMixUp elf boy insert at a working height of 70 mm. Trace the original character with smooth shared boundaries and flat fills.

## Palette

Green clothing, red hat band and collar and tongue, brown hair, darker right-side hair, face skin, darker right ear, lighter hands, white cuffs and catchlights, black eyes and outlines, gold pom-pom and button, and peach nose and inner ears. The ear, hands, and right hair are independent layers for the same depth treatment as the elf girl.

## Versions

| Date | Draft | Notes |
|---|---|---|
| 2026-12-09 | ElfBoy_v1 | Eleven aligned color SVGs. The cleaned masks were composited in GIMP and traced on a shared canvas. |

```powershell
python -I "G:\gimp-mcp\Projects\Workflow\SVG Creation\image_to_layers.py" "G:\Blender\blender-mcp\Projects\NPMixUp\SVG\Elf Boy\Images\Elf Boy Flat GIMP.png" "G:\Blender\blender-mcp\Projects\NPMixUp\SVG\Elf Boy\Drafts\ElfBoy_v1" --name ElfBoy --bg alpha --height-mm 70 --colors "Green=#4F8213,Red=#ED171B,HairBrown=#A4511A,HairRight=#863E13,Skin=#F9C69D,EarRight=#F0B487,Hands=#FFDAB3,White=#F9F4EF,Black=#18120F,Gold=#FFCA19,Peach=#E5915C" --force --up 3 --blur 1.05 --sigma 3 --island 115 --grow "Black=1.1" --debug "G:\Blender\blender-mcp\Projects\NPMixUp\SVG\Elf Boy\Drafts\ElfBoy_v1\_labels.png"
```
