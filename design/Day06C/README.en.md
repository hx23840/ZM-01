# ZM-01 · Day 6C　Walking regressions and hip roll reserve

[中文](README.md) · [Scope](scope.md) · [124 paired cases](matched.csv) · [All joint margins](all-axes.csv) · [Reproduction](RUN.md) · [Verification](verification.csv)

**The walking simulation meets this review’s gates.** Use Day 6C as the proposed reference for subsequent regression tests and keep Day 6B for comparison. The same policy completed 1,372 steps over 124 fresh runs including the 50 + 6 step level test. There were no collisions, clipped outputs or invalid commands. Hardware remains at G1.

| Gate | Day 6B | Day 6C | Requirement |
|---|---:|---:|---|
| Final offset, deviation 83, profile 0 | 11.959 mm | 4.970 mm | Absolute ≤10 mm |
| Final offset, deviation 83, profile 2 | 10.485 mm | 7.953 mm | Absolute ≤10 mm |
| Early push 809, fourth step in air | 95 ms | 100 ms | ≥100 ms |
| Minimum right hip roll reserve | 3.038% | 5.375% | ≥5% |
| Minimum left hip roll reserve | 4.029% | 5.908% | ≥5% |
| Minimum sampled shoe separation bound | 3.509 mm | 3.340 mm | ≥3 mm |

Minimum clearance decreased by 0.169 mm, with the smallest value in test_stress_390_3_R_1367. The early recovery step reached the threshold exactly. Right hip roll exceeded its internal screen by only 0.375 percentage points. Real errors could erase both margins. The [existing right knee 4.9934% and ankle pitch 4.2856%](below5.csv) remain below 5%. No new joint-case pairs fell below this threshold. Drive selection and fabrication remain open.

![Right hip and fourth step](push.png)

## Evidence and changes

1. **Lateral drift.** The prior independent W11 flat-floor trim still accumulated at full weight after widening the commanded stance. Both 83 runs drifted in the same direction. Half-weight reduced offsets to 2.377 and 2.762 mm but one right knee reserve fell to 4.833%. Retaining 75% of the trim passed all eight calibrated cases. The policy has no access to true lateral position.
2. **Early recovery.** A 5 N, 80 ms push began 150 ms into swing. At 7.545 s the right sole was only 2.922 mm above ground. Increasing the existing early recovery lift correction from 0.45 to 1.05 mm raised clearance to 3.289 mm at that instant. The foot met all three conditions one 5 ms cycle earlier. Recomputed [samples](step4.csv) require height >3 mm, swing load <0.5 N and support >5 N simultaneously.
3. **Late recovery.** In case 307 the push started at 5.970 s. The original catch at 6.030 s left only 17 ms before peak torque, shorter than the nominal 25 ms delay. During 320–550 ms of swing, apply a mirrored 1.6 mrad support hip offset when filtered roll velocity toward support exceeds 0.24 rad/s, lean agrees, support exceeds 5 N and early recovery is inactive. Hold for 40 ms and fade linearly over 60 ms. The new trigger at 6.005 s reduced absolute demand at 6.047 s from 1.477 to 1.441 N·m with the same 1.523 N·m directional cap. See [synchronized data](right-hip.csv) and [248 hip minima](hips.csv).

The [controller](feedback6c.py) uses phase, existing calibration, gyro and foot signals. No identifiers, seeds or simulation truth enter its decisions. Four terrain runs without an applied push also triggered the hip correction and passed. Check unintended activations on real sensors. Early and late responses come from separate experiments.

## Handoff

- **Walking.** Keep Day 6B midpoint geometry, 66 mm hip spacing, 56 mm soles, 1.625 mm outward foot offsets, 35.625 mm sway, estimated W12 mass 2.769075 kg, C001 legs and C018 upper axes. Keep the original conditions, errors, ceilings and walking gates. Maximum tilt was 9.239°, support slip 2.519 mm and recovery 1,410 ms. This is a reused regression set. The ten separate derating checks fall outside this batch.
- **Mechanics.** [T02](T02.csv) passed a 30 s stand, six steps and stop. All 43,300 samples matched the previous telemetry and poses, retaining the prior 327 proxy-pair and ten harness records. The [linear interpolation bound](continuous.csv) of 3.749 mm covers 34 foot components for T02 only. The all-case minimum covers 16 shoe pairs at 1 ms. Measure assembly tolerance and flex separately.
- **Bench.** [Forty events](profiles.csv) cover peak, speed, reserve and full-run RMS of ten joints in 31 distinct traces. Of [100 signed cells](coverage.csv), 32 extend coverage or raise the conservative screen. Retain prior right-knee high-speed coverage despite zero current samples in that bin. Axis peak divided by 0.95 is a screening threshold. Never combine unrelated extrema into a loading command. Use the [bench plan](../Day06B/BENCH.md) for physical torque bounds, response, voltage, backlash, heating and uncertainty. No purchases, fabrication, energization or publication.
