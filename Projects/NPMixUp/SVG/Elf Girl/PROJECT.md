# Surprised Christmas Elf Girl

## Goal

Prepare aligned SVGs for the NPMixUp elf insert from the transparent original. Use 70 mm artwork height as a working scale. Flatten lighting and retain the raised-eye expression and hand pose.

## Colors

Green hat and outfit, red hat trim and collar and tongue, brown hair, skin, peach inner ears and nose, white cuffs and catchlights, black eyes and outlines, and gold pom-pom and button.

## Versions

| Date | Draft | Notes |
|---|---|---|
| 2026-12-09 | ElfGirl_v1 | Eight-color flat artwork. Cleaned color masks composited and exported with GIMP, then traced on a shared canvas. |
| 2026-12-09 | ElfGirl_v2 | 7 colors (peach -> skin). Flat image `Images\Elf Girl Flat v2.png` made FROM THE ORIGINAL by `Projects\NPMixUp\Scripts\elf_flat_from_original.py` (hue classes, shading merged, outlines kept) -> shapes match the original (v1 flat was a redraw: hat zigzag, ear, hair differed). Check `Drafts\ElfGirl_v2\_vs_original.png`. |

v2 trace:
```powershell
python -I "G:\gimp-mcp\Projects\Workflow\SVG Creation\image_to_layers.py" "G:\Blender\blender-mcp\Projects\NPMixUp\SVG\Elf Girl\Images\Elf Girl Flat v2.png" "G:\Blender\blender-mcp\Projects\NPMixUp\SVG\Elf Girl\Drafts\ElfGirl_v2" --name ElfGirl --bg alpha --height-mm 70 --colors "Green=#4F8213,Red=#ED171B,HairBrown=#A4511A,Skin=#F9C69D,White=#F9F4EF,Black=#18120F,Gold=#FFCA19" --up 3 --blur 1.35 --sigma 3 --island 145 --island-skip White --grow "Black=1" --debug "G:\Blender\blender-mcp\Projects\NPMixUp\SVG\Elf Girl\Drafts\ElfGirl_v2\_labels.png"
```

```powershell
python -I "G:\gimp-mcp\Projects\Workflow\SVG Creation\image_to_layers.py" "G:\Blender\blender-mcp\Projects\NPMixUp\SVG\Elf Girl\Images\Elf Girl Flat GIMP.png" "G:\Blender\blender-mcp\Projects\NPMixUp\SVG\Elf Girl\Drafts\ElfGirl_v1" --name ElfGirl --bg alpha --height-mm 70 --colors "Green=#4F8213,Red=#ED171B,HairBrown=#A4511A,Skin=#F9C69D,White=#F9F4EF,Black=#18120F,Gold=#FFCA19,Peach=#E5915C" --up 3 --blur 1.35 --sigma 3 --island 145 --grow "Black=1.3" --debug "G:\Blender\blender-mcp\Projects\NPMixUp\SVG\Elf Girl\Drafts\ElfGirl_v1\_labels.png"
```

The right-side hair has its own SVG, using HairRight (#863E13) to distinguish it from the front curls. The current export uses the palette above plus HairRight=#863E13.
