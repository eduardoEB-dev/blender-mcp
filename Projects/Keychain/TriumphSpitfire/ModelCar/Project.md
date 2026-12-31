# 1973 Triumph Spitfire — ModelCar (multipart printable display model)

## Context
- Blend (work): `Projects/Keychain/TriumphSpitfire/ModelCar/Blender/Spitfire_Work_v001.blend` — object `WORK_Spitfire_240`. Qwen inspection = read-only (headless, never saves).
- Reference (read-only, never edit): `.../ModelCar/Blender/Spitfire_Source.blend` — `SRC_Spitfire_v1_raw` (hidden) + `MASTER_Spitfire_240`.
- Current part: K0/K1 printed on X2D + dry-fitted by user 2026-12-15: all sizes fit unforced → smallest passes (0.15/side; tire 0.10 radial) + 0.05 P1S = **c 0.20/side, tire 0.15 radial = values already in CAD, no clearance re-run**. C2 (B1 body) unfinished, last known checkpoint Body_v009 (Codex). D12–D16 set. See HANDOFF.md ▶ RESUME HERE.
- Next: Codex fixes door gap (HANDOFF "C2 AMENDMENT 3"; user rejected v009 patches) → user approves → finish C2 (bumpers, lights, wells, slots, split, checks) → Claude reviews → release B1 for slicing → C3 (windshield: needs PET sheet thickness; dash panel, lights, trim) → P1S 3MF release package.

All paths in this folder's docs are repo-relative (repo is portable; root = `git rev-parse --show-toplevel`). `P` = `Projects/Keychain/TriumphSpitfire/ModelCar`.

Docs: `Project.md` (this: spec, decisions, measurements, tools) · `COMPONENTS.md` (inventory + print queue) · `HANDOFF.md` (task ownership, prompts, log).

## Spec (approved 2026-12-14)
- 1973 Triumph Spitfire, source `GLB/Spitfire v1.glb` (Tripo, 1 mesh, untextured).
- Printer Bambu P1S, plan plate 255×255, 0.4 nozzle, Bambu Studio. One printer unless user allocates more.
- Assembled: **L 240.0 incl. bumpers**, W ≈95.2, H ≈77.6 mm; proportional scale (source ratios give 95.17 / 77.58 → spec = uniform scale, no correction needed).
- Permanent glued assembly; loose alignment connectors (pins / keys / biscuits); no friction or snap fits; flat or recessed glue faces; fixed wheels OK.
- Palette (reference): red 196,25,22 · interior black 28,28,30 · tire black 35,35,35 · silver 185,188,193 · headlight 235,235,225 · amber 245,130,15.
- FDM targets (start values): walls 1.2–1.6 mm+, visible detail ≥0.42 mm, loose connector 0.20–0.25 mm/side (repo standard 0.15 — coupon decides), axial glue 0.30 mm.
- Joints follow `Projects/Workflows/Concealed Assembly Joints/Project.md` (tiers, clearances, gates G1–G8).

## Schedule
| Day | Plan |
|---|---|
| Mon 12-14 | init ✔, Qwen baseline, Codex C1 coupon + wheel, decide body/chassis/interior split |
| Tue 12-15 | AM: print fit coupon → wheels/tires. PM: interior set. **Body shell released by ~18:00 → overnight print** (critical path) |
| Wed 12-16 | chassis, bumpers/trim/lights, windshield frame; dry fit, assemble |
| Thu 12-17 | reserve: reprints, fit fixes, finishing |
Print hours available Tue 08:00 → Wed 23:00 ≈ 39 h on one P1S; queue estimate ≈ 30–35 h (no slicer numbers yet) → little slack; body shell is the critical path.

## Sources and files
| Item | Path | Notes |
|---|---|---|
| Master source (immutable) | `P/GLB/Spitfire v1.glb` | SHA256 `ca763dc1206122f34847bfe12dbe92621346cd7df96e586c7001c94acd089725`; 1,235,580 v / 2,471,392 tris; 1 mesh, POSITION+NORMAL, 1 empty material; glTF Y-up, length on Z, normalised L=1.0 |
| STL copy | `P/GLB/Spitfire v1.stl` | SHA `22eedaa2…`; Assimp export of the same mesh (same tri + unique-vertex count), ×150 mm, Z-up. **Not used**: redundant, unindexed |
| Reference blend | `P/Blender/Spitfire_Source.blend` (157 MB) | built by `Scripts/s00_init_blends.py` |
| Work blend | `P/Blender/Spitfire_Work_v001.blend` (79 MB) | engineering checkpoints → `_v002…` (never overwrite a version) |
| Reference photos | `P/Images/{Front,Back,Left,Right}.png` | local only |
| Init data | `P/Data/init_baseline.json`, `P/Data/baseline_measurements.json`, `P/Data/profiles.json` | tracked |

**Source choice:** GLB = engineering master (original generator output, indexed topology → manifold/island checks work). STL adds nothing.

