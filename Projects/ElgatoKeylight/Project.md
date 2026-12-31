# ElgatoKeylight — snap-on grid for Key Light (reg)

## Context
- Blend: `G:\Blender\blender-mcp\Projects\ElgatoKeylight\Blender\Concepts_v1.blend` (built headless by `Scripts\concepts_v1.py`)
- Current part: user chose clamp-on (A); magnets later maybe. Fit clips v1 exported: `STL\FitTest_v1\` (6 single-hook clips, nub depth 10/14/18 × bite 1.5/2.5, ID = bump count on outer face 1-6; `Scripts\fit_clips_v1.py`, `Blender\FitClips_v1.blend`)
- 2026-12-21 measured (photos `Images\measurements\`, ±1-2mm): fin pitch ~6.3 (1/4"), fin ~1.5, gap ~4.7; rim depth ~20 = front smooth band ~5.5 + fins ~12 + back plate ~2.5. Solid 1/4"-threaded bosses on sides → keep clips clear. v1 clips superseded (nub in fin gap = ~12mm play). v2: `STL\FitTest_v2\` lip on face + finger hooks BACK edge (Air-style), rim depth sweep 18-23mm, ID = raised mm number (`Scripts\fit_clips_v2.py`, `Blender\FitClips_v2.blend`).
- User calipers/ruler: fin gap ~3/16"+ (~4.9mm), notch depth 6/16" (9.5mm, direction unclear: radial or front-back), fin run between solid blocks 2 15/16" (74.6mm). Back surface flat. v2 sweep widened to 8 clips 16-23mm (`FitClips_v2_all8.stl`, ID = raised number 16-23 on outer finger face).
- CORRECTED by user: fin gap width ~3/16" (~4.8mm); gap goes 1/4" (6.35mm) radially INTO the body (scissor test). Front-back edge depth still only photo est ~20 → the clip sweep answers it.
- 2026-12-21 late: clips 15-23 all FAILED. New plan = full perimeter ring, dovetailed pieces, teeth into front 1/4" of notches. Measured front 351.0x252.4, back 342.9x241.3.
- Blend now: `Blender\Ring_v1.blend` (`Scripts\ring_v1.py`): full ring, 4 corner pieces, R57, sleeve slopes in 12° after 9.5. Coupon v2 R57 OK.
- Next: see `HANDOFF.md` ▶ RESUME HERE — user prints ring v1 pieces TR+TL first

## Refs
- Reg grid (ChrisP v4): `STL\ChrisP_Elgato_Keylight_Grid_v4_BambuStudio.3mf`. 6 plates: frame 2 halves (dovetail), 2 brackets + 1/4" screws into light sides, grid halves 160x215 (10/20/30mm), stack w/ 4 clips. Frame inner ≈ 216 tall.
- Air grid: `STL\Elgato_Key_Light_Air_grid.3mf`. One piece 211x211x57, 22mm sleeve, 4 slotted cantilever tabs w/ rounded inward nub catch light's back edge.
- Example style user likes: `ExampleSTL\P2S_Drawer_Separator_and_poop_box.3mf` (multi-piece → reads as one seamless band, accent color stripe).
- Photos: `Images\` (200422 = Air, rest = reg). Reg side = ring of open heatsink fins all round; smooth front bezel; back plate overhangs fins.

- Someone else's mod: `Images\Screenshot 2026-12-21 201457.png`, `...201556.png`. Full-face grid (corners match light radius) + short sleeve over smooth front band only (fins open), held by 4 thin J-spring clips (2 top, 2 bottom) reaching back over the fins + 1 side thumb screw. Validates the fin-hook idea.
- Material: light runs warm → PETG/ASA for parts touching it, not PLA.

## Concepts (renders: `Renders\2026-12-21_snap-on-concepts\`)
- A Fin-Lock ring: ring + grid fence, 8 short cantilever fingers, nubs drop into fin gaps → whole unit pops on like Air. Ring printed as 4 corner pieces, glued/dovetailed once. Only 8 gaps covered (cooling ok).
- B Click grid: same fin-lock ring stays on light; grid stack clicks in/out w/ 4 thumb latches.
- C Magnetic: fin-lock ring + 6x3 magnets; grid rim w/ magnets slaps on.
