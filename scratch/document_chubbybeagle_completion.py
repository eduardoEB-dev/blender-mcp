from pathlib import Path
import json
base=Path('Projects/SnoopyCandle');folder=base/'STL/ChubbyBeagle';validation=json.loads((folder/'ChubbyBeagleCandleHolder_X2D_validation.json').read_text());total=sum(p['hours'] for p in validation['plates']);mass=sum(f['total_used_g'] for p in validation['plates'] for f in p['filaments'])
notes='''# ChubbyBeagle candle holder - full-size X2D print project

Open `ChubbyBeagleCandleHolder_X2D_optimized.3mf` in Bambu Studio. The original empty `ChubbyBeagleCandleHolder.3mf` is preserved.

24 printable parts, 22 arranged objects (two registered parts per eye), eight plates. Units are millimeters; no scaling. X2D 0.4 mm nozzle, Super Tack, PLA Basic profiles. A1 mini omitted by user choice: the full-size body does not fit its build volume; scaling would shrink the candle opening.

| Plate | Parts | Color | Orientation and settings |
|---|---|---|---|
| 1 | Body | White | Flat feet-joint face down; 0.16 mm; supported under muzzle/joints; model-started trees allowed |
| 2 | Feet | White | Broad body-joint plane down; 0.16 mm; no supports |
| 3 | Arms, tail, four biscuits, four glue keys | White | Arms on flat top, tail on plug end, keys on broad faces; 0.16 mm; targeted supports; connectors solid |
| 4 | Ears, nose, both complete eye sets | Black | Flat glue backs down; 0.12 mm; ear supports; eye parts retain registration |
| 5 | Hat | Brown | Upright; hidden underside supported; 0.12 mm; 8 mm brim |
| 6 | Brim | Brown | Largest nearly flat face down; 0.12 mm; supports |
| 7 | Back/side band (cuff) | Beige | Upright; underside supported; 0.12 mm; 8 mm brim |
| 8 | Tongue | Red | Hidden back toward bed; 0.12 mm; supports and brim |

4 walls and 15% gyroid, except solid connectors. Outer walls 40 mm/s, outer acceleration 1000 mm/s2, precise Z on. Support top gap 0.275 mm. Smooth curved parts use back/scarf seams and inner-outer-inner walls; fuzzy parts have no scarf. Each plate uses a single color, so no inter-color swaps are needed within a plate.

## Fuzzy skin

Only exposed body, arms and feet are painted fuzzy: 0.2 mm thickness / 0.6 mm point distance. Global and ordinary object fuzzy settings remain `none`; explicit face painting enforces texture on exposed faces and blocks it on mating surfaces. Plugs, sockets, glue faces, connector holes and a 1.2 mm border stay smooth. Bambu's saved round-trip retained all 366,198 painted face annotations. The connectors, eyes, ears, nose, hat, band, tongue and tail are smooth. STL files do not contain slicer settings; use this 3MF to retain the painting.

## Vertex reduction

All 24 parts were assessed. Export geometry decreased from 5,357,476 to 768,342 triangles (85.66% fewer). Most large smooth parts keep about 10%; sensitive fitted parts keep more geometry, and simple connectors keep their original profiles. Maximum checked joint movement is 0.02370 mm. All exported meshes are closed after exact-coordinate welding; no collapsed triangles. The live Blender save was independently checked from disk.

Full-resolution scene: `../../Blender/SnoopyCandle_V4_pre_all_parts_reduce.blend`. Original detailed exports remain in `Current_Parts`; additional raw full-resolution exports are in `../FullRes/2026-11-15_ChubbyBeagle`. Reduced exports are in `Reduced_Parts`; their `REDUCTION_REPORT.md` lists every part. Old modeling scripts depending on vertex indices require the full-resolution source.

## Slice verification and preview advisories

All eight plates completed Bambu Studio CLI slicing successfully; no gcode conflicts. The delivered package's geometry, settings and painted masks exactly match that successful slice input. It is an editable project without bundled gcode; re-slice after loading your actual filament presets.

Bambu retains overhang advisories on three plates: right ear (two thin ledge regions, including a glue-face step within the 0.2 mm first layer), hat (two small key-slot ceilings about 3 mm across), and cuff (two similar key-slot ceilings). Full tree supports are generated for the substantial curved undersides. Inspect these small joint features in Preview; the thin slots may bridge rather than accept tree tips. Enabling model-started trees did not remove the ear advisory, so the delivered file keeps the successfully tested plate-only settings on these pieces. Body's model-started support setting resolves its original warning. Physical print fit has not been tested.

'''
notes+=f'Estimated total from this profile: {total:.2f} hours and {mass:.0f} g. Per-plate results and warnings: `ChubbyBeagleCandleHolder_X2D_validation.json`.\n'
(folder/'ChubbyBeagleCandleHolder_PRINT_NOTES.md').write_text(notes,encoding='utf-8')
# Clarify the full-resolution safety set and reduced STL usage.
p=folder/'Current_Parts/README.txt';s=p.read_text();p.write_text('FULL-RESOLUTION SAFETY EXPORTS retained before vertex reduction.\nUse ../Reduced_Parts for the lighter STLs, or ../ChubbyBeagleCandleHolder_X2D_optimized.3mf for the configured print project.\n\n'+s)
p=folder/'Reduced_Parts/README.txt';s=p.read_text();p.write_text('REDUCED PRINT EXPORTS. Full-resolution copies are retained in ../Current_Parts and the pre_all_parts_reduce Blender backup.\nThese STLs do not carry fuzzy-skin painting, supports or colors. Use ../ChubbyBeagleCandleHolder_X2D_optimized.3mf to retain those settings.\n\n'+s)
p=base/'Project.md';s=p.read_text(encoding='utf-8');entry='- 2026-11-15 ALL PRINT PARTS REDUCED + X2D 3MF COMPLETE: user requested Reduce Num Of Vertices on all parts, then print optimize. 24 assessed; full-res export 5,357,476 -> 768,342 tris (-85.66%). Workflow Collapse first pass repaired via triangulated source + zero-weight locks on sensitive geometry; most smooth parts ~10%, body/tail/nose/tongue retain more for fit, 8 simple connectors unchanged. Max checked joint move 0.02370 mm; all 24 reduced STL exact-weld checks closed / no collapsed tris. Live saved + independently checked from disk; blend 483 -> 376.67 MB. Full-resolution scene `Blender/SnoopyCandle_V4_pre_all_parts_reduce.blend`, old exports `STL/ChubbyBeagle/Current_Parts`, additional `STL/FullRes/2026-11-15_ChubbyBeagle`. New reduced STLs `STL/ChubbyBeagle/Reduced_Parts`. Printable project `STL/ChubbyBeagle/ChubbyBeagleCandleHolder_X2D_optimized.3mf` (17.27 MB): 8 single-color plates, flat faces down where available, 4 walls/15% gyroid, .16 fuzzy / .12 smooth, supported curves. Brown hat/brim; beige cuff; black ears/nose/eyes (all eye parts black); red tongue; white body/arms/feet fuzzy; tail and connectors white smooth. Explicit fuzzy face masks exclude all joints +1.2 mm border (.2 thickness/.6 spacing), 366,198 face annotations preserved by Bambu round-trip. All 8 plates CLI sliced successfully; final payload matches tested input. Small joint-overhang advisories on right ear / hat / cuff documented in `ChubbyBeagleCandleHolder_PRINT_NOTES.md` and validation JSON. A1 mini skipped by explicit user choice (body ~231 mm). Source empty 3MF preserved. Current part: print project complete. Next: inspect joint advisories in Bambu Preview, select actual filament presets, re-slice/test print. Earlier vertex-index-dependent scripts must use the full-resolution backup.\n'
s=s.replace('## Context\n','## Context\n'+entry,1);p.write_text(s,encoding='utf-8')
p=Path('Projects/Workflows/Reduce Num Of Vertices/Project.md');s=p.read_text(encoding='utf-8');s+='\n| 2026-11-15 | SnoopyCandle V4 current 24 printable parts | all current print parts | export tris 5,357,476 -> 768,342 (-85.66%) | max checked joint 0.02370 mm | Live; saved + checked from disk. Initial ratio .1 opened some complex raw-ngon meshes; refined from triangulated protected sources, Collapse with zero-weight locks on sensitive vertices. Most smooth parts ~10%, sensitive parts retain more, 8 simple connectors unchanged. All reduced exports closed after exact weld. 483 -> 376.67 MB. Full res: pre_all_parts_reduce.blend, Current_Parts exports and STL/FullRes/2026-11-15_ChubbyBeagle. Detailed report: ChubbyBeagle/Reduced_Parts/REDUCTION_REPORT.md. |\n';p.write_text(s,encoding='utf-8')
p=Path('Projects/Workflows/3MF_Print_Optimize/Project.md');s=p.read_text(encoding='utf-8');s+='\n| 2026-11-15 | `SnoopyCandle/STL/ChubbyBeagle/ChubbyBeagleCandleHolder.3mf` empty template -> `ChubbyBeagleCandleHolder_X2D_optimized.3mf` | 24 parts / 22 objects / 8 plates | User authorized import, orientation, colors, vertex reduction and fuzzy joint protection. Full-size X2D; A1 skipped by user choice. 4 walls/15% gyroid, .16 fuzzy/.12 smooth, smooth mating faces via explicit fuzzy paint (.2/.6 texture, 1.2 mm smooth border), 366,198 face annotations round-tripped. Brown hat/brim, beige cuff, black ears/nose/eyes, red tongue, white body/arms/feet; white smooth tail/connectors. Flat print faces down, targeted trees/brims, gap .275. Inline core mesh resources avoid external-resource importer crashes in hand-built package. Settings/ZIP/payload checks passed. All 8 plates sliced successfully, final payload matches tested input; small right-ear/hat/cuff joint-overhang advisories remain documented with geometry inspection. Re-slice actual filament presets. Plans ChubbyBeagleCandleHolder_X2D*.json, print notes and validation JSON beside output. |\n';p.write_text(s,encoding='utf-8')
print('Recorded reductions, print settings and all slice checks. Estimated total',round(total,2),'h',round(mass),'g')
