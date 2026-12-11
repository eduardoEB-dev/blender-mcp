# Sanitizer Holder

## Context
- Current part (2026-12-11): Snowman v3 released as Snowman Hand Sanitizer Holder Keychain for X2D and A1 mini in Final/Snowman. Four approved colors, red casing, two alignment biscuits, lowered mouth, and approved Christmas renders. Both files passed configuration and seven-mesh validation.
- Next (Snowman): test print and check bottle fit.
- Blend: `Projects/SanitizerHolder/Providence/v2/Providence_v2 Sanitizer Holder.blend`
- Current part: Stitch v3 RELEASED (2026-12-05, step.py workflow v1.6): title "Festive Blue Monster Sanitizer Holder", `Final/Stitch/Festive Blue Monster Sanitizer Holder X2D.3mf` (X2D only, A1mini skip 7 colors > 4, 10 meshes, validation PASS 0 FAIL 0 WARN, designer TryCatch Designs, 3 thumbnails = front+back pair hero, internal names stripped, christmas theme renders, test renders OK, 60mm cap-down no-base, 2-biscuit joint, face 60.00x66.64, relief Pink 0.3 / Navy 0.6 / White 1.5). Power Puff set (2026-12-04): BlueGirl/RedGirl/GreenGirl v1 all RELEASED — BlueGirl "Blue Girl Sanitizer Holder" X2D 8 meshes, RedGirl "Red Girl Sanitizer Holder" X2D 9 meshes, GreenGirl "Green Girl Sanitizer Holder" X2D + A1 mini 7 meshes, tabletop renders, test renders OK. Prev: Stitch v1 RELEASED (2026-12-04): title "Monster Sanitizer Holder", 2 files in `Final/Stitch/` (X2D + X2D 0.2 nozzle, 11 meshes, validation PASS). All print tests pending (2026-12-05)
- Previous trials: Providence v2 (cap down, full-width base, grip ribs 0.5, face 63x97), SisterHood v2 (pink plate, cap inset 10), GreenMonster v1 (ex Grinch A, 71x78) + v2 (ex Grinch B, 88x95, cap inset 4). All validated, not printed
- NOW (2026-12-06): **Mouth test** (bottle too hard to remove) — see `## Mouth test v1` section below. User printing v5 (speed bump B0.6/B0.7/B0.8/B0.7 F), maybe v4 too. Await result → pick winner → add option to `Workflows/SVG Sanitizer Holder/sanitizer_holder.py` (casing template untouched), rebuild released holders.
- Next (older): PRINT TEST: Stitch v3 (X2D 10 meshes) + Power Puff BlueGirl (X2D 8) + RedGirl (X2D 9) + GreenGirl (X2D + A1mini 7) — all 60mm cap-down no-base, renders + test renders done. Then: Final\ clean-up if needed

## Notes
- Workflow: `Projects/Workflows/SVG Sanitizer Holder/Project.md` (tool `sanitizer_holder.py`)
- Versions: one folder per design, runs in `<Name>/vN` (Providence: v0 cap-left dry run, v1 base dry run, v2 build). Never new `<Name>_X` sibling folders
- Names: output = **GreenMonster**, never Grinch (old `Grinch_v1_A/B` deleted after the GreenMonster rebuild)
- Template source: `STL Example/Minnie_PocketBac_Holder.3mf` (casing part + its negative cylinder -> `casing_template.stl`, real thumb hole)
- User rules: no negative parts (real holes), 2 pieces glued w/ 1.75 filament pins in 2.4 holes, face prints face up w/ relief (5.8 total, same depth as Minnie face), keychain = real hole tab like can opener, face only (no Grinch hands)
- GreenMonster SVGs: `G:\gimp-mcp\Projects\SVG\SVGs Drafts\Grinch_v1` (source folder keeps its name; `--keep-main 25` drops hands)

