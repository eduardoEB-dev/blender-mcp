# Local Boundary Audit — ChubbyBeagle Tongue Socket

Date: 2026-11-22
Budget: 1/1 headless Blender execution consumed. Read-only. No geometry modified.

## Confirmed Findings

**Mesh state (S0_Core_original, read from ChubbyBeagleTongueSocket_proto.blend):**
- 199,284 faces, 106,811 verts, 306,343 edges
- **0 boundary edges** — mesh is fully closed
- **0 non-manifold edges** — mesh is manifold
- Connectivity source: `S0_Core_original` object from the prototype blend, read headlessly

**Zone face count (from stage1_faces.npz):**
- Zone mask selects **53,055** face indices
- Connected-component analysis finds **1 component of 51,789 faces**
- **1,266 zone faces unaccounted** for (see UNVERIFIED below)

**Deletion simulation (largest component, 51,789 faces):**
- Component bounding box: 50.3 × 30.1 × 38.8 mm — this is a large facial region, not a small socket
- **189 new boundary edges** created
- **0 cross-component edges** — no unexpected connections between components
- **Tongue distance:** 306.9 mm (from `V5_PlushTongue` at (220.08, 4.21, -1.32))
- Deleting the component would leave an **open 189-edge boundary** — non-manifold result

**Tongue identity:**
- `V5_PlushTongue` found in blend at (220.08, **+4.21**, -1.32)
- Stage0 records tongue seat offset (+220.08, **-305.14**, -1.32)
- Y-coordinate differs by ~309 mm — see UNVERIFIED below

## UNVERIFIED

### 1. Tongue coordinate discrepancy
`V5_PlushTongue` Y=+4.21 in blend vs stage0 offset Y=-305.14. The script matched by name substring `"tongue"`. It is unconfirmed whether this is the correct tongue object or whether the Y coordinate in stage0 refers to a different reference frame. Tongue proximity conclusions are unreliable until resolved.

### 2. Face count discrepancy
Zone mask selects 53,055 face indices but only 51,789 belong to the single connected component. The 1,266 unaccounted faces are not explained — they may be duplicate indices in the `poly` array, faces that fall outside the component graph due to a bug in the adjacency walk, or faces on a separate disconnected island. The boundary edge count of 189 is derived from this component and its completeness is unconfirmed.

### 3. Boundary loop topology
189 boundary edges is a large number for a "socket" cut. It is **unconfirmed** whether these edges form:
- a single closed loop (valid hole boundary),
- multiple closed loops, or
- open chains (invalid — would require re-stitching).

No vertex-degree analysis (checking that every boundary vertex has exactly 2 boundary edges) was performed. The boundary is **not confirmed to be a single closed organic contour**.

### 4. Manifold ≠ self-intersection-free
The mesh is confirmed manifold and closed. This says nothing about self-intersections. The failed Boolean in stage1 (90,566–90,569 non-manifold overfull edges, 0 boundary edges, ~6× area) is consistent with coincident/back-to-back sheets — a self-intersection class of defect that a manifold check does not detect. Manifold topology is a necessary but not sufficient condition for a clean repair boundary.

## Organic vs Rectangular

The 189 boundary edges follow existing mesh edges — they are not a rectangular box cut. However, the component bounding box (50.3 × 30.1 × 38.8 mm) is much larger than a targeted socket. Whether the boundary conforms to the organic chin curve or approximates the rectangular socket box from stage1_classify (AX=[462.9,-8.35,0]) was not assessed in this audit. Path-check data (p50 offset 0.31–0.37 mm, max 4.0–6.26 mm) suggests the box is a coarse approximation of the organic surface.

## Original vs Deletion-Induced Defects

| Defect | Original mesh | After deletion |
|--------|--------------|----------------|
| Boundary edges | 0 | 189 |
| Non-manifold edges | 0 | 189 (new boundary) |
| Cross-component connections | 0 | 0 |
| Self-intersections | unknown | unknown |

All defects are deletion-induced. The original mesh is clean on topological grounds.

## GO/NO-GO

**NO-GO** for face deletion as a repair path.

The zone is a large 51,789-face patch — not a small localized socket. The boundary topology (closed loop vs open chains) is unconfirmed. The tongue identity is unconfirmed. 1,266 zone faces are unaccounted. None of the three blocking issues can be resolved without further data, and the execution budget is exhausted.

Face deletion of this component would:
- Create a 189-edge open boundary (non-manifold result)
- Remove a large facial region, not just a socket
- Leave an open mesh requiring full re-stitching — not a targeted repair

A different strategy is needed. Options include: localized remesh of the socket region only, sculpt-based fill, or a targeted boolean with a conformal (non-rectangular) cutter derived from the actual chin geometry.
