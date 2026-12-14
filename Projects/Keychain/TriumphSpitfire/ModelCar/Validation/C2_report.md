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
