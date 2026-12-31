# Cover

## Context
- Blend: `G:\Blender\blender-mcp\Projects\Cover\Cover.blend`
- Current part: pen clip (opening faces front, pen pushed front→back) added to coverBase front wall (opposite hinges) → `STL\coverBase_penclip.stl`
- Next: user prints on A1 mini, reports pen fit (tune `OPEN_W` / `BORE_R` in `Scripts\pen_clip.py`)

## Pen clip
- Script: `Scripts\pen_clip.py` (headless: `blender -b --factory-startup --python pen_clip.py`)
- Source: `STL\coverBase.stl` (129.6×88.4×12.1, hinges at +Y, front wall outer face y=0, 0.8 thick)
- Pen 8 mm dia, 143 mm long. Bore 8.0 (truncated-teardrop roof), snap opening 6.8 + 45° lead-in chamfers, ring wall 1.45, opening -Y (front, pen pushed toward wall; v1 opened +Z, user rejected)
- 40 mm long, centered x=64.8, ring separated from 1.2 mounting plate by 0.8 gap (both arms flex)
- Flat on bed, overhangs ≤45°, no supports. Result 129.6×100.0×12.1, manifold. Printer: A1 mini only
- Tune: tighter → OPEN_W 6.6; looser → OPEN_W 7.0
