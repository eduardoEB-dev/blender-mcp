# ChubbyBeagle candle holder - full-size X2D print project

Open `ChubbyBeagleCandleHolder_X2D_optimized.3mf` in Bambu Studio. The original empty `ChubbyBeagleCandleHolder.3mf` is preserved.

24 printable parts, 24 arranged objects, eight plates. Eye domes are separate white objects; eye/eyelid/outline parts are black. Units are millimeters; no scaling. X2D 0.4 mm nozzle, Super Tack, PLA Basic profiles. A1 mini omitted by user choice: the full-size body does not fit its build volume; scaling would shrink the candle opening.

| Plate | Parts | Color | Orientation and settings |
|---|---|---|---|
| 1 | Body | White | Flat feet-joint face down; 0.16 mm; supported under muzzle/joints; model-started trees allowed |
| 2 | Feet and eye domes | White | Feet: broad body-joint plane down, 0.16 mm, fuzzy exposed surfaces. Eye domes: flat backs down, 0.12 mm, smooth. No supports |
| 3 | Arms, tail, four biscuits, four glue keys | White | Arms on flat top, tail on plug end, keys on broad faces; 0.16 mm; targeted supports; connectors solid |
| 4 | Ears, nose, eye/eyelid/outline parts | Black | Flat glue backs down; 0.12 mm; ear supports. White domes print separately on plate 2 |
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

The earlier baseline completed all eight Bambu Studio CLI slices. The eye-color correction moves only the two white domes to plate 2 and removes them from the black assemblies on plate 4. All 24 mesh resources and all 366,198 fuzzy face annotations are byte-identical to the baseline. Filament assignments, bed contact, plate bounds and >10 mm spacing on the changed white plate were checked. Automatic re-slicing is currently unavailable: Bambu CLI crashes on both the unchanged baseline control and corrected files. Reopen the updated project and re-slice in Bambu Studio before printing. No gcode is bundled.

Bambu retains overhang advisories on three plates: right ear (two thin ledge regions, including a glue-face step within the 0.2 mm first layer), hat (two small key-slot ceilings about 3 mm across), and cuff (two similar key-slot ceilings). Full tree supports are generated for the substantial curved undersides. Inspect these small joint features in Preview; the thin slots may bridge rather than accept tree tips. Enabling model-started trees did not remove the ear advisory, so the delivered file keeps the successfully tested plate-only settings on these pieces. Body's model-started support setting resolves its original warning. Physical print fit has not been tested.

Earlier baseline estimate (before the eye-color correction): 68.00 hours and 1613 g. Per-plate results and warnings: `ChubbyBeagleCandleHolder_X2D_validation.json`.

2026-11-15 eye-color correction: domes WHITE, eye/eyelid/outline parts BLACK. Blender already had these colors and required no geometry or material changes. Preview: `../../Renders/2026-11-15_print-optimize/eyes_corrected_front.png`.