## Green Monster v6
- Current part: The borderless revision of the v6 working project was released as v7 for X2D and A1 mini and is now archived under Final/GreenMonster/_old/Branded v7. Appearance and colors approved by the user on 2026-12-03. Branded v7 release completed 2026-12-04 with TryCatch Designs metadata, site links and Christmas front/back thumbnails. Superseded unbranded v7 files are in Final/GreenMonster/_old. The bordered v6 release is archived under Final/GreenMonster/_old. Face 67.83 x 75.07 x 5.8 mm with zero added backing border and a 46 mm chin at the casing opening, 4 mm keychain hole, and two 10 mm alignment biscuits. Existing release filament assignments retained. Both plates slice without warnings for both printers.
- Next: Physical print and fit check pending. The prior Final files are archived under GreenMonster/v6/Work/Superseded Final.
- 2026-12-03: Stitch v1 0.2 mm variant (optimize.py, functional, DarkBlue=Blue, 8 filaments) -> Final/Stitch/. Both 0.4 mm and 0.2 mm 3MFs in Final/Stitch/, metadata verified (Title=Stitch_v1 Sanitizer Holder). Bottle fit test print pending.

## Providence v6
- Current part: Compact Providence build with SisterHood center P artwork at about 30 mm wide including its original pink keyline footprint. Providence pink backing is 48 x 52.47 mm, 59.72 mm tall with the tab, 5.8 mm thick at the relief, and covers the casing in a straight-on front view. The X2D 0.2 mm build uses two 10 mm biscuits and passed six-mesh 3MF validation.
- Next: Bambu preview and a physical PocketBac fit check.
## Providence v6 approved P-only revision
- Current part: Approved P-only face built in v6. Foot flush with the casing and the top extends 2 mm above it. Face is 38.58 x 60.25 x 5.8 mm including the keychain tab and relief. One 10 mm alignment biscuit behind the PROVIDENCE stem uses a shallower casing slot. The X2D and A1 mini 0.2 mm files passed 3MF mesh validation and sliced both plates in Bambu Studio.
- Next: Test print and check biscuit seating and PocketBac fit.

## Providence v6 final release
- Current part: Finalized four Big Letter P Hand Sanitizer Holder Keychain 3MFs in Final/Providence for X2D and A1 mini with 0.4 mm and 0.2 mm nozzles. All four passed mesh and configuration validation and sliced both plates without warnings. Prior files were archived in Final/Providence/_old/Before v6. On 2026-12-07, copied the white casing SVG modifier from the edited X2D release into the other three variants. Bambu Studio sliced both plates for each updated variant and used the white filament on plate 2. Backups are in Final/Providence/_old/Before Providence Cross.
- Next: Test print and check the white casing cross, biscuit seating and PocketBac fit.

