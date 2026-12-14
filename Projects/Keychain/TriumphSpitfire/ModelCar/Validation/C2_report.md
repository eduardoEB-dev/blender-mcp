# C2 | Spitfire ModelCar
**K1 Ready for slicing** · Exports/K1_slot/ · Blender/Spitfire_K1_v002.blend

Import five binary mm STLs separately and arrange as supplied upright, labels on top, no supports inside channels. Use intended B1 settings. Try 20 first, then 15 and 25 (hundredths mm per side). Slide a K0 Ø4 pin up each slot with 4.7 mm engaged. Seat without forcing. Measure from block base to pin top and subtract half the measured pin diameter. Target 8.0 ± 0.1 mm. From the front slide the matching tab under the pin with the shared 3 mm spacer underneath, both flush with the land. The spacer accounts for the 3 mm extra height of this gauge. Tab must close freely without displacing the pin. Record height, play, bridge sag and smallest passing clearance. No glue.

|Gate|K1|
|---|---|
|G1/G2/G4/G5d original coupon|N/A|
|G3 D13|PASS|
|G5a reimport print QA and self intersections all five|PASS|
|G5b nominal fit and apex Z 10|PASS|
|G5c 3 mm back and roof, 0.1 gap above tab|PASS|
|G6 geometry|PASS|
|G7 slicer and physical fit|UNVERIFIED|
|G8 documentation|PASS|

Scripts/c2_slot.py and c2_check_slot.py use headless Blender 5.1 factory startup. Validation/C2_K1.json and C2_K1_QA.json record checks. B1 and dependent parts pending.

## B1 blocked before cutting | K1 release d47babf

D13 updated in Data/wheel_params.json (interface only). Source SHA verified. Read-only check via python -I Scripts/c2_preflight.py. Validation/C2_preflight.json lists first-hit side rays sampled every 0.05 mm at the old axle Y. Each hit is [outward X, Y, Z, distance inside axial cutter limit, distance inside old radial limit] in mm. No outboard cap can protect points already inside the inboard cutter.

|Wheel|Visible outward X|Z|Inboard end X|Old cutter top Z|
|---|---:|---:|---:|---:|
|FL|44.8952|44.30|45.559|44.977|
|FR|44.5583|44.20|45.126|44.759|
|RL|45.9285|41.50|46.447|42.154|
|RR|45.6623|41.55|45.955|42.140|

G4 visible lip preservation FAIL for specified tool envelope. Proposed change is to limit the old tire sweep throughout the well against the actual arch skin. Preserve D13, D14 and the 40 mm tire, then retest insertion.

G5c FAIL as dimensioned. Floor Z18 minus bottom Z15 leaves 3.0. Downward 3.1 pockets end at 14.9. At least 1.3 extra material is required for 1.2 residual wall. Proposed hidden 1.5 mm local bosses seated in matching recesses with key split plane shifted accordingly. Keep chassis center key outside cockpit footprint.

B1, CH1 and IN1 blocked pending decision. IN6 and trim pending. Remaining assembly, plate, QA and physical gates UNVERIFIED. No B1 binary release.

## Amendment 1 | current checkpoint supersedes prior blocked plan

K1 d47babf accepted unchanged. Floor 15–18 stays solid. No bosses or tub keys. The three chassis key centers are (0, −90), (0, −35), (0, 88). Flat CH1 has no tabs. Six loose fillers 4.7 × 4.1 × 2.9 with provisional c=0.20. Scripts/c2_fasteners.py produced those, three keys and five optional 1.75 × 5.6 filament pin substitutes under Exports/{B1_body,CH1_chassis,IN_interior}. Individual print QA and self checks PASS (Validation/C2_fasteners.json). No assembly release.

Scripts/c2_body.py → Blender/Spitfire_Body_v002.blend is a **partial pre-well checkpoint**. Each of B1, IN1, IN4 and IN6 now has one connected component. Full mesh, wall and fit gates UNVERIFIED. Steering split for unsupported rim. Working interfaces in master mm follow.

- Cowl Z56.5 cropped inside X ±39, Y −37…6 with steering exclusion. Pin centers (±16,−22), 2.1 diameter to 53.5. Final outline pending.
- Dash plane Y −14, recess to −15.5, X −24…9 and Z43.5…48.5. Panel X −23.85…8.85, Z43.65…48.35, thickness 1.35.
- IN4 split Y −12 with axial bore centered X18.4 Z48. Check wall near column before release.
- IN6 deck Z53.0, Y44…67. Holes X ±8, Y59.5, Z50…56. Roof stock sampled at bore edge leaves ≥1.46 above blind ends. Scripts/c2_stock.py → Validation/C2_stock.json.
- IN1 floor Z18 with nominal 0.25 trim. Rear corners taper inward for well separation. Diagonal clearance to be checked.

### G4 hold on new disc

Item 7 caps the old sweep. Independent first-hit rays show the **new** R20.5 disc cuts the visible front lips even with no old sweep. At 25° from +Y toward +Z and R20.30 the first surface lies at outward X45.2968 FL / 44.8730 FR, inside specified ends 45.559 / 45.126. G4 FAIL for full reach. Proposed local axial stop before the lip with radius and insertion half-width unchanged. No well cut applied.

Scripts/c2_sections.py → Validation/C2_new_disc.json (outward X by angle for R20.1,20.2,20.3,20.4,20.5,20.6,21,22,23, zero means no hit in query) and Renders/2026-12-14_codex-body/{front_lips,sections,cowl,interfaces}.png.

### NOT IN B1

Well removal, pad/slot, bottom split and key pockets pending G4 decision. No component bounds file available at checkpoint. Bumper pockets, light recesses and extra handle repair absent. Body, chassis and interior STLs not released. Insertion with wheels, pins and loose fillers, G4 post-cut, G5, plate and final renders remain UNVERIFIED.
