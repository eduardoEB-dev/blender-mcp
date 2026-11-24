# X2D 3MF build notes (draft)

## Geometry (mm, all centered ~origin, lie flat, z from -1)
| Part | X | Y | Z |
|---|---|---|---|
| FitTest | 109.7 | 96.0 | 24 |
| BandBottom | 158.0 | 151.7 | 10 |
| BandTop (full) | 165.5 | 174.4 | 15 |
| BandTop_Red | 121.6 | 160.1 | 12 |
| BandTop_White | 121.6 | 160.1 | 15 |
| Holder | 120.2 | 117.1 | 91 |

Red & White: same footprint, nested heights (12 vs 15) -> red sits inside/over white?
Full BandTop = red+white union (165.5 x 174.4).

## A1 mini 3mf reference (CatInHatCH_A1_Mini_optimized.3mf)
- 1 object per part, identity mesh; build item transform = 90deg Z-rot + translate
- Flat <build> (no <plate> elements) — plates = virtual 256x256 grid cells
  (verified across 101 repo 3mf files; all flat)
- 3 plates: BandTop | BandBottom | Holder. FitTest excluded.
- Metadata: plate_N.json+png, project_settings.config, model_settings.config,
  cut_information.xml, filament_sequence.json, slice_info.config
- App BambuStudio-02.08.04.57, layer 0.2, nozzle 0.4, supertack plate

## Snoopy X2D ref
- 9 items in 6 cells = 6 plates (matches plate PNGs)
- Items carry mirror/rot transforms (e.g. -1,0,0 / 0,1,0 / 0,0,-1)

## Open questions
1. X2D: which parts per plate? guess: P1=BandBottom+Red+White (fits 256), P2=Holder, FitTest excluded
2. Is full BandTop.stl a spare (red+white replace it)?
3. Orientation: A1 parts rotated 90deg in build; keep flat orientation
4. Colors: red part -> red filament? white -> white? X2D AMS colors?