## Mouth test v1 (easier bottle removal, 2026-12-06)
- Current part: User: bottle very hard to get out. Cause = casing mouth (last ~4 mm, open end) tighter than body: 0.85/side flats, ~3.8 top corners. Test casings from Stitch v3 casing, mouth lip cut to uniform depth: `MouthTest/v1/STL/Casing Lip 0.5.stl`, `Lip 0.3`, `Lip 0` (nonmanifold 0, print orientation, top plate down, no supports). Compare image `MouthTest/v1/mouth_compare.png`. Scripts `MouthTest/v1/Work/`. Template untouched.
- User photos `Images/measurements` (2026-12-06): mouth lip seats in bottle neck crevice (body→cap). User: current retention = overkill.
- v2 (2026-12-06, user: 4th test + gentler slope): `MouthTest/v2/Mouth Test Casings X2D.3mf` (1 plate, 4 casings, X2D 0.4, PLA white, validation PASS) + `v2/STL/Casing Lip 0.5 / 0.3 / 0.15 / 0.stl`. Lip profile: 1.1 mm entry chamfer, 1.5 mm crest, 5 mm exit ramp (~6 deg at 0.5) toward cavity = slides out. Lip value debossed 0.5 deep on outer side wall. Scripts `v2/Work/`. v1 (straight cut, 3 variants) kept.
- v3 (2026-12-06, user: engrave measurements): same as v2 + label "<lip> mm" size 8, 0.8 deep, BOTH outer side walls. `MouthTest/v3/Mouth Test Casings X2D.3mf` validation PASS. Print this one, not v2.
- v3 print result (user 2026-12-06): 0.5 best, wants a bit tighter; bottle wiggles in/out (axial) + seesaws. Likely cause: 5 mm exit ramp = no firm stop for bottle shoulder. Cavity: end wall inner y_t ~23.5, lip crest y_t -24.5..-23.
- v4 (2026-12-06): `MouthTest/v4/Mouth Test Casings X2D.3mf` (validation PASS): 0.6 S, 0.7 S (2 mm exit ramp ~17-19 deg), 0.6 L, 0.7 L (5 mm ramp like v3). Labels both side walls.
- v5 (2026-12-06, user idea: narrow "speed bump" on the original lip's inner edge line instead of wide lip band): mouth opened to body width (lip 0) + one rounded ring bump (cosine, 3 mm wide, same height all round) crest y_t -21.0 (original step line). `MouthTest/v5/Mouth Test Casings X2D.3mf` validation PASS: B0.6, B0.7, B0.8 (crest -21), B0.7 F (crest -22, 1 mm toward mouth). Max bump 0.8 (cutter-only: original intrudes 0.8 top center). Pic `v5/bump_view.png`.
- Next: User prints v5 (and/or v4): pick. If bump best → `--mouth-bump` option in `sanitizer_holder.py`, rebuild releases.

## Casing loop v1 (concept, 2026-12-06)
- User photos `Images/weight issues`: hangs tilted / lands on its back. Cause: face-tab hole (y -2.15) ~12 mm in front of balance pt (est. y ~10 behind face, full bottle; ~17 deg tilt).
- Concept: keychain on casing. Block 34 x 26 x ~8 mm on casing closed end (z 49.6..57.5, beveled 2), thumb hole extended through, 3.2 tunnel along X at y 10 (balance pt), z 53.8 — chain crosses thumb hole. Built on Stitch v3 casing (Manifold boolean; EXACT flipped the cut), nonmanifold 0.
- Files: `CasingLoop/v1/Casing Loop Tunnel.stl` (assembled coords, not print orient), `CasingLoop/v1/Work/build_render.py`, `casing_loop_v1.blend`. Renders `Renders/2026-12-06_casing-loop/`.
- Next: user review. If OK → print test casing (+ face w/o tab hole), then template/`sanitizer_holder.py` option.

## Casing bail v2 (concept, 2026-12-06) — user picked snap-on swing handle over tunnel block
- Bucket-handle bail: pivot axis X at y 10 (balance pt), z 42 (flat side-wall zone, wall ~3.8). Casing: blind holes r1.65 x 2.0 both side walls. Bail: legs 3 wide x 4 thick, 0.3 side gap, pivot bosses r3.2, pins r1.5 x ~2 w/ 0.5 chamfer, top bar underside z 63 (12 over casing top), eye r4.5 w/ 3.5 hole. Prints flat. Snap by spreading legs. Swings front/back, self-plumbs front-back.
- Face tab cut off in render (Body z>59.8, x 32..44) = preview only.
- Files: `CasingLoop/v2/Casing Bail Holes.stl`, `Bail.stl` (assembled coords), `v2/Work/build_bail.py`, `casing_bail_v2.blend`. Renders 04-08 in `Renders/2026-12-06_casing-loop/`.
- Next: user review → print test (casing + bail), tune pin fit/leg spring.

## Casing hook v3 (concept, 2026-12-07) — user design `Images/hook proposal.png` (replaces v1 block / v2 bail)
- Casing unchanged (orig thumb hole) + 2 stepped holes beside thumb hole at x 16 / 47, y 10: flat pad r3.5 flush w/ top z51 (wall there only ~2.6), neck Ø3.2 x 1.6 deep, pocket Ø4.2 below (open to cavity) = inside lip.
- Hook: dome 11 w x 9.5 h x 3.5 thick, chain hole Ø3.5; stem 2.4 sq (thinner than body, prints on bed), split 0.8, barb ears 0.5 (3.4 wide) w/ lead-in; tip z 48.2 = stays inside wall, no protrusion. Round = hook rotates. User picks side.
- Caveat: one hook off-center (15.5 mm) → sideways lean ~25°; front-back fixed (y 10).
- Files: `CasingLoop/v3/Casing Hook Holes.stl`, `Hook.stl` (assembled coords), `v3/Work/build_hook.py`, `casing_hook_v3.blend`. Renders 09-14 in `Renders/2026-12-06_casing-loop/`.
- Next: user review → print test (casing + 2-3 hooks w/ barb 0.4/0.5/0.6).
- 2026-12-07 user: hook = set-and-forget, never removable. Change: solid stem (no split), tapered lead-in tip (starts in hole by hand), sharp 90° barb shoulder under lip (no pull-out), small interference; user flips casing, presses hard to pop in. Not built yet — user has mouth test results first.
- v5 result (user 2026-12-07): B0.8 best base. Still axial in/out → bump up 1/16"; still seesaw → face-side bump taller to push bottle toward window/thumb scoops.
- v6 (2026-12-07): `MouthTest/v6/Mouth + Hook Test X2D.3mf` (validation PASS, 5 parts: casings A/B w/ hook holes + hooks 2/3/4; user wants ONE plate for both tests). From B0.8: all-round bump 0.8 crest moved y_t -21 → -19.4 (+1.6 mm in; wall band added there so full 0.8 kept, band clipped print z 0.5..19 clear of scoops). Face-side ridge (cosine, flat top across face wall, width 3+H): **A** total 2.39 (0.8 + 1/16"), **B** total 3.98 (0.8 + 1/8"). Letter debossed both side walls. Scripts `v6/Work/` (cav6, blend_lip6, make_plate6, rnd6), pic `v6/bump_view.png`.
- Next: user prints v6 A/B → pick; then hook v3 rework (solid barb) + 3MF.
- Hook v4 test (2026-12-07): separate coupon plate dropped (user: one plate) → hooks + holes merged into MouthTest v6 plate. Was: coupon = Stitch v3 casing closed-end slice 12 mm w/ both stepped holes (pad, neck Ø3.2 x 1.6, pocket Ø4.2) + 3 solid hooks (no split) barb 3.6/3.8/4.0 = interference 0.2/0.3/0.4 per side, labelled 2/3/4 on top face; tip 2.6 lead-in starts by hand, square shoulder. Hook stem 2.8 wide x 2.4 thick (flush w/ bed). Scripts `v4/Work/build_hook4.py`, `make_plate_hook.py`.
- Next: user presses hooks in (flip, weight) → pick interference → apply to holder build.
- v6 result (user 2026-12-07): A fixes in/out; B fixes seesaw but cut too high. Hook pop-in failed → hook dropped. v7 (A + ridge wrapping sides to half, wider bevel) built, abandoned unprinted.
- v8 (2026-12-07, user: ORIGINAL casing, identical, no height change, no engraving; only smooth the square inner step of mouth lip ~3/16" in): lip->body transition (orig y_t -20.5..-18.3) replaced by longer cosine ramp toward mouth; lip crest height unchanged. R2 = starts 2 mm earlier (-42 mm3), R3.5 = 3.5 mm earlier (-111 mm3). `MouthTest/v8/Providence Smooth Step A1mini.3mf` (A1 mini 0.4, validation PASS, Providence v6 casing only: R2 left, R3.5 right; Stitch versions + X2D plate dropped per user). STL `v8/STL/`, scripts `v8/Work/` (cav8 uses casing_template.stl frame; blend8 arg CX = casing center x: Stitch 93, Providence 71.585), pic `v8/compare.png`.
- Next: user prints v8 → pick → `--mouth-bevel` option in `sanitizer_holder.py`, rebuild releases.

## Final status (R2 smooth step rollout, 2026-12-07)
- Tool: `Workflows/SVG Sanitizer Holder/smooth_step.py`. Qwen runs per folder, Claude validates.
- Providence: R2 smooth step applied 2026-12-07 (4 files PASS)
- SisterHood 4, BlueGirl 1, GreenGirl 2, GreenMonster 3, RedGirl 1, Snoopy 1, Stitch 3, SV 2: R2 applied 2026-12-07 (Claude ran), all removed=42.2 PASS. ALL 21 Finals done; only casing mesh + its face_count changed; backups `<folder>/_old/Before smooth step/`.
- 2026-12-07: MouthTest v1-v7 deleted per user (only v8 R2/R3.5 kept). Notes above for v1-v7 = history only.
