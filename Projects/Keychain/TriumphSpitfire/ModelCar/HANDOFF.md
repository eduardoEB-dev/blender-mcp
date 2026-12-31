# Spitfire ModelCar — handoff (ownership, prompts, log)

## ▶ RESUME HERE — paused 2026-12-14 evening (new Claude chat starts from this block)
- **DOOR PATCHES REJECTED by user 2026-12-15** (knots in gap). Next = Codex runs *C2 AMENDMENT 3* → Claude verifies → user OK → rest of C2. Roles (user 2026-12-15): Claude runs/reviews; Codex builds until credits run out, then Qwen takes over the build (Claude writes it 1-task cards from the last checkpoint).
- **UPDATE 2026-12-15, COUPONS DONE (overrides "not printed"/"no X2D results" below, incl. the Codex paste):** user dry-fitted K0+K1 from X2D; every size fits unforced. Winners = smallest tested: pin/key/slot 0.15/side, tire 0.10 radial. +0.05 P1S → **final c = 0.20/side, tire 0.15 radial = current CAD values; no clearance re-run**. K1 caveat: pins were laid along the slot, not crosswise into the arch, so arch seating + pin height unmeasured; accepted as low risk, no reprint. Open: PET sheet thickness (C3 only).
- **Paused because:** user's X2D is busy ~9 h (elves print); K0 + K1 coupons not printed yet → no fit results.
- **Codex:** running/continuing C2 with **provisional clearances** (c = 0.20 mm/side for pin slots, sockets, keys; tire bore 0.15 radial), parameterised so final values can be applied by re-run. Approved: local axial limit on the R20.5 well cutter (lips never cut, ≥0.5 radial / 0.3 axial to the rounded tire, insertion path clear) + Amendment 2 items 2–4. Status → `Validation/C2_report.md`.
- **Qwen:** still running Q0–Q8 (slow). Results → `Validation/QWEN_LOG.md`, `Validation/components_bounds.json`, `Validation/source_defects.md`; now a cross-check, not a blocker.
- **User next:** print K0 (`Exports/K0_coupon/`, 22 STLs) + K1 (`Exports/K1_slot/`, 5 STLs) on the **X2D** (closest to the customer's P1S). Report: smallest passing (no forcing) pin socket, key, tire bore, K1 slot c; K1 pin-centre height (target 8.0 ± 0.1 on this gauge); PET sheet caliper thickness.
- **Then:** production clearance = X2D winner **+ 0.05 mm/side** (user rule, D16) → Codex re-runs with it → B1/CH1/IN1/wheels re-exported.
- **Claude next (new chat):** read Context in `Project.md`, `BODY_PLAN.md`, this block, `Validation/C2_report.md`, Qwen results. Review C2 output (G4 lips, wells, slots, insertion with wheels, interfaces, NOT IN B1 list, extra-handle before/after → user approval). Merge Codex/Qwen status into COMPONENTS.md. Then: release B1 for slicing (target was Tue 15:00), plan C3 (windshield frame G1 + PET template, dash panel IN3, light inserts, remaining trim) and the P1S 3MF release package (per-plate 3MFs, assembly guide, BOM, PET template; optionally K0/K1 for the customer).
- **Open risks:** body release time; extra-handle patch needs user approval; customer-side fit (her risk, D16).
- **UPDATE 2026-12-14 late:** Qwen FINISHED Q0–Q8 (commits 6186faf, 0a7cc35; all cards PASS; extra door handle confirmed on BOTH sides; bounds in `Validation/components_bounds.json`). Codex hit its usage limit mid-C2 (resets ~15:45) at local checkpoint `Blender/Spitfire_Body_v009.blend`: door patches done (local intersection checks pass; grazing views show slight widening where each patch meets the original groove → **user approval pending**, renders `Renders/2026-12-14_codex-body/DoorL9`, `DoorR9`); bumpers, lights, wells and fit checks were in progress. Its scripts + JSON were uncommitted → Claude saved them as WIP snapshot commit (c2_*.py, Validation/C2_*.json). `Validation/C2_report.md` may be stale.
- **Qwen Q-series VERIFIED from files (Claude, 2026-12-14):** G1 QA pass (1,235,580 v / 2,471,392 tris, 0 open / non-manifold / degenerate; 1 back-to-back face pair = warning), self-intersection 0 crossing / 0 overlap in windshield (188,944 tris) + left door windows (rest of model UNVERIFIED), 21/24 components located (`components_bounds.json`, EST; bumper_guards, front_indicator, side_marker not found as separate features), defects `source_defects.md` (extra handle BOTH sides). **Its chat FINAL REPORT misquoted numbers** (79,210 v / 142,897 tris; "wheelbase 240"; heightmap path) → treat Qwen summaries as unreliable; trust files. **Workflow fix for all future Qwen prompts:** final report = paste the QWEN_LOG rows + `python -I` one-liners that print values straight from the JSON; never retype numbers.
- **Qwen status:** idle (paused until the elves print finishes, same as coupons). Next Qwen job (Claude writes it in the new chat): run QA validators (qa_check, self_intersect --against, review_shots) on Codex's C2 exports once B1 is released, card format, file-quoted report.
- **Paste for Codex when credits return** (user adds own confirmation line on top):
  *"Resume C2 for the Spitfire ModelCar. Read G:\Blender\blender-mcp\Projects\Keychain\TriumphSpitfire\ModelCar\HANDOFF.md: ▶ RESUME HERE, PROMPT C2, C2 AMENDMENT 1 and 2. Your last local checkpoint is Blender/Spitfire_Body_v009.blend; your scripts/JSON were committed as a WIP snapshot by Claude (git pull first). Qwen's bounds are now in Validation/components_bounds.json - cross-check yours (C2_bounds.json) and report differences > 1 mm. Door patches: keep as is, user reviews DoorL9/DoorR9 renders; if the user asks, narrow the groove widening locally. No X2D coupon results yet: keep provisional c = 0.20/side (tire bore 0.15 radial), parameterised; final = X2D winner + 0.05/side later. Finish: bumper/light checks, wells + slots + z15 split + keys, all C2 validations (G4 lips, insertion with wheels/pins/fillers, chassis insertion), plate check, exports, update C2_report.md (status, gate table, NOT IN B1), commit only your files (never -f, never binaries, never shared docs), push. Target: B1 Ready for slicing."*
- Paste for Codex if it asks for coupon results: *"No X2D results yet (printer busy ~9 h). Continue with provisional c = 0.20/side (tire bore 0.15 radial), parameterised; final = X2D winner + 0.05/side, applied later by re-run."*

Branch: **main** (only branch; all assistants). **Shared docs** (`Project.md`, `COMPONENTS.md`, `HANDOFF.md`): Qwen edits only the parts its card Q8 names; Codex never edits them (writes `Validation/C1_report.md`); Claude merges results in. Claude's body work → own file `BODY_PLAN.md`. **Never `git add -f`; never track ignored binaries (.blend/.stl/.3mf/.glb/.png…) — they stay local (D15).** Commit only your own files; `git fetch` then `git pull --rebase --autostash` before push; never force; conflict → stop, report.

## Active ownership
| Task | Owner | Files it may write | Status |
|---|---|---|---|
| INIT | Claude | docs, `Scripts/s00–s02`, `Data/*`, `Blender/Spitfire_{Source,Work_v001}.blend` | done 2026-12-14 |
| Q-series baseline inspection | Qwen | `Validation/*`, `Renders/2026-12-14_qwen-baseline/`, `Data/profiles.json`, `Data/baseline_measurements.json`, doc rows named in cards | ready to start |
| C1 fit coupon + master wheel | Codex | `Scripts/c1_*.py`, `Blender/Spitfire_{Coupon,Wheel}_v*.blend`, `Exports/K0_coupon/`, `Exports/W_wheels/`, `Data/wheel_params.json`, `Validation/C1_*` (incl. `C1_report.md`), `Renders/2026-12-14_codex-wheel/` | ready to start |
| Body separation strategy | Claude | `BODY_PLAN.md`, `Scripts/b0_*.py`, `Renders/2026-12-14_body-plan/` | in progress |
| C2 K1 coupon + body B1 + chassis CH1 + interior tub IN1 | Codex | see PROMPT C2 | ready to start |
No one writes `Blender/Spitfire_Source.blend`. Nobody opens `Spitfire_Work_v001.blend` for writing until C2 is assigned.

## Log (append: `YYYY-MM-DD HH:MM <who> <task> — result — files`)
- 2026-12-14 Claude INIT — GLB SHA ca763dc1… verified unchanged; STL = same mesh (Assimp ×150) → unused; Source/Work_v001 blends built (front=−Y, 240.000×95.168×77.581); s01/s02 scripts tested; wheels EST (see Project.md) — `Data/`, `Renders/2026-12-14_init/`
- 2026-12-14 Claude GIT — svg-can-opener fast-forwarded into main (525bde9), pushed, branch deleted local+remote; uncommitted local work untouched (safety copy `stash@{0}`).
- 2026-12-14 Qwen Q-series — Q0–Q8 baseline inspection ALL PASS (Q0 SHA OK; Q1 dims 240.000×95.168×77.581, FL Ø43.732/RR Ø41.839; Q2 QA 0 errors 1 warning, 1 island; Q3 self-x 0 (windshield+doorL); Q4 16 shots, extra handle BILATERAL; Q5 24 sections, hotspot L/+X x10–30 y−10..0 z40–50; Q6 21 components, 3 absent (EST); Q7 5 defects D1–D5, D6/D7 clean; Q8 docs+commit) — `Validation/`, `Data/`, `Renders/2026-12-14_qwen-baseline/`

---

## PROMPT Q — Qwen baseline inspection (paste everything inside the block)

````text
ROLE: You are the inspection assistant (local Qwen) for the 1973 Triumph Spitfire printable model.
Non-destructive work only. Work in CARDS: do one card, write its LOG line, then move on. Keep only
the previous card's result in mind. This full prompt is also saved in
<P>/HANDOFF.md section "PROMPT Q" - re-read it there if you lose track.

SETUP FACTS
- R = repo root: run `git rev-parse --show-toplevel` in the Blender repo (do not assume a drive letter).
- P = R/Projects/Keychain/TriumphSpitfire/ModelCar   (all paths below are under P unless they start with R)
- Branch: main. Python: `python -I`. Blender 5.1 is found by the runner script.
- QA  = R/.claude/skills-off/blender-asset-qa/scripts   (exact path; exists)
- RUN = R/.claude/skills-off/blender-core/scripts/run_in_blender.py   (exact path; exists)
  If a path is missing: run `python -I -c "import glob;print(glob.glob('R/.claude/*/blender-*/scripts/*.py'))"` with R filled in, use what it finds, LOG the path used.
  RUN usage: run_in_blender.py [--blend FILE] SCRIPT.py [-- script args]; prints only the script's JSON.
- Frame (MASTER, all numbers): mm, Z up, ground z=0, x=0 centerline, car FRONT = -Y, +X = car LEFT (driver side, LHD).
- Work blend: P/Blender/Spitfire_Work_v001.blend, object WORK_Spitfire_240 (2.47 M tris).
- LOG file: P/Validation/QWEN_LOG.md (create if missing). One line per card:
  `<card> <PASS|FAIL|UNVERIFIED> — <key numbers> — <files written>`

HARD RULES
- Do NOT use Blender MCP. Headless/standalone commands only (given below).
- Never save, overwrite or modify any .blend, the GLB or the STL. Never touch Spitfire_Source.blend.
- Never list/open/read anything in G:\Blender\NeverOpen or any *.locked file.
- Write only: P/Validation/*, P/Renders/2026-12-14_qwen-baseline/*, P/Data/profiles.json,
  P/Data/baseline_measurements.json, and the doc rows named in card Q8.
- Never report PASS for something you did not run successfully. If a command fails twice: log FAIL with
  the error's last line, continue with the next card.
- If a command runs longer than 20 minutes: stop it, log UNVERIFIED (timeout), continue.
- Values you compute are EST unless the card says the method is MESH. Always give units (mm) and frame.

CARD Q0 - setup check
  DO: create P/Validation and P/Renders/2026-12-14_qwen-baseline if missing. Compute SHA256 of
      P/GLB/Spitfire v1.glb (python hashlib). Check size of the two .blend files in P/Blender (must be < 1 GB).
  CHECK: SHA == ca763dc1206122f34847bfe12dbe92621346cd7df96e586c7001c94acd089725
  LOG: Q0 PASS/FAIL — sha ok, blend sizes MB

CARD Q1 - reproduce baseline measurements
  DO: python -I P/Scripts/s01_measure.py P        (prints a JSON summary, rewrites P/Data/baseline_measurements.json)
  CHECK vs expected (tolerance 0.01 mm): dims_LxWxH = [240.0, 95.168, 77.581];
      front_left center_xyz = [38.046, -68.971, 22.811]; rear_right tire_diameter = 41.839;
      wheelbase_left = 129.947; track_rear_tire_centers = 77.43
  LOG: Q1 PASS (all match) / FAIL (list differences)

CARD Q2 - mesh QA baseline (gate G1)
  DO: python -I RUN --blend P/Blender/Spitfire_Work_v001.blend QA/qa_check.py -- --profile print
          --objects WORK_Spitfire_240 --max-tris 3000000 --no-uv  > P/Validation/G1_source_qa.json
      (one command line). Note: the script's --eps/--tol are in scene units = mm here; keep defaults.
  CHECK: file is valid JSON with "ok": true.
  LOG: Q2 <status> — pass flag, number of errors/warnings, first 5 error strings (short), counts of
       non-manifold / boundary / degenerate / duplicate if present

CARD Q3 - local self-intersection checks (windshield + extra door handle)
  DO (two commands, same pattern):
      python -I RUN --blend P/Blender/Spitfire_Work_v001.blend QA/self_intersect.py -- --objects WORK_Spitfire_240
          --center 0,-14,66 --radius 30  > P/Validation/G5a_selfx_windshield.json
      ... same with --center 46,-28,45 --radius 10  > P/Validation/G5a_selfx_doorL.json
  LOG: Q3 <status> — per file: status, number of crossing/overlap pairs

CARD Q4 - orthographic/inspection renders
  DO: python -I RUN --blend P/Blender/Spitfire_Work_v001.blend QA/review_shots.py -- --objects WORK_Spitfire_240
          --views front back left right top bottom three_quarter --mode solid --res 1400
          --out <absolute P>/Renders/2026-12-14_qwen-baseline/views_solid.png
      Repeat with --mode random --out .../views_random.png  (colour per loose part = detached pieces).
  LOG: Q4 <status> — sheet paths

CARD Q5 - sections and profiles
  DO: python -I P/Scripts/s02_sections.py P 2026-12-14_qwen-baseline
      Writes P/Data/profiles.json (max/min z vs y on strips x=0, +-12, +-22, +-40; 1 mm bins from y=-120)
      and PNGs: heightmap_top.png, profiles_side.png, section_y-115 ... section_y+115 in the render folder.
  LOG: Q5 <status> — top 5 symmetry hotspots from the printed JSON

CARD Q6 - component boundaries (EST)
  DO: Using P/Data/profiles.json (numbers) and, if you can view images, the Q4/Q5 PNGs, estimate for each
      component: y range, z range, x range (mm, MASTER frame). Method hints:
      - strip x0 zmax vs y: front bumper/nose y -120..; windshield = steep rise to z 77.6 near y -26..0;
        rear bumper ..+120; trunk/deck plateau.
      - strips xL22 / xR22: seat backs = local peaks behind the windshield; strip x0 between seats: console.
      - folded roof bundle = bump behind the seats near the centerline (x0, xL12, xR12).
      - headlights / tail lights / indicators: ends of strips xL40 / xR40 and sections y-115, y+115.
      - door handles: sections y-35, y-25 and y+5..+15 near |x| 46-48; source shows an EXTRA handle near the
        FRONT of the door (left side, y≈-28, z≈45) — say if the right side has it too.
      Components: front bumper, rear bumper, bumper guards, grille, headlights L/R, front indicators,
      side markers, tail lights, windshield frame + glass, dashboard, steering wheel, seats L/R, console,
      folded roof, mirror(s), door handles (all), wheel arches (4).
  WRITE: P/Validation/components_bounds.json  {name: {y:[a,b], z:[a,b], x:[a,b], method:"...", status:"EST"}}
  LOG: Q6 <status> — count of components located, which ones failed

CARD Q7 - defect list
  DO: From Q2/Q3 JSON + Q6: list source defects with location (mm) and evidence file. Include at least:
      windshield malformation, extra door handle(s), front tires 0.9 mm above ground (baseline JSON
      tire_bottom_z), front vs rear tire diameter mismatch, tires fused into wheel wells, any
      open edges / non-manifold / islands / self-intersections found.
  WRITE: P/Validation/source_defects.md (table: id, defect, location, evidence, severity low/med/high)
  LOG: Q7 <status> — defect count

CARD Q8 - docs + git
  DO: 1) P/Project.md, table "Measurements": for rows marked UNVERIFIED, append the new value and
         "(Qwen Q-series, EST)". Do not change other sections. Section "Known defects": add one line
         pointing to Validation/source_defects.md.
      2) P/COMPONENTS.md: fill the "Source bounds" column from components_bounds.json (y / z, short).
      3) P/HANDOFF.md "Log": append one line summarising Q0-Q7 (status per card).
      4) git: `git add` ONLY: P/Validation/*.json P/Validation/*.md P/Data/*.json P/Project.md
         P/COMPONENTS.md P/HANDOFF.md ; commit "Spitfire: Qwen baseline inspection (Q0-Q8)";
         `git fetch` ; `git pull --rebase --autostash` ; `git push origin main`. Never force.
  LOG: Q8 <status> — commit hash, push ok

FINAL REPORT (short): table card -> status; key numbers (QA errors, self-x counts, components located,
defects); anything UNVERIFIED and why; commit hash. Do not claim anything you did not run.
````

---

## PROMPT C1 — Codex: fit coupon + parametric master wheel (paste everything inside the block)

````text
ROLE: Geometry engineer (Codex) for the 1973 Triumph Spitfire multipart printable display model.
Deadline: production printing starts Tue 2026-12-15 AM; this task feeds the first prints.

READ FIRST (short): R = `git rev-parse --show-toplevel`; P = R/Projects/Keychain/TriumphSpitfire/ModelCar.
  P/Project.md (spec, frame, decisions D3/D4/D8, measurements), P/COMPONENTS.md (rows K0, W1-W3),
  R/Projects/Workflows/Concealed Assembly Joints/Project.md sections "Seating, relief and glue" and
  "Physical fit coupon" + "Validation rubric". R/Projects/AGENTS.md (safety). Do not read other projects.
FRAME: mm (1 BU = 1 mm, scene scale_length 0.001), Z up, ground z=0, x=0 centerline, FRONT=-Y, +X = car left.
SOURCE: P/GLB/Spitfire v1.glb (immutable). Master mapping GLB(x,y,z) -> (240x, -240z, 240y).
  P/Data/baseline_measurements.json has wheel numbers (EST, round-tire chord fit):
  centres FL (38.05,-68.97,22.81) FR (-37.45,-68.95,22.69) RL (38.96,60.98,20.94) RR (-38.48,60.95,20.92);
  tire Ø front 43.7 / rear 41.8; front tires float 0.9 mm; section width ≈14.6; wheelbase 129.9;
  "outer_face_profile_r_vs_maxOutwardX" per wheel (rim/dish/hubcap radial profile).
  Reference renders: P/Renders/2026-12-14_init/raw_side_fromPlusX.png; photos P/Images/*.png.
TOOLS: headless Blender 5.1 (`blender -b --factory-startup --python <script> -- args`) and python -I.
  QA scripts: R/.claude/skills-off/blender-asset-qa/scripts/{qa_check,self_intersect}.py via
  R/.claude/skills-off/blender-core/scripts/run_in_blender.py (exact paths).

YOU MAY WRITE ONLY: P/Scripts/c1_*.py, P/Blender/Spitfire_Coupon_v001.blend, P/Blender/Spitfire_Wheel_v001.blend
  (new versions _v002.. instead of overwriting), P/Exports/K0_coupon/, P/Exports/W_wheels/, P/Data/wheel_params.json,
  P/Validation/C1_*.json|md, P/Renders/2026-12-14_codex-wheel/.
  Do NOT edit P/Project.md, P/COMPONENTS.md or P/HANDOFF.md (shared; Claude merges). Your status goes in
  P/Validation/C1_report.md (part, status, paths, gate table) - keep it current as parts become ready.
NEVER: write Spitfire_Source.blend or Spitfire_Work_v001.blend (Qwen is inspecting it), modify the GLB/STL,
  touch R/Projects/Workflows/ (blocked for Codex anyway), G:\Blender\NeverOpen or *.locked, force-push.

TASK A — fit coupon K0 (deliver FIRST, < 1 h print, no supports)
  One small plate set testing, each with variants 0.15 / 0.20 / 0.25 mm per side (+ = gap):
  1. Loose round axle pin Ø4.0 in blind sockets 5.0 deep (socket Ø 4.30/4.40/4.50), 0.30 axial floor gap,
     0.4 chamfer at socket mouth; pins printed separately (vertical, 2 spares).
  2. Loose square key 4.0×4.0×6.0 in pockets (two halves of a block) with the same per-side variants,
     0.1 mm per end.
  3. Tire-on-wheel fit: 3 mm-tall ring sections of the real tire bore over the real rim seat (from Task B
     params) with radial clearance 0.10 / 0.15 / 0.20 (glued, positive axial stop shoulder on the wheel).
  4. Clear-sheet slot gauge for the 0.5 mm PET windshield sheet (provisional, user will caliper it):
     slots 0.6 / 0.7 / 0.8 / 0.9 / 1.0 / 1.2 mm wide, 3 mm deep.
  Engraved labels (0.4 deep, ≥ 3 mm text) on non-mating faces. Binary STL mm in P/Exports/K0_coupon/,
  print orientation baked in. Validate (manifold, 0 open edges, dims) → write K0 "Ready for slicing" + paths
  in P/Validation/C1_report.md, commit+push those files at once, and say so immediately (TOP PRIORITY:
  release K0 before starting the wheel). AMS is available but K0 is single colour.

TASK B — parametric master wheel (W1 tire, W2 wheel, W3 axle pin)
  - Script P/Scripts/c1_wheel.py reads P/Data/wheel_params.json (write it with your chosen values + their
    source/derivation) and builds: TIRE (black), WHEEL (silver: rim lip + dished steel-wheel face with the
    ring of ventilation holes as shallow recesses, small domed hubcap, 4 lug bumps — match source look),
    optional WHEEL_CENTER (dark) as a separate body: AMS is available, use multicolour only for such
    small details.
  - Start values: tire OD 42.0, section width 14.0, rim/bead Ø and hubcap Ø from the source profile;
    no tread below printable size (optional 2-3 circumferential grooves ≥0.6 wide, ≥0.4 deep);
    sidewall bulge rounded ≥1.0 mm radius; all features ≥0.42 mm.
  - Mount: back face = flat annular glue land + blind Ø4.4 (or coupon winner) socket 5 deep for the loose
    Ø4.0 axle pin; chassis side will get the matching socket later (record interface in wheel_params.json).
  - One master, 4 instances: place at y = -68.96 (front) / +60.96 (rear), x = ±(mean measured track/2),
    centre z = OD/2 (ALL FOUR on ground z=0 → front axle ~1 mm lower than source; report the effect).
  - Arch clearance study (key result): load master mesh read-only from the GLB (mapping above) into
    your Wheel blend; for OD 40 / 41 / 42 (user's provisional choice: 42) report min radial clearance between new tire and body
    (outer arch lip + inner well) and the resulting stance (ride height change front/rear vs source,
    body pitch) at each wheel; recommend ONE OD for all four that clears ≥0.5 mm
    at the visible lip, or explain the conflict (source wells are fused to tires; inner-well geometry
    will be removed in C2, so separate "lip" from "inner well").
  - Print orientation: tire flat on side; wheel back-down or face-down, whichever needs no supports
    on visible faces; pins vertical. Supports: none expected — confirm.
  - Validate per part: qa_check --profile print (0 open / non-manifold / inverted), self_intersect,
    roundness (radial deviation of tire tread < 0.05 mm), concentricity tire/wheel < 0.05 mm,
    dims vs params, fit at the K0 middle clearance. Save P/Validation/C1_wheel_validation.json.
  - Renders P/Renders/2026-12-14_codex-wheel/: wheel 3/4 + side, assembled 4 wheels in place over the
    source body (side + front), arch clearance section per wheel.
  - Export binary STL (mm): P/Exports/W_wheels/{W1_tire,W2_wheel,W2b_wheel_center(optional),W3_axle_pin}.stl
    one master each (print qty 4 in slicer) + a 4-up layout note.

GATES: use rubric status PASS / FAIL / UNVERIFIED / N/A; UNVERIFIED is never PASS. "Geometry validated"
  ≠ slicer validated ≠ printed. Do not set any Printing/Printed status.
GIT: commit only your files (list them; never the shared docs), message "Spitfire C1: fit coupon + master wheel"; `git fetch`;
  `git pull --rebase --autostash`; `git push origin main`; never force; conflict → stop and report.
REPORT (short): K0 ready? (paths), wheel params table, arch clearance table + recommended OD,
  gate table, open questions, files + commit hash. Work through both tasks without asking for routine
  approvals; ask only if the arch study shows no OD works without changing visible body surfaces.
````

---

## PROMPT C2 — Codex: K1 slot coupon + production body split (paste everything inside the block)

````text
ROLE: Geometry engineer (Codex), 1973 Triumph Spitfire multipart display model. The BODY is the critical
production path: B1 must be "Ready for slicing" by Tue 2026-12-15 15:00 (overnight print from ~18:00).

READ FIRST: R = `git rev-parse --show-toplevel`; P = R/Projects/Keychain/TriumphSpitfire/ModelCar.
  P/BODY_PLAN.md (strategy, stance D14, "Wheel mount spec" D13 - AUTHORITATIVE), P/Project.md (Decisions D1-D15,
  frame), P/COMPONENTS.md, P/Validation/C1_report.md + P/Data/wheel_params.json (your C1 wheel: its
  "interface" field is SUPERSEDED by D13 - update that field to describe the body U-slot),
  R/Projects/Workflows/Concealed Assembly Joints/Project.md ("Seating, relief and glue", "Validation rubric").
  If P/Validation/components_bounds.json exists (Qwen Q6) use it; otherwise measure what you need yourself.
FRAME: mm (1 BU = 1 mm), Z up, ground z=0, x=0 centreline, FRONT=-Y, +X = car left. Body frame = MASTER frame
  (stance A: body NOT rotated/moved). Source: P/Blender/Spitfire_Source.blend object MASTER_Spitfire_240
  (append it read-only into your own file; never save Source.blend) or the GLB mapping (240x, -240z, 240y).
PROTOTYPE to learn from (rough, not production): P/Scripts/b1_body_proto.py - Blender 5.1 Manifold boolean
  on the full-res mesh takes 2-4 s per cut and stays watertight. Do NOT decimate/remesh/smooth the exterior.
TOOLS: headless Blender 5.1 (`blender -b --factory-startup --python <script> -- args`), python -I.
  QA: R/.claude/skills-off/blender-asset-qa/scripts/{qa_check,self_intersect,surface_review}.py via
  R/.claude/skills-off/blender-core/scripts/run_in_blender.py [--blend FILE] SCRIPT.py [-- args] (prints JSON).

YOU MAY WRITE ONLY: P/Scripts/c2_*.py, P/Blender/Spitfire_{K1,Body}_vNNN.blend (new version per significant
  change, never overwrite), P/Exports/{K1_slot,B1_body,CH1_chassis,IN_interior,T_trim}/, P/Data/wheel_params.json
  ("interface" field only), P/Validation/C2_*.json|md, P/Renders/2026-12-14_codex-body/ (reuse this folder).
NEVER: edit P/Project.md, P/COMPONENTS.md, P/HANDOFF.md, P/BODY_PLAN.md (shared; Claude merges from your
  report); write Source.blend / Work_v001.blend / the GLB / STL; touch R/Projects/Workflows/, G:\Blender\NeverOpen,
  *.locked; `git add -f`; track ignored binaries (.blend .stl .3mf .glb .png etc. stay LOCAL); force-push.

PHASE 0 - K1 U-slot coupon (FIRST; release before body work)
  Upright block printed in body orientation (slot vertical, open at the block bottom face, arched top bridged):
  3 slots per D13 with c = 0.15 / 0.20 / 0.25 (width 4.0+2c, depth 5.0, top semicircle r = w/2 centred
  c below the design pin-centre height), each with its own flat land face. Pin-centre height = 5.0 above the
  block bottom (= production: z 20 - z 15), so the loose FILLER block (w-0.3 wide, 4.7 deep, 2.9 tall) leaves
  exactly 0.1 under the pin. Print 3 fillers (one per c). Uses K0 pins (Ø4.0). Engrave c labels on non-mating
  faces. Binary STL mm -> P/Exports/K1_slot/. Validate
  (manifold, dims). Write "K1 Ready for slicing" + test instructions (measure pin-centre height with calipers:
  expected 5.0 ± 0.1; seats without forcing; filler slides in under the pin) in P/Validation/C2_report.md, commit+push at once.

PHASE 1 - body B1 (red), script P/Scripts/c2_body.py, ordered cuts on a copy of MASTER:
  1. Windshield: remove the source glass + frame above the cowl (start y -33…-3, z > 56.5, |x| < 40; refine
     from sections so wipers/mirror base are either kept intact or cleanly removed). Leave a flat cowl land for
     the future frame G1 (C3) WITH its interface already in B1 (body prints once): 2 pin holes Ø2.1 × 3.0 deep
     (1.75 filament pins), ≥ 6 mm from the land ends, walls ≥ 1.2; record land plane, outline and hole
     positions in C2_report.md so G1 is designed to it. Cut this BEFORE the cockpit prism so no glass goes
     into the tub.
  1b. Dash recess (interface for IN3, in B1 now): the dash face under the cowl recessed 1.5 mm, flat, with
     0.15 mm/side clearance outline for a 1.35 mm black panel; record outline + plane.
  2. Roof bundle: flat cut at deck level (start y 44…66, z > 53.5) -> IN6 black part (keep it, export), 2 pin
     holes Ø2.1 × 3.0 deep in both faces for 1.75 filament pins.
  3. Cockpit prism (start x ±33.5, y -3…+44, z ≥ 18; follow the door inner walls from sections; body walls
     ≥ 1.6 mm everywhere; cockpit floor = z 15…18 = 3.0 mm, NO pockets or holes in it). Interior = source ∩ prism
     (after step 1). Dash region under the cowl stays in the body. The tub is located by the prism walls
     (0.25 mm/side) = self-aligning flat glue joint, no keys.
  4. Wheel wells (each wheel): remove the OLD source tire+hub entirely and make room for the new wheel:
     (AUTHORITATIVE cutter radius = R + 0.5 = 20.5; R + 1.0 would shave the tight arch edges at r ≈ 20.6)
     inboard part = plane |x| = 30.0305 → tread outer face + 0.2: union(disc r 20.5 about the NEW centre
     (±38.2305, y, 20.0), disc r = old R + 0.3 about the OLD centre from P/Data/baseline_measurements.json);
     outboard part (tread outer + 0.2 → |x| 49): per-angle radius = min(old R - 0.2, arch-lip radius - 0.3)
     about the old centre, so the visible arch lip is NEVER cut; plus a box from the axle down to z < 15,
     y ±20.5 about the new centre (vertical insertion path; tire half-width 20 → 0.5). Recheck the C1 arch gaps against the cut body
     (OD 40, new centres) and report per wheel.
  5. Hub pads then U-slots exactly per BODY_PLAN "Wheel mount spec" (c = 0.20 default; parameterise c so the
     K1 winner can be applied by re-running). Retention = loose FILLER block per slot (w-0.3 × 4.7 × 2.9,
     glued under the pin, 0.1 gap), NOT a chassis tab; export 4 + 2 spares.
  6. Flat bottom: remove z < 15.0 → chassis = source ∩ (z < 15) minus well cutters (step 4 boxes).
  7. Loose square keys (K0 default 0.20/side until K0 result; keys 4×4×6, pockets 3.1 deep each side):
     3 between body bottom and chassis on the centreline at y ≈ -90, -35, +88 (all OUTSIDE the cockpit
     footprint, under solid body; move ≤ 5 mm if needed; ≥ 2 mm from any edge/slot/well; material ≥ 1.6 above
     each pocket). No keys under the cockpit.
  8. Bumpers (only if bounds available, else skip and say so): front/rear bumper = source ∩ local box →
     T1/T2 silver; body keeps a flat pocket + 2 pin holes Ø2.1; bumper gets matching holes.
  9. Body-release interfaces (B1 prints ONCE, so every body-side interface must exist before release):
     windshield land + pins (1), dash recess (1b), roof pins (2), bumper pockets (8). If Qwen bounds exist:
     light recesses (headlights, tail lights, indicators; 1.0 mm deep, flat floor, 0.15/side) and removal of the
     EXTRA door handle(s) by a LOCAL flush patch (Rebuild Jagged Surfaces method, gate G5d before/after renders,
     user approves). Anything not done → list it in C2_report.md under "NOT IN B1" so the user decides
     before release.
PHASE 2 - chassis CH1 (black): flat top at z 15.0 (NO tabs - retention is the loose filler blocks);
  wheel cutouts = step-4 boxes, inner face at |x| ≤ 29.7 (≥ 0.3 mm to the wheel back plane 30.0305);
  matching key pockets; min thickness ≥ 1.6 mm - where the source underbody is thinner, union a 2.0 mm plate
  inset 1.0 mm from the body's z=15 outline (hidden from the side). Print top-face-down.
PHASE 3 - interior tub IN1 (black): source ∩ prism, side walls trimmed 0.25 mm/side for drop-in glue clearance,
  no keys (self-aligning in the prism). Steering wheel: if rim/spokes < 1.2 mm thick or unsupported, split it as IN4
  with a pin; report. Print upright on its floor.

VALIDATION (rubric PASS/FAIL/UNVERIFIED/N/A; UNVERIFIED never PASS; say sampled vs exact):
  - each part: qa_check --profile print (0 open / non-manifold / inverted), self_intersect.
  - mating pairs at the seated pose, self_intersect --against: body↔chassis, body↔tub, body↔each C1 wheel
    (P/Exports/W_wheels STLs placed at the 4 centres; z 20), body↔keys, body↔roof IN6, body↔bumpers.
  - G4 exterior: vertices of the body farther than 0.5 mm from every cutter are bit-identical to MASTER
    (KD-tree max deviation = 0); list cut regions.
  - G5b insertion (sampled, report spacing): tub straight down 0…30 mm, step 0.5; each wheel assembly
    straight up from z-25 to seated, step 0.5 (body upside-down equivalent); then the CHASSIS straight up
    0…25 mm, step 0.5, WITH all four wheel assemblies + pins + filler blocks already installed; no contact
    except designed seats.
  - G5c: walls ≥ 1.2 mm around slots / pockets / pin holes; door walls ≥ 1.6 mm.
  - Pin centre lands at z = 20.0 with the pin seated in the slot apex (geometric check); all 4 tires touch z=0.
  - Plate: body fits 255 × 255 (report footprint + height), flat-bottom contact area, overhang map;
    support zones (expected: well ceilings, nose/tail undersides; none on exterior show faces).
  - Renders (P/Renders/2026-12-14_codex-body/): source vs body side/front/3/4, exploded assembly, bottom view,
    each well close-up with the new wheel, cockpit with tub.
EXPORT binary STL (mm, print orientation baked): P/Exports/B1_body/B1_body.stl, P/Exports/CH1_chassis/CH1_chassis.stl,
  P/Exports/IN_interior/{IN1_tub,IN6_roof[,IN4_steering]}.stl, P/Exports/T_trim/{T1_front_bumper,T2_rear_bumper}.stl
  (if done), keys/pins in the part folder they belong to. Never mark Printing/Printed.
REPORT: P/Validation/C2_report.md (status per part, gate table, key numbers, paths, open risks) - update it as
  each part becomes ready and commit+push then (K1 first, B1 second). GIT: stage only the files you wrote
  (list them; never shared docs; never -f), `git fetch`, `git pull --rebase --autostash`, `git push origin main`;
  conflict → stop and report. Work without routine approvals; STOP and ask only if a visible exterior surface
  would have to change or a gate cannot pass.
````

---

## C2 AMENDMENT 1 (ChatGPT checkpoint, 2026-12-14) — paste to a Codex session that already started C2

````text
PROMPT C2 in P/HANDOFF.md was corrected (re-read it). Changes, all AUTHORITATIVE:
1. K1 AS RELEASED (d47babf, pin centre 8.0 + 3 mm spacer under the tab) is ACCEPTED - equivalent 0.1 gap,
   same slot/apex test. Do NOT rebuild. Production uses filler blocks (= your tab) 2.9 tall, 0.1 under the pin.
2. No keys or holes in the 3.0 mm cockpit floor; the tub self-aligns in the prism (0.25/side). Chassis keys at
   y ≈ -90, -35, +88 on the centreline, outside the cockpit footprint.
3. No chassis tabs; retention = 4 loose filler blocks (+2 spares) glued under the pins. Chassis top flat,
   prints top-face-down. Chassis wheel cutouts inner face |x| ≤ 29.7.
4. Well cutter radius R+0.5 = 20.5 and insertion box y ±20.5 are authoritative (plus old-tire disc).
5. Validate chassis insertion straight up WITH all four wheel assemblies, pins and fillers installed.
6. B1 must already contain every body-side interface: windshield cowl land + 2 Ø2.1 pin holes, 1.5 mm dash
   recess, roof pins, bumper pockets; light recesses + extra-handle fix if Qwen bounds exist; anything missing →
   "NOT IN B1" list in C2_report.md.
7. Your preflight G4 FAIL is resolved your way (APPROVED): limit the old-tire sweep everywhere (inboard and
   outboard) to the actual arch skin, per angle: cutter radius = min(old R + 0.3, arch-skin radius - 0.3) about
   the old centre; the new-wheel disc r 20.5 and box y ±20.5 stay. Then re-run G4 (visible lip unchanged) and
   the wheel insertion + arch-gap checks (OD 40, centres per D12).
8. Your G5c FAIL (3.1 pockets in the 3.0 floor) is resolved by item 2: no keys/holes in the cockpit floor;
   no bosses needed. Chassis keys at y ≈ -90, -35, +88 (outside the cockpit, solid body above).
Unblocked: proceed with B1 -> CH1 -> IN1. Same write limits; never git add -f; never edit shared docs.
````

---

## C2 AMENDMENT 3 (door gap fix, user rejected v009 patch 2026-12-15) — paste to Codex

````text
Resume C2, Spitfire ModelCar. ONE task now: fix the door gap, then STOP for user approval.
P = G:\Blender\blender-mcp\Projects\Keychain\TriumphSpitfire\ModelCar. Read P\HANDOFF.md "RESUME HERE"
(coupon update) and this block. This overrides "Door patches: keep as is".

USER VERDICT on v009 (both doors): gap has bumps/knots where the front handle was removed. Must be one
continuous line: both edges run straight through, same width, no bulges, no dents in the door skin.

MEASURED (P\Scripts\b1_groove_check.py, mm; edges at 0.3 depth, gauge step 0.02; x sign per side):
  v009 gap width, L / R:  z 41.0 0.40/0.42 (good) | z 41.5-42.5 up to 0.88/1.00 (KNOT) | z 43-47 ~0.55 (too wide)
                          z 47.5-48.5 up to 0.98/1.10 (KNOT) | z 49.0 0.48/0.46 (good)
  Source (Spitfire_Work_v001) gap is CLEAN up to z 42.5 and again from z 47.5; handle hides only z ~43-47.
  Clean edges: z 42.0 front y -31.26, rear -30.84 L / -30.82 R, depth 0.95
               z 48.0 front y -31.18, rear -30.72 L / -30.70 R, depth ~1.2
  Cause: the old patch replaced more height than the handle covers and blended groove and skin together.

DO
1. New script P/Scripts/c2_groove.py. Input Blender/Spitfire_Body_v009.blend, object B1. Output = next free
   Spitfire_Body_vNNN.blend. Never overwrite v009. Keep all other v009 work.
2. Both sides: replace the damaged patch strip incl. both knots and the skin dents beside them.
   Groove: SWEEP a cross-section. Front edge y(z), rear edge y(z), depth(z) = smooth monotone curves fitted to
   clean SOURCE rows z 38-42 and 48-51, interpolated through the hidden part. Walls + floor follow these curves.
   Skin each side: fit separately to clean source skin, up to the groove edge. Do not average/relax across the edge.
   Alternative: use original source geometry wherever clean, synthesize only the hidden z range.
   No global smoothing, no remesh; nothing outside y -35..-22, z 39..51 on the door sides may move.
3. Rear handles, vertical badge, mirrors untouched.

ACCEPT (run on the new blend; all must pass on L and R)
  python -I R/.claude/skills-off/blender-core/scripts/run_in_blender.py --blend <new blend> P/Scripts/b1_groove_check.py -- B1
  (R = G:/Blender/blender-mcp; do not edit the gauge)
  - z 41..49: width 0.38-0.52 in every row; row-to-row change of each edge <= 0.04
  - z 41..49: each edge within 0.05 of the straight line between its z 41 and z 49 values
  - z 41..49: depth 0.9-1.4; max_bump <= 0.12
  - outside the allowed box: max vertex displacement 0 vs v009
  - 0 open / non-manifold edges; self_intersect.py 0 crossings at (+-46,-28,45) r 10
  Numbers pass but a knot is still visible = FAIL. Look at your renders.
RENDERS to P/Renders/2026-12-15_codex-groove/: each side, 3 frames: source | v009 | new. Same camera, ortho,
  whole door + tight close-up z 38-52, flat + grazing light. Light must reach the surface (old R9 sheets were black).
REPORT: in P/Validation/C2_report.md paste the gauge rows z 40-50 straight from its output, plus render paths.
Commit only your files, never -f, never binaries or shared docs, push. Then STOP; user approves before
bumpers/lights/wells continue. If a gate fails twice, stop and report the numbers.
````

## C2 AMENDMENT 2 (Claude review of C2 checkpoint 4dfc775) — paste to Codex

````text
Review of your C2 checkpoint. Decisions, AUTHORITATIVE:
1. Well cutter shape (your G4 hold on the new R20.5 disc): replace the CYLINDER with the TIRE ENVELOPE:
   revolve the actual W1 outer profile (your c1_wheel/wheel_params geometry, rounded shoulders included)
   offset +0.5 mm radially and +0.3 mm axially, about the NEW centre (±38.2305, y, 20.0); the insertion path =
   that same per-x profile swept straight down to z < 15 (per x slice: half-width in y = envelope radius(x)).
   Your "local axial stop before the lip" is acceptable only if it is equivalent (cutter never reaches the
   lip, ≥ 0.5 mm radial / 0.3 axial to the tire everywhere). Old-tire sweep stays capped at arch skin - 0.3
   (Amendment 1 item 7). Then apply wells, pads/U-slots, z15 split, key pockets and re-run G4 + arch gaps.
2. Do not wait for Qwen bounds (critical path). Measure them yourself from the source (sections/heightmap,
   P/Data/profiles.json helps) and record them in P/Validation/C2_bounds.json:
   a. Bumpers T1/T2 (silver): separate per C2 step 8, flat body pockets + 2 Ø2.1 pin holes each.
   b. Light recesses in B1 (1.0 deep, flat floor, insert outline -0.15/side): headlights L/R (white), front
      indicators/side markers (amber), tail lights L/R (red/amber). Export the matching inserts (1.0 thick + the
      visible original front surface) to P/Exports/T_trim/. Combine tiny lamps per side if < 2 mm.
   c. EXTRA door handle = the one near the FRONT of each door (keep the rear handle; check both sides):
      remove by a LOCAL flush patch matched to the surrounding door skin (Rebuild Jagged Surfaces method,
      no global smoothing); before/after grazing-light renders + G5d numbers. User approves before release.
3. Priority/time: B1 "Ready for slicing" by Tue 2026-12-15 15:00. If a sub-item threatens that, ship B1 with
   it listed under NOT IN B1 and tell me which ones - except the well cutter (1) and the split/slots, which
   must be in.
4. D16 (new): the CUSTOMER prints production on a P1S; we never test-print the car. Keep every glue joint
   forgiving (clearances from coupons + one step). Same write limits; never git add -f; never edit shared docs.
````
