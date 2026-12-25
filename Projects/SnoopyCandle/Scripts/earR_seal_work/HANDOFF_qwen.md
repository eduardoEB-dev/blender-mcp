# EarR handoff (2026-11-25, read-only pass done; NOTHING in Blender changed)

The current task is the right-ear repair. The proposed full-slot seal and cutter re-crop are awaiting the user's decision. STL export is paused. Revisit export only when the user explicitly requests it.

Live session: ChubbyBeagleCandle.blend, dirty/unsaved. Bridge: `python run.py <script>` (socket 9876); prints stdout.
Use `print()`; `result=` alone prints nothing.

## Live state verified
- `_TMP_Head_V5_EarRSealed` visible, 356,106 v. `_TMP_PREVIEW_EarR_Seated` visible, loc (220,0,0), shares mesh `PlushEarR` with hidden `V5_PlushEarR`.
- `_TMP_CUT_EarR_v1` hidden, 746,114 f. `_preJunction` fake user. `_TMP_Head_V5_EarLSealed` hidden.
- `_TMP_DIAG_EarR*` are all hidden.
- Trial meshes `_TMP_TRY_R1C/D/F/G/L/T`, `R2L` have **0 users**, so they are lost on save or reload. R1G = the rejected candidate.
- Discrepancies:
  - `_TMP_Hat_GreenCurve` is lifted to loc z +120.69. All analysis used the seated pose (translation 0).
  - `V5_PlushEarL` is at loc (46.27,0,0). The preview EarL is at 220.
  - `V5_Brim` y +0.431 is unchanged.

## Overlaps (scripts ro_ovloc / ro_ovprof / ro_earchk / ro_ovclean)
- The fitR metric only reaches 1.0 mm from the cutter and 0.3 mm from the original. Because of that cap, the "original" values 0.293/0.292/0.287 were capped too.
- Front 0.488 @ (523.16,-24.51,234.84):
  - This is a strip about 18 mm long at x 517-524, y -25..-20, z 232.6-250.7.
  - It is a FOLDED ear-mesh flap, about 5 um thick, 0.49 off the real ear wall and buried about 3 mm in the head.
  - The original showed the same flap (0.345-0.475).
- Top 0.326 @ (517.05,-18.47,255.69): also a fold (ear self-crossings at (517.34,-18.29,256.28)). The brim is 9.7 mm away and does not affect this.
- `V5_PlushEarR` has 8,488 self-crossing pairs (7,446 of them in the plug at h 552.3-556) and 4,121 fold faces (>120°).
- On clean ear faces, the cutter-based overlap is ≤0.069 everywhere, which is voxel tolerance. **No real seating interference was found.**
- 2 ear verts above the crop are inside the sealed head. The deepest is 0.15 @ (510.15,-14.72,264.59), the ear guide front corner under the brim.

## Seal failure (ro_band / ro_strip)
- The "34 mm wall face" is the KEPT original **floor-plane strip**: faces 154740/154736/154733 (+19 more, 181.7 mm²), h 552.384-552.389, z 259.50-264.98.
- The cutter seat cap (h 552.388) lies within -3.9..+0.8 um of it over z 259.51-260.36, y -14.2..15.3. They are near-coplanar and cross.
- The kept slot walls (y≈-17 / +18, z 257.06-260.23) sit about 0.15 off the cutter walls and have 0.5 mm spikes at x 514.7-515.2, y 18.
- 476/488 R1G crossings are on those faces.
- The left ear has no such strip, which is why its cut worked.
- A band at z 259.62-260.62 is NOT enough:
  - the seal edge is at 259.50;
  - the walls start at 257.06;
  - the strip faces run to 264.98;
  - the crop corner at 260.62 would still sit on the strip.

## Proposed (await user)
Seal the whole guide slot above the current seal:
- Fill the strip and both slot walls from about z 256.5 up to the brim underside at z 264.98.
- Stop at the slot rim edge, and keep the back-corner exterior faces (h≈560.4, y 21.5-24, z 260.5-263.8) untouched.
- Re-crop the cutter (same cutterR method) above the head top, at about z 265.5, then re-run vcheckR.
- Then recut and run crossR/fitR. In fitR, use r 3 for the original and exclude ear fold faces.

Images: `Renders/2026-11-25_earR-overlap-seal-map/`.
