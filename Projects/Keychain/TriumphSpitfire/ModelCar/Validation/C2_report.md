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
