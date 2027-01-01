# ZM-01 · Day 6 | Leg fit and servo verification plan

[Closeout](../design/Day06/review.en.md) · All seven outputs are delivered. G1 remains open. The original plan follows.

[中文](day06.md) · [Review record](day06-review.csv) · [Plan v3.1](plan.en.md) · [SDS v0.2](../design/SDS/ZM-01-SDS.en.md) · [W15 matrix](../design/W15-handoff/matrix.csv)

**Planning status · G1 feasibility remains open.** Identify the mounting constraints of the 66 mm and 80 mm layouts under the W15 leg configuration. Determine which loads a representative ST-3250-C001 must cover to justify further evaluation. State which missing observations could change either decision.

## Basis and limits

- [W02](../experiments/W02/README.en.md) used C018. At 66 mm, 19/24 configurations completed without saturation or self-collision. At 80 mm, 0/24 did. These historical results motivate a comparison. SDS I02 still lists C018. [W15](../design/W15-handoff/README.md) models ten C001 leg units and five C018 upper units. Use W15 for this review and retain the discrepancy. Hardware selection remains open.
- Stance width means lateral spacing between hip roll origins. The baseline uses W12 mechanics, W15 control, flat feet, a free base, no backpack and 2.769075 kg modeled mass. Move each hip out by 7 mm for the 80 mm geometric comparison. Identify changes to pelvis attachments, masses and inertia before comparing dynamics.
- The nominal flat T02 simulation passed its screen. Reuse the archived 30-second stand, six steps and stop. The checks below govern today's deliverables. Hardware decisions follow the development plan.

## Work and acceptance

**A · Leg interfaces | I02, Q02 → mechanical design**

Use the [W13 review](../experiments/W13/INTERFACES.md), [mounts](../experiments/W13/model/case_fasteners.csv), [retainers](../experiments/W13/model/retainers.csv) and [W15 joint map](../design/W15-handoff/interfaces.csv). Filter for C001. Map model, revision, joint, datum, output axis, lugs, threads, rear support, connector and tool access to each assembly.

Deliver `interfaces.csv` and a measurement sketch with datums. Trace ten leg joints, 20 housing mounting positions and 20 front/rear center retainers without omissions or duplicate IDs. Record units, source, nominal value, tolerance or uncertainty and physical status. The distributor STEP carries an ST-3235M identifier and cannot authenticate C001 dimensions. Prioritize the W13 nominal 0.025 mm radial gap, 0.2 mm remaining rear rim thickness and unknown rear retainer length. Keep unknowns open.

**B · Compare stance widths | Q02, G1 → pelvis and leg layout**

Use A, the [W12 model](../experiments/W12/model/flat.xml) and [T02 poses](../design/W15-handoff/pose.npz). Draw matched front views and critical sections at the same scale. Hold local joint angles, brackets, feet and comparison poses fixed. Check neutral, joint limits, knee and ankle sweeps, medial foot and arm clearances, wiring and assembly access. Sample the 8,660 poses at 5 ms intervals. Report sampling and mesh error. Discrete sampling alone cannot establish continuous clearance.

Deliver `fit-66-80.svg`, `clearance.csv`, worst poses and a check script. For each pair in each layout report part names, minimum signed clearance, first interference or checked range, timestamp or joint angle, and evidence. Document excluded mating surfaces. Nominal interference or blocked access sends that layout back for revision. Subtract adverse dimensional, eccentricity, assembly and calculation errors from nominal clearance. A known lower bound ≤0 requires revision or better measurements. Unknown bounds remain open. A positive lower bound with adequate coverage passes only that geometry check. Mark any missing 80 mm attachments and required dimensions explicitly.

**C · Common drive demand across both legs | I02, Q03 → servo bench**

Use [124 runs](../design/W15-handoff/axes-124.csv), [five-axis targets](../design/W15-handoff/bench-targets.csv), [26-row template](../design/W15-handoff/input-26.csv) and the [W14 protocol](../experiments/W14/BENCH.md). Review ten axes across 100 main runs, eight retests and 16 additional trials. Keep ten added derating runs separate, including the failure. Preserve the original four leg axes and one shoulder in the five-axis worksheet. Verify each leg joint's peak torque, run RMS, top absolute speed, minimum reserve and source case independently.

| Required cross-check | W15 simulated reference | Purpose |
|---|---|---|
| Right ankle pitch peak | 1.500768 N·m | Transient demand |
| Maximum left hip roll run RMS | 0.610813 N·m vs 0.608448 on the right | Sustained duty |
| Right knee maximum speed | 3.00961 rad/s at 7.811 s with 0.2770 N·m torque magnitude | Detect the old 3 rad/s cutoff |
| Right knee low reserve | Right push seed 1237, 4.61% | Separate from speed seed 1367 |
| Lowest right hip roll and ankle pitch reserves | 3.93% and 4.35% | Retain both risks |

Deliver `leg-demand.csv`, `bench-coverage.csv`, synchronized traces by case and a validation script. Reconcile results at archived precision and investigate differences. Retain 1 ms timestamps, signed speed and torque, direction, duration and saturation for critical events. Reuse traces first. If synchronization evidence is missing, replay only the affected case with frozen inputs and compare against the archive. Distinguish uncovered ranges from capacity shortfalls. Detect omitted high-speed intervals, missing directions, wrong models and empty measurements. The W14 provisional 5% screen uses uncertainty-adjusted lower bounds of peak capacity ≥ peak demand ÷ 0.95 and sustained capacity > run RMS. Never combine independent extrema into an operating point. Thermal verification remains separate.

**D · Feedback timing | I04, G1 → controls and electronics**

Apply the [W13 protocol assumptions](../experiments/W13/INTERFACES.md) to ESP32-S3 with ten leg axes and fifteen whole-body axes at both 5 ms and 20 ms. Ideal sequential reads for 15 axes at 1 Mbps take at least 4.35 ms. W15 assumes 5 ms updates and 25 ms nominal latency.

Deliver `timing.csv` for four combinations. Break out writes, reads, turnaround, waiting, retry policy, IMU and computation time, overlap, worst cycle and slack. Distinguish transmission, reply and mechanical response. Reject schedules whose lower bound exceeds the deadline. Unknown worst cases remain open. Only a complete worst cycle within the period qualifies a schedule for consideration. Real-time operation still needs measurement.

**E · Review | G1 → Peter and the next engineering cycle**

Deliver `review.md`, `review.en.md`, a measurement list, reproduction commands and failure evidence. Update the [review record](day06-review.csv). For each layout state retain, revise or measure, with the deciding evidence. Determine readiness to submit a representative C001 for bench review. Specify item, datum, method, range, accuracy basis, cost, stop conditions and decision impact for missing data. Follow W14 for fixtures, calibration, protections and limits. Its suggested acquisition is ≥2 kHz raw with common triggering and 1 kHz alignment. No powered work without confirmed limits and authorization.

## Stop rules

Place engineering outputs in `design/Day06/` when execution starts. B follows A. C and D can proceed independently. E consolidates the evidence. **Record deliverable completion separately from design acceptance.** Finish feasible geometry calculations, demand checks and timing budgets even when measurements are missing. A task list alone is insufficient. Each row requires a result, evidence path and limits on use.

Keep G1 open while physical axes, tolerances or drive response are unresolved. Once measured inputs change, revise geometry, inertia or drive models and recheck affected T02 and risk cases with matched loading, feedback and lateral transfer. Exclude unchanged regressions, gait searches, firmware, PCB, printing, purchases, power-up and publication today. Schedule T07 fault testing, wheel feet and drone work separately.
