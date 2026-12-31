# Spitfire ModelCar — components + print queue

Statuses: Pending · In progress · Ready for validation · Geometry validated · Ready for slicing · Ready to print · Printing · Printed · Fit verified · Assembled · Blocked · Rework required.
Never set Printing/Printed/Fit verified/Assembled without user confirmation. D16: car parts are printed by the CUSTOMER (P1S) — our final status for them is "Released (3MF)"; only K0/K1 get printed/fit-tested by us (X2D). Times = estimates until a Bambu Studio number is recorded (mark `BS`).
Source bounds (MASTER frame, mm, FRONT=−Y, +X=car left) filled by Qwen Q6 — all EST until checked.

## Inventory
| ID | Component | Qty | Rev | Colour | Source bounds (y / z) | Interface | Depends on | Owner | Status |
|---|---|---|---|---|---|---|---|---|---|
| K0 | Fit coupon (pin/key clearance 0.15/0.20/0.25, tire-on-wheel, PET slot) | 1 set | 1 | any | – | tests D4/D8 | – | Codex C1 | Printed X2D, fit OK all sizes (user 2026-12-15); PET slot not tested |
| K1 | U-slot coupon (slot c 0.15/0.20/0.25 + tabs + 3 mm spacer, uses K0 pins) | 1 set | v002 | any | – | tests D13 | – | Codex C2 | Printed X2D; slot width + filler OK all sizes (user 2026-12-15); pin crosswise in arch + height NOT tested (`Exports/K1_slot/`, see `Validation/C2_report.md`) |
| W1 | Tire | 4 | 1 | tire black | OD 40 × 14, bore 23.30 | glue on wheel, rear stop | K0 | Codex C1 | Geometry validated — HOLD (K0) |
| W2 | Wheel (rim + dish + hubcap + lugs; optional dark centre body) | 4 | 1 | silver (+dark) | seat Ø23, stop Ø25.6 | Ø4.4×5 pin socket, back land |x| 30.03 | K0 | Codex C1 | Geometry validated — HOLD (K0) |
| W3 | Axle pin | 4 (+spares) | 1 | any | Ø4.0 × 9.4 | wheel socket + body U-slot (D13) | K0, K1 | Codex C1 | Geometry validated — HOLD (K0/K1) |
| B1 | Body shell (hood, fenders, doors, quarters, trunk, arches) | 1 | – | red | whole car minus wheels/interior/glass/bumpers | keys to CH1, IN1; windshield seat | Q-series, decisions | Codex C2 | Pending |
| CH1 | Chassis / bottom plate | 1 | – | black | z 0…~10 underside | axle sockets, keys to B1 | B1, W2 | Codex | Pending |
| IN1 | Interior tub / floor | 1 | – | black | cockpit | keys to B1/CH1, seat/dash seats | B1 | Codex | Pending |
| IN2 | Seats L / R | 2 | – | black | y −25..−12 / z 44..56 (EST) | pins into IN1 | IN1 | Codex/Qwen | Pending |
| IN3 | Dashboard | 1 | – | black | y −16..0 / z 48..56 (EST) | glue ledge in B1/IN1 | B1 | Codex | Pending |
| IN4 | Steering wheel (+column) | 1 | – | black | x 10–30, y −5..0, z 40–55 (symmetry hotspot) | pin into IN3 | IN3 | Codex | Pending |
| IN5 | Centre console | 1 | – | black | x −5..5, y −20..−8, z 46..56 (EST) | merge into IN1 if small | IN1 | – | Pending |
| IN6 | Folded roof bundle | 1 | – | black | y 10..40, z 58..70 (EST) | glue on rear deck, 2 pins | B1 | Codex | Pending |
| G1 | Windshield frame | 1 | – | red | top z 77.6, y≈−26..0 (EST) | ledge + PET insert, pins to B1 | B1, sheet thickness | Codex | Pending (0.5 PET provisional) |
| G2 | Windshield insert template | 1 | – | – (PET) | – | – | G1 | Codex | Pending |
| T1 | Front bumper | 1 | – | silver | y −120…−105 (EST) | 2 pins | B1 | Codex/Qwen | Pending |
| T2 | Rear bumper | 1 | – | silver | …+120 (EST) | 2 pins | B1 | Codex/Qwen | Pending |
| T3 | Bumper guards | 2–4 | – | black | not found (present:false, Q6) | glue on T1/T2 | T1, T2 | – | Pending |
| T4 | Grille | 1 | – | silver/black | y −118..−108, z 25..42 (EST) | recess in B1 | B1 | – | Pending |
| T5 | Mirror(s) | 1–2 | – | silver | x ±(18..26), y −5..10, z 50..58 (EST) | pin | B1 | – | Pending |
| T6 | Door handles (remove extra front one) | 2 | – | silver | x ±(10..30), y −10..−2, z 40..50 (EST; bilateral, L-dominant D1) | recess / paint | B1 | – | Pending |
| L1 | Headlights | 2 | – | headlight white | x ±(15..25), y −115..−108, z 38..48 (EST) | recessed insert | B1 | – | Pending |
| L2 | Front indicators / side markers | 2–4 | – | amber | not found (present:false, Q6) | recessed insert (or combine) | B1 | – | Pending |
| L3 | Tail lights | 2 | – | red/amber | x ±(15..25), y 108..120, z 40..50 (EST) | recessed insert | B1 | – | Pending |

## Print queue (one P1S)
| # | Job | Parts | Est. h | Earliest | Export | Status |
|---|---|---|---|---|---|---|
| 1 | Fit coupon | K0 | ~0.7 | Tue AM (Mon night if ready) | `P/Exports/K0_coupon/` | Pending |
| 2 | Wheels + tires | W1×4, W2×4, W3 | ~4–5 | Tue AM after K0 result | `P/Exports/W_wheels/` | Pending |
| 3 | Interior set | IN1–IN6 | ~5–6 | Tue PM | `P/Exports/IN_interior/` | Pending |
| 4 | **Body shell** (critical) | B1 | ~12–16 | **Tue ~18:00 overnight** | `P/Exports/B1_body/` | Pending |
| 5 | Chassis | CH1 | ~4–5 | Wed AM | `P/Exports/CH1/` | Pending |
| 6 | Trim + lights + windshield | T1–T6, L1–L3, G1 | ~3–4 | Wed PM | `P/Exports/T_trim/` | Pending |
| – | Reserve | reprints | – | Thu | – | – |