## Coordinate frame (all assets, all assistants)
- 1 Blender unit = 1 mm (scene `scale_length 0.001`, MILLIMETERS). Export STL/3MF at scale 1.
- Z up; **ground z = 0** = lowest mesh point (rear tires). x = 0 centerline. y = 0 mid-length.
- **Car FRONT = −Y** (Blender Front view shows the car's nose). **+X = car LEFT** (driver side, LHD).
- Mapping from GLB: master = (240·x, −240·z, 240·y). Raw Blender import (mm scene) ×0.24.

## Tool choice per task
| Task | Tool | Why |
|---|---|---|
| Measurements, sections, symmetry, profile data | standalone Python (`python -I`, numpy/scipy/matplotlib) on the GLB | seconds, no Blender state, parallel-safe |
| QA validators, renders, booleans, builds, exports | headless Blender 5.1 (`blender -b` / `run_in_blender.py`) on its own .blend | deterministic, reproducible, no live-scene conflict |
| Visual review, interactive fixes, look-dev | Blender MCP (live GUI) | one assistant at a time on one file; save after each change |
| 3MF / slicer prep | `Projects/Workflows/3MF_Print_Optimize` tools | established |
Rule: **one writer per .blend**. Codex builds in its own files (`Spitfire_Wheel_vNNN.blend`, `Spitfire_Coupon_vNNN.blend`, `Spitfire_Body_vNNN.blend` …), never in another assistant's open file.

## Roles
- Claude: plan, decisions, review/QA, hard problems, docs continuity.
- Codex: geometry engineering (wheel, coupons, body shell extraction, booleans, interfaces), reusable scripts.
- Qwen (local): run scripts/validators, renders, measurements, docs updates, bounded tasks (card format).
- ChatGPT (GitHub): review, references, design discussion.

## Decisions
- D1 GLB master; work only on copies; checkpoints `_vNNN`; Source.blend read-only.
- D2 Frame above; scale factor raw-import → mm = 0.24 (= 240 per glTF unit).
- D3 Wheels rebuilt parametric (one master, 4 instances); source wheels = reference only. Keep source look (Ø ≈42 mm; real-scale 145-13 tire would be ≈36 mm at 1:15.8 — source arches are built round the bigger wheel). Final Ø after arch check (Qwen Q-series + Codex C1).
- D4 Wheel parts (default, works with or without AMS): black tire + silver wheel (rim + dish + hubcap + lugs). Dark wheel centre = separate body in the same Blender object set so it can go multicolour if AMS present. Wheels fixed, glued; loose axle pin (provisional Ø4.0 pin, Ø4.4 sockets, 5 mm deep, both sides) — confirm with coupon.
- D5 Body: one continuous red exterior shell (hood, fenders, doors, quarters, trunk) with open underside; black chassis plate below hides seams; interior tub + seats + dash + wheel + roof bundle in black, installed from below before the chassis. Wheel tubs/arches stay on the body.
- D6 Windshield: delete source glass/frame on work copy; new red frame with ledge for clear PET/PETG sheet insert + cutting template. Needs sheet thickness.
- D7 Bumpers silver separate; lights as recessed inserts (combine small ones).
- D8 Clearances decided by coupon (0.15 / 0.20 / 0.25 mm per side variants), not assumed.
- D9 (user 2026-12-14) AMS: yes → multicolour only for small details (lights, wheel centre); major parts single colour, separate.
- D10 Windshield sheet: 0.5 mm clear PET (provisional; measure real sheet with calipers before G1 final). Slot = sheet + 0.15/side.
- D11 Filaments: red, black, silver, white, amber, transparent (if stocked). Glue: medium CA for all parts; windshield = clear-plastic-safe adhesive (no CA → fogging).
- D12 Wheels: **OD 40 approved provisionally** (user 2026-12-14, from C1 arch study: only 40 clears ≥0.5 mm). All four identical, grounded at z=0, axle centres (±38.2305, −68.96 / +60.96, 20.0). Re-confirm after C2 well separation. Production wheels NOT released until K0 (+K1) physical results.
- D13 Wheel mount = **vertical U-slot in the body** (hub pad + slot, apex = positive stop at axle z 20.0, chassis tab retains). Supersedes the chassis blind sockets in `Data/wheel_params.json` "interface". Spec: `BODY_PLAN.md` → *Wheel mount spec*. Supplementary coupon K1.
- D14 Stance = **keep source body pitch** (config A); pitch correction rejected (front interference, uneven gaps, off-spec height). Evidence `Data/b2_stance.json`.
- D16 (user 2026-12-14) **Customer prints production on her P1S; user prints only small fit coupons** (K0/K1, on his X2D = closest to P1S). Production clearance = one step looser than the X2D coupon winner (e.g. 0.15 fits → use 0.20). Whole car is never test-printed by us: deliverable = P1S 3MF per plate (orientation, supports, filament slots) + illustrated assembly guide + BOM (filaments, 0.5 mm PET, glue, 1.75 filament pins) + PET cutting template. Highest status we can claim for car parts = geometry + slicer validated; physical fit/assembly = customer's risk (agreed up front).
- D15 Git: never `git add -f`; ignored assets (.blend/.stl/.3mf/.glb/.png…) never tracked. Every assistant prompt states this.

## Measurements (MASTER frame, mm) — baseline 2026-12-14
Status: **MESH** = computed from the mesh by a saved script (reproducible: `Scripts/s01_measure.py`), **EST** = method has known assumptions, **UNVERIFIED** = not yet measured.
| Quantity | Value | Status |
|---|---|---|
| Bounds L×W×H | 240.000 × 95.168 × 77.581 | MESH |
| Front-most / rear-most point | y −120 at (−18.9, z 24.9) / y +120 at (0.8, z 31.8) — bumpers? | MESH (owner of extreme = UNVERIFIED) |
| Widest | ±47.584 at y≈−7, z≈55 (mirrors/door top?) | MESH |
| Top | z 77.581 at (−0.5, −7.6) — windshield top | MESH |
| Mirror-X symmetry (vertex NN) | p50 0.23, p95 0.66, p99 8.3 mm; hotspot x 10–30, y −5..0, z 40–55 = LHD steering wheel | MESH |
| Wheel centres (x, y, z) FL / FR | (38.05, −68.97, 22.81) / (−37.45, −68.95, 22.69) | EST (round-tire chord fit) |
| Wheel centres RL / RR | (38.96, 60.98, 20.94) / (−38.48, 60.95, 20.92) | EST |
| Tire Ø front / rear | 43.7 / 41.8 (mismatch = AI artefact) | EST (chord-fit R spread wide) |
| Tire bottom z front / rear | 0.93 / 0.00 → **front tires float ~0.9 mm** | MESH |
| Tire section width | ≈14.6 (tread band x-span) | EST |
| Wheelbase L / R | 129.95 / 129.90 | EST |
| Track (tire centres) F / R | 75.5 / 77.4 | EST |
| Sill lowest z at mid-length | 9.97 | MESH |
| Arch clearance | inner wells: no air gap (tire fused to well geometry). Outer lip: rear +0.16…+0.39 beyond tire R; front lip −2.8…−3.0 (fender lip overlaps tire top, tucked) | EST → **Qwen section check** |
| Rim Ø, hubcap Ø | profile in `baseline_measurements.json` (`outer_face_profile…`), dip at r≈8–10 | UNVERIFIED |
| Component boundaries | see COMPONENTS.md | **EST (Qwen Q6)** → `Validation/components_bounds.json` (21 components, all EST, 3 absent) |

## Known defects (source, pre-existing — not introduced)
- Windshield: **NOT malformed** (Q7/Q3: self-intersection clean in windshield region; frame present per Q4 visual). Note: z77.581 spike at y−46..−41 = folded roof standing over cabin, NOT a windshield defect. Frame rebuild still required for PET sheet insert (D6 design).
- Extra door handle: **BILATERAL** (Q4 visual confirms 2 protrusions on BOTH sides; Q5 asym hotspot x10–30 y−10..0 z40–50 = car-LEFT dominant). See `Validation/source_defects.md` D1.
- Front tires 0.9 mm above ground; front/rear tire Ø differ by ~1.9 mm (43.732 vs 41.839, Δ1.893).
- Tires fused into wheel wells (single mesh) → body/wheel separation needed. Front overlap −2.8/−3.0 mm; rear near-tangent +0.16/+0.39 mm.
- Mesh QA baseline (open edges, islands, self-intersections): **Q2/Q3 PASS** — 0 non-manifold, 0 loose verts, 0 degenerate, 0 flipped, 0 dupes, 1 island, 0 self-intersection (windshield + door-L sampled). See `Validation/source_defects.md` D5–D7.
- Full defect table → `Validation/source_defects.md` (D1–D7).

## Validation tools
- QA: `.claude/skills-off/blender-asset-qa/scripts/{qa_check,self_intersect,surface_review,review_shots}.py` (folder is `.claude/skills/...` when profile `blender` is on). Runner: `.claude/skills-off/blender-core/scripts/run_in_blender.py` (finds Blender 5.1).
- Slicing/3MF: `Projects/Workflows/3MF_Print_Optimize` (`check_3mf.py`, `analyze_3mf.py`).
- Status levels in COMPONENTS.md: geometry validated ≠ slicer validated ≠ printed ≠ fit tested.

## Reproduce
```
python -I P/Scripts/s01_measure.py P        # → Data/baseline_measurements.json
python -I P/Scripts/s02_sections.py P <render-folder>   # → Data/profiles.json + section PNGs
"<blender.exe>" -b --factory-startup --python P/Scripts/s00_init_blends.py -- P --front-sign -1 [--force]   # rebuild blends; refuses to overwrite without --force
```

## Lessons applied (Teddy / ChubbyBeagle)
AI segment caps are jagged → never use them as mating faces; controlled recuts from the complete original; flat cuts where possible, Seam Cut workflow where curved; loose keys for glue joints; local repairs only (no global remesh/smooth/decimate); verify insertion path, not just final pose.
