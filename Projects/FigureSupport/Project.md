# Peanuts Figure Package Stands

## Context
- Blend: `Projects/FigureSupport/Blender/Peanuts_Bases_Lightweight.blend`
- Current part: TBD
- Next: TBD


## Status
Current revision: removed the rear half-oval from all three lightweight bases at user request. User reports the Hot Wheels stand remained stable in a tip test without rear support. Rear base now ends at Y=4.8 mm, just behind the back slot wall. Preserved PEANUTS front, 8.998 mm front lip, 10.998 mm rear lip, and 38.999 mm side uprights. All three meshes checked manifold and a single connected component. Overwrote the existing Lightweight Blender file, preview, and three Lightweight STLs; STL dimensions verified. New overall depths: 37.35125, 47.35125, 42.35125 mm for 3 15/16 in, 8 3/8 in, and 6 in packages respectively. Physical stability of these new variants remains untested. Earlier rear-frame and volume descriptions below are historical.

### Previous lip correction
Correction after user review: all three lightweight bases now match the Hot Wheels lip heights, independent of bottom-to-plastic clearance. Front lip top is 8.998 mm above the resting surface; rear lip top is 10.998 mm; end uprights remain 38.999 mm. Measured directly from the Hot Wheels model and verified by downward ray checks at three positions along each front/rear lip on every base. Previous variable-height center rails were trimmed while preserving the exact Hot Wheels end-upright shape. Updated existing lightweight Blender file and preview, and overwrote all three existing Lightweight STLs. All meshes remain manifold and one connected component; exported dimensions verified. Earlier front-height and volume figures below are superseded.

### Previous upright revision
Latest revision: lightweight bases now include the original Hot Wheels end-upright geometry, positioned at each package's left/right ends. User clarified support comes from these tall end sections, while the front slot/rail stays at its current height. Uprights retain the Hot Wheels height (38.999 mm above the resting surface), cross-section, and 2.205 mm slot gap; only their lateral spacing changes for each base width. Same height was chosen as a starting point rather than scaling height by package width. Physical stability remains unverified.

Updated [Peanuts_Bases_Lightweight.blend](Blender/Peanuts_Bases_Lightweight.blend) and [Lightweight_Preview.png](Blender/Lightweight_Preview.png). Overwrote all three existing `Peanuts_Base_*_Lightweight.stl` files in [STL](STL/) as explicitly requested. Meshes remain single connected manifold solids, and exported STL dimensions were verified. Earlier volume-reduction figures below describe the version BEFORE adding uprights and are superseded. Current solid volumes: 20,891.72 mm³ (3 15/16 in), 38,969.32 mm³ (8 3/8 in), 26,464.48 mm³ (6 in).

### Earlier lightweight revision
Latest version: [Peanuts_Bases_Lightweight.blend](Blender/Peanuts_Bases_Lightweight.blend). User requested less filament: trim front sides around PEANUTS with padding and replace the rear rectangle with an open half-oval support joining the ends. Front apron tapers into the full-width slot with 3 mm side/bottom logo borders. Rear frame has nominal 6 mm thickness in plan. Slot fit, retaining rails, and through-cut lettering with counter bridges are preserved.

Solid mesh volume reductions versus the full-plate through-cut version: 38.86% (3 15/16 in), 53.65% (8 3/8 in), 50.73% (6 in). Actual filament reductions depend on slicer settings. All three meshes verified manifold and a single connected component; physical stability remains unverified. Preview: [Lightweight_Preview.png](Blender/Lightweight_Preview.png). New `Peanuts_Base_*_Lightweight.stl` files exported into [STL](STL/), with STL dimensions checked. Use these for the reduced-material design. Previous files are preserved.

### Previous versions and exports
STL exports complete in [STL](STL/): three separate `Peanuts_Base_*_ThroughCut.stl` files. Binary STL triangle counts and dimensions verified against Blender; coordinates are millimetres, each export centered in X/Y and resting at Z=0. Scene layout is preserved.

Current version: [Peanuts_Bases_ThroughCut.blend](Blender/Peanuts_Bases_ThroughCut.blend). User clarified lettering must go all the way through so the resting surface is visible, like the Hot Wheels design. All three logos now cut through the full 4 mm base floor. Short 1.2 mm bridges retain the enclosed P and A centers. Dimensions, logo sizes, and slot fit match the engraved version. Each finished mesh was verified manifold and a single connected component. Earlier engraved versions are preserved and hidden in the current scene. Preview: [ThroughCut_Preview.png](Blender/ThroughCut_Preview.png).

### Earlier recessed version
Latest version: [Peanuts_Bases_Engraved.blend](Blender/Peanuts_Bases_Engraved.blend). User requested PEANUTS SVG engraving, scaled down as needed to keep bases compact. Each front apron extends only 6 mm; final draft depths are 61, 81, and 71 mm in measurement-table order. Widths and slots are unchanged. SVG lettering is recessed 0.8 mm, approximately 56.17, 82.29, and 69.23 mm wide respectively. All three meshes have zero non-manifold edges after engraving; material removal was verified. Smallest-base render checked in [Engraving_Preview.png](Blender/Engraving_Preview.png). Plain drafts remain saved separately and hidden in the engraved scene.

