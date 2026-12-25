# ChubbyBeagle hybrid neck seam and print orientation
**Design-review checkpoint · 2026-11-22**

**Recommendation.** Keep Option A as the exterior seam strategy and retain two loose square keys on an interior glue land. The 45° rear plane substantially improves nominal head contact and reduces steep downward-facing area, but it places a curved seam across the smooth rear skull and creates an acute rear edge. The large 45° patch also places the estimated head centroid just 1.8 mm inside the contact hull. This is a concept comparison. Final seam tracing, part construction and export remain pending.

## Inputs and scope

- Source is the visible V5 core `_TMP_Head_V5SmoothEyes_UpperFace` in `ChubbyBeagleCandle.blend`, at 1 unit/mm. No screenshot was available in the turn. The trial takes the written proposal to mean the plane rises toward the back (+Y), while the user permits adjusting its position and slope.
- The core geometry was read in headless Blender 5.1.2. Only numerical samples, source triangle arrays and presentation figures were written. No mesh objects, pockets, geometry builds or STLs were created. The original source SHA-256 still matches the first checkpoint. Existing checkpoint files were retained.
- The print study uses the two proposed V5 core pieces. Nose, ears, eyes and tongue remain separately printed as documented in the ChubbyBeagle print notes. The overlay shows those fitted parts and arms as context; the tongue uses the seated translation from the project notes. Hat, feet, tail and bowl are outside these two studied print poses.
- Option A follows a candidate crease inferred from 2° radial profiles and then transitions to an internal land at Z 174 mm. These are candidate seam locations; the chin and side pocket junctions still need a true, approved seam loop. Option B is a complementary height field with the same front surface, a rounded 4 mm transition band parameter, and a plane at 45° to horizontal. In the main trial the plane crosses Z 174 mm at Y +34 mm from the neck axis. The lower portion of the trial is assigned to the body, including the rear rise.

## Nominal comparisons at full scale

| Check | A · Natural crease | B · Front crease and 45° rear plane |
|---|---:|---:|
| Head orientation | Upright on its lowest interface patches | Tilted with rear plane on the bed |
| Head nominal contact area | 9.3 cm², several separate patches | 39.2 cm², one contiguous planar region in the sample |
| Head contact bounding rectangle | 99.0 × 50.3 mm | 93.8 × 49.9 mm |
| Head centroid margin to contact hull | +5.4 mm | +1.8 mm |
| Body orientation | Upright on the existing feet-joint plane | Same; 45° interface faces upward |
| Body projected contact | 179.9 cm² | 179.9 cm² |
| Body centroid margin to contact hull | About 70 mm | About 69 mm |
| Head steep downward exterior | 57.2 cm² | 39.9 cm² |
| Head steep downward hidden interface outside contact | 72.7 cm² | 31.0 cm² |
| Body steep downward exterior | 10.4 cm² | 23.1 cm² |
| Body steep downward new interface | 0 cm² for this height-field concept | 0 cm² for this height-field concept |
| Head print envelope | 148.8 × 145.5 × 94.5 mm | 148.8 × 149.1 × 118.3 mm |
| Body print envelope | 186.0 × 164.9 × 138.4 mm | 186.0 × 164.9 × 169.3 mm |
| Gross shared interface | 83.1 cm² | 117.5 cm² |
| Exterior seam | Candidate natural neck break, with side and tongue-pocket details to resolve | Up to 39.8 mm above the natural rear line; visibly crosses the skull |
| Sampled smaller edge angle, rear p10 / median | 39.5° / 43.2° | 30.1° / 38.3° on the planar rear section |
| Assembly | Straight nominal −Z; contoured seating land with vertical keys | Same nominal insertion; rear ramp increases the seam length and adds seating sensitivity to warping and bed-edge growth |

Estimates use a 0.75 mm interface grid, 1.5 mm vertical integration for a uniform-density centroid, source-triangle intersections and face-normal area. The centroid estimate omits 202 odd-crossing ray columns because solid intervals cannot be safely paired there. This makes the narrow B margin particularly provisional. The overshoot of the mathematical height-field plane below the head was effectively 0 mm in the core sample. On the same plane, the reference nose vertex minimum was +100.5 mm, ears +19.5/+38.1 mm, eyes +93.6 mm, and seated tongue +47.9 mm. The tongue straddles the trial front interface in assembly, so its contact ownership and insertion order need checking. It is a separate print. The measurements describe bounds and samples, with no stable first-layer or slicer claim.

The area estimates use downward faces steeper than 45° from vertical and exclude bed contact. Summing head exterior and off-bed interface gives about 130 cm² for A and 71 cm² for B, a 45% reduction by this proxy. The body increases from about 10 to 23 cm² of steep exterior, mainly associated with the retained rear shape and existing socket/underside regions. Some steep faces can bridge or self-support, and some supports may start on the model. Support volume, toolpath, scars and removal access need a slicer preview. The chin, cheek transitions and socket rims should be checked for support contact in either orientation. B trades a large first layer against rear seam visibility, build-plate texture and elephant-foot risk. A concentrates more of the head's support burden under the muzzle and on hidden interface areas; its four contact patches make brim and first-layer continuity worth checking. Preserve the bearing land and the visible edge when placing supports.

