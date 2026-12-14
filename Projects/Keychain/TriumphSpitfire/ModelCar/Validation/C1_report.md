# C1 | Spitfire
**K0 Ready for slicing** · Exports/K0_coupon/ · Blender/Spitfire_Coupon_v001.blend · Scripts/c1_coupon.py · Validation/C1_coupon.json

Import all 22 binary mm STLs as individual objects once, auto-arrange, single colour, 0.4 nozzle, 0.20 layers, no supports. Check preview for tiny pin adhesion and open slots. Target under 60 min, time UNVERIFIED. For a quick start try socket_20 + pin0, key_20_A/B + key_plug0, bore_15 + seat and PET.
Labels in hundredths mm per side except PET in tenths. Dry fit straight to shoulder, check daylight, play, chipping and room for glue. Pair matching key halves. Record smallest unforced fits and actual sheet thickness. Center 9.4 pin across two 5 deep holes for 0.30 each end, key depth 3.1 each. Five pins include two spares.

|Gate|K0|
|---|---|
|G1/2/4/5d new test solids|N/A|
|G3 loose tier 1|PASS|
|G5a binary STL edges, winding, dimensions|PASS|
|G5b physical insertion|UNVERIFIED|
|G5c floors 1.4, positive gaps|PASS|
|G6 geometry only|PASS|
|G7 slice/print/fit|UNVERIFIED|
|G8 report|PASS|

K0 released in cd163a5. Binaries local per 91948dd. Reimport QA in C1_coupon_QA.json via Scripts/c1_check_coupon.py.

## W1–3 | Geometry validated individually, pending K0

Recommend **40 mm** on all four. Only this diameter clears the sampled lip by ≥0.50 everywhere. Keep body fixed and relocate socket centers in C2. Recheck after removing fused wells.

|OD|FL|FR|RL|RR|Front / rear mean axle ΔZ|
|---|---|---|---|---|---|
|40|0.94 / 0.64|0.81 / 0.66|1.28 / 0.79|1.19 / 0.89|−2.75 / −0.93|
|41|0.37 / −0.02|0.22 / 0.004|0.73 / 0.16|0.64 / 0.26|−2.25 / −0.43|
|42|−0.15 / −0.71|−0.31 / −0.68|0.20 / −0.46|0.08 / −0.36|−1.75 / +0.07|

Each cell gives sampled minimum lip / well radial gap in mm. Negative means interference. Scripts/c1_arch.py uses GLB triangle centers facing inward (radial normal component below −0.45), radius 18–27, Z above axle minus 14 within the section width. Lip proxy = outer 2 mm of local return in adjacent 1° bins. Subtract the turned profile at each X. Validation/C1_arch.json records gap, angle from +Y, outward X and radius. Fused geometry makes attribution approximate. No continuous clearance guarantee. Display renders crop old wheels temporarily and may show gaps at the sill. No cuts to the reference.

All options put Z at OD/2. Subtract original FL/FR/RL/RR Z of 22.811/22.685/20.940/20.920 for individual changes. Body ride height and pitch change zero with relocated sockets, sill ~9.97. Retaining original axle mounts instead implies the listed mean height shifts and ~0.80° nose down for each OD, ignoring left/right residuals.

|Parameter|mm|
|---|---|
|W1 black, smooth|40 × 14, bore 23.30|
|W2 silver|23 seat, rear stop 25.6 × 1.2, 11.6 dome, 12 recesses, 4 lugs|
|W3 and socket|4 × 9.4, bore 4.4 × 5, 0.4 chamfer|
|Centers|±38.2305, −68.96 / +60.96, 20|
|Chassis land|absolute X 30.0305, mirror socket|

|Gate|W1–3|
|---|---|
|G1|PASS GLB SHA and bounds, source printability UNVERIFIED|
|G2 / G4|N/A new solids, source untouched|
|G3|PASS tier 1 loose glued, middle K0 provisional|
|G5a|PASS print profile and self tests, zero crossings, open, overfull or inverted. Tread error 0.00268, center offset <0.001|
|G5b|PASS designed shoulder only. Raw seated test FAIL flags 768 coplanar triangle pairs at Z 1.2, zero crossings. At 0.01 lift PASS. Seat radius 11.50 below bore 11.65 throughout insertion. Pin PASS. Chassis UNVERIFIED|
|G5c|PASS nominal tire wall >5 at faces, wheel socket wall >8 throughout depth. Open annular escape paths|
|G5d|UNVERIFIED appearance acceptance|
|G6|PASS individual geometry only. Slicer, time and support behavior UNVERIFIED|
|G7|UNVERIFIED sheet caliper, K0 winners and physical fit|
|G8|PASS|

Nominal glue spaces per socket (15/20/25) 13.55/16.96/20.46 mm³ plus chamfer, pin flank 59 mm². Key half 9.32/12.02/14.77 mm³, 48 mm² flank, centered rotation ±4.48/6.06/7.70°. Tire middle annulus 152.73 mm³, 1012 mm² flank. These are geometric capacities. Apply glue sparingly.

Scripts/c1_wheel.py reads Data/wheel_params.json. Local Blender/Spitfire_Wheel_v002.blend has four linked sets and hidden reference. Exports/W_wheels/ contains W1_tire.stl, W2_wheel.stl, W3_axle_pin.stl and Layout.md. Validation/C1_wheel_validation.json holds raw checks. Renders/2026-12-14_codex-wheel/ has quarter, side, car_side, car_front, FL, FR, RL, RR and survey plots. Use headless Blender 5.1 factory startup for builds and coupon QA, python -I for arch script. Binary files stay local.