Logo source: `D:/gimp-mcp/Projects/SVG/SVGPeanuts/Drafts/Peanuts_v1/Peanuts_Black.svg`. Imported SVG geometry was welded to remove coincident points before boolean subtraction. Footprint stability and physical slot fit still need checking.

Three plain draft bases modeled and saved in [Peanuts_Bases_Draft.blend](Blender/Peanuts_Bases_Draft.blend). Original scene preserved in [Before_Peanuts_Bases.blend](Blender/Before_Peanuts_Bases.blend); existing Hot Wheels object is hidden in the draft scene. All three draft meshes have zero non-manifold edges. Physical fit and stability remain unverified.

User confirmed package cardboard thickness matches Hot Wheels. Reused the existing slot gap, measured from mesh coordinates as approximately 2.205 mm. This is the slot gap, not a measurement of cardboard thickness.

Draft footprints (width × depth): 108.0125 × 55 mm, 220.725 × 75 mm, and 160.4 × 65 mm, respectively in the measurement table's order. Each base has a 4 mm floor, rounded edges, and two retaining rails. Rail rises above the slot floor are 10 mm, 10 mm, and 6.4375 mm, keeping them below the corresponding plastic clearances. Depths are provisional pending package height/projection and stability checks. No print exports yet.

## Goal
Create a separate display stand/base for each Peanuts figurine package. The intended display orientation and contact method still need confirmation; initial assumption is that figures remain in their original packaging and the packages stand upright.

## Existing Blender scene
- User reports Blender MCP is running.
- Current scene contains a Hot Wheels stand/design.
- Requested future change: remove the Hot Wheels element and replace/adapt it with a normal base suitable for these packages.
- Scene has not been inspected. Confirm which objects are branding versus reusable stand geometry before editing. Preserve a copy of the existing design before removal.

## Reference images
- [20261112_205257.jpg](Images/20261112_205257.jpg): yellow/orange POP MART card with a large clear blister containing Peanuts characters.
- [20261112_205304.jpg](Images/20261112_205304.jpg): Peanuts Flying Ace ReAction figure on a tall card, with the clear blister on the lower left.
- Photos are visual references, not calibrated dimension sources.
- [SideToSIde.png](Images/SideToSIde.png): green indicators mark the left and right card edges on the Flying Ace package. User confirmed the supplied side-to-side measurements are overall package/card widths.

## Measurements supplied by user
The supplied sizes are side-to-side package/card widths, illustrated by the green edge indicators in SideToSIde.png. The user corrected the first entry to 3 15/16 in wide with 9/16 in from the bottom edge to the plastic. The withdrawn 4 1/4 in width and its earlier 7/16 in clearance belong to a Hot Wheels package, which the user expects to fit the existing Hot Wheels base; exclude that package from these new stands. Mapping the three remaining widths to specific packages/photos remains unconfirmed.

| Package/card width | Metric equivalent | Bottom edge to clear covering | Metric equivalent |
| --- | --- | --- | --- |
| 3 15/16 in | 100.0125 mm | 9/16 in | 14.2875 mm |
| 8 3/8 in | 212.725 mm | 1 5/8 in | 41.275 mm |
| 6 in | 152.4 mm | 5/16 in | 7.9375 mm |

Bottom-to-clear-covering measurements are understood provisionally as the exposed cardboard distance from the bottom edge to the blister. Confirm measurement direction and whether projecting blister flanges are included. These distances are not yet approved slot depths or support heights.

## Design direction
- User prefers a normal base and is open to recommendations.
- User considered PEANUTS lettering similar to the packaging but is concerned it could take too much space.
- Preliminary recommendation: compact rectangular base with rounded corners and a slot supporting the cardboard bottom edge, subject to confirmation of the intended contact method.
- Start with a plain base. Optional recessed PEANUTS lettering on the front face could add branding without enlarging the footprint, provided the face is tall enough for legible lettering.
- Size the footprint for stability once package height, width, blister projection, and weight distribution are known. Do not finalize dimensions from photos alone.
- Keep retaining lips/supports clear of the blister and avoid tight contact that could crease or scuff the card.
- Use separate fitted variants if the packages require different clearances.

## Clarifications needed before modeling
1. Which package/photo does each confirmed width (3 15/16 in, 8 3/8 in, and 6 in) belong to? Confirm the number of Peanuts packages needing stands.
2. Should the stands support complete unopened packages upright by the cardboard bottom edge?
3. Resolved: user confirms cardboard thickness matches the Hot Wheels package; use the existing stand's slot gap.
4. Confirm the meaning of the bottom-edge-to-clear-covering distances.
5. Obtain overall height and blister projection for each package after mapping the supplied widths.
6. Confirm upright versus slightly reclined display and plain versus optional front lettering.
7. If these are for 3D printing, confirm printer/build area, material, and nozzle size before selecting fit tolerances and final export settings.

## Next steps after clarification
1. Update this document with confirmed measurements and preferences.
2. Completed: inspected the current Blender scene, preserved the Hot Wheels design, and created all three draft bases.
3. Review drafts and confirm package heights/projections to verify stability and adjust footprints. Check physical slot fit.
4. Prepare print exports once draft dimensions are finalized.
