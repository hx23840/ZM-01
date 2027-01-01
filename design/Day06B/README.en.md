# ZM-01 · Day 6B　Keep 66 mm and retain the walking baseline

[中文](README.md) · [Scope](scope.md) · [Decisions](gates.csv) · [Reproduction](RUN.md) · [Audit](verification.csv)

**G1 remains open.** Keep the 66 mm hip spacing, 56 mm sole width, pelvis and W15 reference. All three matched variants met the T02 clearance goal and each regressed on existing walking gates. Submit the fixture and three-link schedule for measurement review only. No physical data or release for energization, procurement, dimension freeze or fabrication.

## 1　Foot separation and walking regressions

The original flat run reached 0.996 mm mesh separation at 31.130 s. The varied_120_45 surface gave a 0.132 mm envelope bound at 29.370 s. Move each foot reference out by d and increase lateral travel from 34 to 34 + d mm to preserve the support-side target at the end of transfer. Swing-only offsets decayed at landing. Wider stance alone hurt push recovery.

![T02 / 124](clearance.png)

| Variant | Minimum mm | Below 3 mm | Failed / 124 | Clipping ms | Min reserve % |
|---|---:|---:|---:|---:|---:|
| W15 baseline | 0.132 | 124 | 0 | 0 | 3.929 |
| 3 mm swing | 0.256 | 23 | 5 | 0 | 0.806 |
| 1.75 mm stance only | 3.264 | 0 | 34 | 27 | 0.000 |
| 1.75 mm matched | 3.614 | 0 | 3 | 0 | 1.775 |
| 1.50 mm matched | 3.112 | 0 | 4 | 0 | 0.387 |
| 1.625 mm matched | 3.509 | 0 | 3 | 0 | 3.038 |

**Keep 1.625 mm for mechanical review.** All three compensated variants meet the provisional 3 mm clearance goal. This one has the highest minimum reserve and ties the 1.75 mm variant for fewest gait failures. Minimum clearance occurs at 7.884 s in test_stress_390_3_R_1367. Five cases remain below the internal 5% actuator screen.

After a 30 s stand and six flat steps, the 1.625 mm variant reached 4.129 mm mesh separation and a 3.749 mm conservative bound covering all 34 foot parts and linear interpolation. Both the baseline and this variant completed the separate 50 + 6 step level run. Uneven surfaces and hardware errors require separate evidence.

**Why adoption is on hold**　Error realization 83 repeatedly exceeded the 10 mm lateral limit on two profiles. At 1.625 mm, final offsets reached 11.959 and 10.485 mm. Under rightward push 809, valid swing time fell from 105 ms to 95 ms against a 100 ms minimum. Avoid switching by profile or seed. Reopen offset estimation, foot tracking and drive identification only with new evidence.

[Method and metrology](protocol.md) · [Matched cases](matched.csv) · [Walking and clipping failures](failures.csv) · [Matched variants](exceptions.csv) · [Six steps](midpoint-steps.csv) · [Interval bounds](interpolation.csv) · [M5](M5.csv)

## 2　C001 dynamometer plan

W15, 1.50 mm and 1.625 mm each supply four extrema per leg joint across ten axes. They yield 33, 31 and 32 distinct traces. The union covers 100 signed cells through 3.00961 rad/s. The strictest peak lower bound is ≥1.58087 N·m (R_ankle_pitch). Maximum run RMS is 0.615350 N·m (L_hip_roll). Keep these separate from each other and the speed extreme. Zero measured units.

At 1.625 mm versus W15, right-knee reserve under right push 1237 rose from 4.61% to 16.50%. Right hip roll under left push 307 fell from 3.93% to 3.04%. Review [all sub-5% cases](midpoint-low.csv) at synchronized operating points.

[Test sequence, protection and gates](BENCH.md) · [Deltas](changes.csv) · [Coverage](coverage.csv) · [Repeat sheet](repeat-sheet.csv) · [Intake tests](intake-tests.csv)

## 3　Independent buses

Reject full ten-axis transactions at 5 ms on one link. Even 50 µs overhead yields a 5.52 ms last timeout. Split left, right and upper into independent five-axis links. At 200 µs overhead per response and a 500 µs shared budget, normal time is 3.43 ms and worst single timeout 4.02 ms, leaving 0.98 ms. Latch and inhibit new updates. Actual board timing, boot isolation and physical stopping remain unmeasured.

[Timing diagram](BUS.md) · [Ports](ports.csv) · [Deadlines](deadlines.csv) · [Interlock tests](interlock-tests.csv)