Both core poses fit within the published X2D envelope at 1:1, including the 235.5 × 256 × 256 mm dual-nozzle envelope. The most space-constrained core axis is still at least 49.5 mm below that envelope in the shown orientations. Brim, support and slicer exclusion zones remain unchecked. [Bambu Lab X2D specification](https://store.bblcdn.com/s1/default/51cfa300ccf54616a32c8de18065851d/X2D_spec.pdf)

### Hybrid sensitivity

| Trial | Contact | Centroid margin | Max rear rise above the candidate crease |
|---|---:|---:|---:|
| 45°, Z 174 at rear +48 mm | 8.6 cm² | −8.1 mm | 20.3 mm |
| 45°, rear +42 mm | 21.7 cm² | −4.0 mm | 29.9 mm |
| 45°, rear +34 mm | 39.2 cm² | +1.8 mm | 39.8 mm |
| 30°, rear +42 mm | 5.7 cm² | −21.4 mm | 12.0 mm |
| 55°, rear +42 mm | 36.0 cm² | +6.5 mm | 46.0 mm |

In the sampled family, shortening or flattening the plane reduces the visible rear line's rise but shifts the head centroid outside the contact hull. The steeper option improves static stability at the cost of an even higher line. Neither estimated bond area nor a broad print footprint demonstrates strength. The acute edge at the B rear plane suggests a thin unsupported wedge; the trial A edge angles also fall below the general ~60° guideline, so its hidden lead-in needs refinement near the crease. The exterior seam and exact Tier 2 thickness bands must be measured on saved meshes when authorized.

### Assembly concept

Use two loose nominal 8 × 8 × 10 mm square keys spaced 24 mm center to center on the central land, with pockets along model Z. First-pass pocket allowance is 0.15 mm per side and 0.10 mm per end, about 8.30 mm square and 5.10 mm deep on each side, with entrance chamfer and interior glue relief to be designed. Both trial height fields share the same central land. All 54 central pocket-envelope probes were in stock, with minimum sampled distance to the original exterior of 27.4 mm. This is a feasibility indication; the actual pocket-to-exterior wall, clearance to adjacent fittings, bonding area after relief, glue volume, seating and insertion sweep need saved joint geometry. The height field is vertically single-valued, so it has no nominal vertical undercut by itself. That property does not validate real part insertion, feature interference, or full seating. Start with the documented PLA print baseline and choose an adhesive compatible with the actual filament and finish before testing the fit.

## Gates and evidence

| Gate | Status | Evidence or remaining work |
|---|---|---|
| G1 Source | PASS for source identification and recorded baseline | V5 core confirmed, original hash matched. Inherited print-profile failures remain, including 423 degenerate faces, 48 zero-length edges and 794 duplicate vertices. |
| G2 Seam | A UNVERIFIED; B FAIL on concealment for the illustrated plane | Matched front/side/rear overlays, sections and close-ups. The tested B line crosses the exposed skull. A needs final picks, minimum overhang, edge-angle review and approval. |
| G3 Connector | PASS for concept selection | User agreed to loose square keys in general. Pocket sizes, exact seats and assembly plan await later approval. The contoured joint is Tier 2. |
| G4 Exterior | UNVERIFIED for a split | Source hash matched. Design overlays reuse source coordinates. Saved exterior comparison awaits the split. |
| G5a Mesh and self-intersection | UNVERIFIED for the proposed joint | Shared validator previously terminated with IndexError. No substitute scan was used. Inherited source print-profile failures remain. |
| G5b Insertion | UNVERIFIED | Straight axial concept only. Actual swept collision and seating checks require saved parts. |
| G5c Walls and glue | UNVERIFIED | Sampled stock, gross interface and nominal clearances reported. Actual edge thickness, glue volume, wetted contact and fit need later checks. |
| G5d Surface quality | UNVERIFIED | Matched source/overlay close-ups show seam placement and B's visible transition. The gate requires actual before/after flat, grazing and zebra views at three or more angles plus a close-up, measured comparison to a clean reference band, and appearance acceptance. No cut surface exists to measure. |
| G6 Readiness | PASS for reporting the evidence limit | Core envelope checked at concept level. Neither the joint nor whole model has reached Geometry Valid in this study. Slicer and physical fit unverified. |
| G7 Physical fit | UNVERIFIED | Tier 2 coupon recommended after design and validator resolution. |
| G8 Report | PASS for this checkpoint | Figures, scripts, raw sampling results, hashes and validator reproduction details saved in the isolated directory. |

See [validator reproduction](validator_reproduction.md), [trial seam overlay](hybrid_seam_overlay.png), [both print orientations](print_orientations.png), [bed contact](head_bed_contact.png), [matched seam close-ups](matched_seam_closeups.png), [true geometry sections](hybrid_sections.png) and [raw metrics](metrics.json).
