# Teddy Candle — M4e: concealed tail joint (design proposal, NOT built) — 2026-11-21

Source: original TeddyFull_orig.stl (3ed3b721), after the M4b repair (no vertex moved). Nothing was cut or modified for this proposal. The M4d test pieces are kept as a reference only.

## Why M4d is rejected
The flat cut at +0.4 mm puts the seam **on the ball**, about 0.4 mm above the crease. The body keeps a flat disk with a 0.4 mm raised collar. Once assembled, the seam reads as a ring around the tail (preview column 3).

## Proposed joint: crease-floor seam with a plug-and-socket that self-centres

| Element | Value |
|---|---|
| Visible seam | Bottom of the original crease where the ball meets the body: a closed loop, radius 5.9–6.7 mm, within −0.55 to +0.15 mm of Tripo's seam plane. Found per 3° slice as the ball-wall/body-surface corner, smoothed over 21° |
| Concealment | The ball overhangs the seam by **0.50–0.56 mm all the way round** (no exposed angle). The seam lies on the existing contact line, the same dark line the uncut model already shows (preview column 1) |
| Exterior change | **None.** Body ribs and quilting, and the tail ball, stay verbatim. No surface reconstruction is needed because no body surface is exposed |
| Lead-in cone | Starts at the seam and bisects the crease fold, running about 1.5 mm inward and 0.5–0.8 mm deep. Edge angles at the seam are **127–132° on both pieces**, so no knife edge. It is never an undercut relative to the insertion axis |
| Plug / socket | Straight wall with 2° draft down to a flat floor 4.0 mm below Tripo's plane. **Insertion depth 3.8–4.1 mm.** Plug Ø about 9–10 mm, following the seam's shape |
| Material moved | Body material inside the socket (orange in the sections), roughly 0.25 cm³, becomes part of the tail plug. The total model volume is unchanged |
| Body behind the socket | 50 mm of solid body along the tail axis. The socket cannot break through |
| Clearance (proposed) | Cone: 0 mm (line contact; the tail seats on the cone and the seam closes). Straight wall: 0.15 mm per side. Floor: 0.2 mm glue gap |
| Hidden alignment (after the exterior is approved) | Ø4 × 3 mm peg in the floor. The tail tip nub needs a fixed rotation, so add a key (flat or off-centre pin) |
| Assembly | Push the tail in along its axis n = (0, 0.93, −0.37). Glue on the cone and floor |
| Print | Body upright: the socket axis is 22° below horizontal, so its roof is an overhang. Use a teardrop roof if bridging is poor. Tail: plug up, with small tree supports under the ball (or print it on its side) |

## Build method (after approval)
This is a local operation, with no Boolean against the detailed mesh:
1. Cut the original mesh exactly along the seam loop. Vertices are inserted only on existing edges.
2. Build one interface surface (cone, wall and floor) whose rim is the seam loop. Stitch it to the tail patch (closing the tail) and, flipped, to the body patch (forming the socket).
3. Apply the clearances by offsetting the socket faces only. Validate the same way as M4d: watertight, exterior verbatim, no self-intersection, edge angles, volume.

## Alternatives considered
- **Localized surface rebuild under the tail:** not needed. It only helps when part of the body surface is left exposed, and this seam exposes none.
- **Overlapping lip or skirt on the tail:** it would add material outside the original exterior, which changes the look.
- **Flat or recessed saddle at the M4d plane:** keeps a visible ring on the ball. Rejected.
- **Keep the tail attached (no cut):** zero seam. Best if the tail is the same filament as the body and printing it in one piece is acceptable (the body prints upright; the tail ball needs support either way).

## Files
- `40_section_sagittal.png`, `40_section_transverse.png`: real sections through the original.
- `42_exterior_preview_sheet.png`: original / proposed / rejected M4d, under grazing light. The seam is drawn as a 0.15 mm dark line, a worst-case glue line.
- `41_*.png`: the individual preview renders.

---
# v2 (same day): appearance check and seating design

## Seam correction
The v1 seam was smoothed over 21°, which pulled it up to 0.8 mm off the true crease. At some angles it sat about 0.3 mm out on the body (visible in the v2 seam-detail inset).

The seam is now re-extracted every 2°:
- each slice of the original is chained into an ordered outline;
- the seam point is the sharpest concave turn (the crease corner) near the first estimate;
- 1 outlier slice (258°) is replaced from its neighbours;
- slice-to-slice step is at most 0.16 mm.

Result:
- Seam radius 5.5–7.3 mm, height −1.1 to +0.1 mm. It is organic, not circular, as you accepted.
- **Ball overhang over the seam: 0.69–1.14 mm all round.** The v1 figure was 0.50.

## Appearance (identical cameras and sun per row)
- **Preview method:** a shader projects the seam onto the original surface per pixel, computed from the measured crease (radius and height per angle). Nothing floats and no geometry is added. The tail is tinted as its separate colour.
- `51_assembled_preview_sheet.png` covers back, both sides, top, bottom and back 3/4. Columns: original uncut / proposed (tail colour + 0.1 mm seam) / seam only (red 0.2 mm).
- `51b_context_sheet.png` is a wide view.
- **Result:** the seam lies on the existing ball/body contact line and coincides with the colour boundary. There is **no flat body cap, raised ring or ledge** in any view. The body exterior and the tail ball are verbatim.

## Seating and relief (answers "could a zero-clearance cone block seating?")
The v1 full-length zero-clearance cone could hold the tail proud: printed cones touch at their highest error point.

v2 design:
- **Land:** 0.5 mm at the seam, 0 clearance. This is the only designed contact and it closes the seam.
- **Cone relief:** 0.10 mm.
- **Walls:** 0.15 mm per side.
- **Floor:** 0.30 mm glue gap.

A 0.1 mm oversize land stands the tail off by at most 0.12 mm axially. That is less than the 0.30 mm floor gap, so the tail always seats on the land and never bottoms out first.

**Recommended before the full print:** a fit coupon (the tail plus a roughly 20 mm disc of body around the socket) to tune the land clearance (−0.05 / 0 / +0.05 mm) to your printers.

## Wall thickness and glue (24 half-sections)
- **Edge angles at the seam:** 125° or more on both pieces.
- **Body:** wall reaches 0.8 mm within 0.92 mm of the seam and 1.2 mm within 1.32 mm. Minimum wall more than 2 mm from the seam is 1.47 mm, at 255°.
  - The thinner material right at the seam is the solid obtuse corner of the crease, not a free-standing wall.
  - At depths −1.0 and −2.5 mm there is at least 3 mm of body around the socket (plan section).
- **Tail lip:** reaches 0.8 mm within 0.80 mm of the seam. The plug itself is solid, about Ø8–9 mm.
- **Insertion:** 3.5–4.1 mm.
- **Glue:** space about 33 mm³, bond area about 196 mm².
- **Key:** D-flat chord on the −e1 side (up the back), 1.0 mm in from the plug wall. No separate pin.

## Files (v2)
- `51_assembled_preview_sheet.png`, `51b_context_sheet.png`, `50_*.png`
- `52_section_sagittal_v2.png`, `52_section_transverse_v2.png`: tail and body, plug, socket, clearances, with a ~10× seam-detail inset.
- `53_plan_sections_v2.png`: plan sections at −1.0 and −2.5 mm with the D-flat key.
- `joint_v2_checks.json`: per-angle table.
- The v1 figures (`40_*`, `41_*`, `42_*`) are superseded and kept for history.
