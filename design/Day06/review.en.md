# ZM-01 · Day 6 | Keep the 66 mm reference and verify foot clearance and drive capacity

[中文](review.md) · [Plan](../../plan/day06.en.md) · [Review record](../../plan/day06-review.csv) · [Reproduce](RUN.md) · [Integrity checks](verification.csv)

**G1 remains open.** Retain the 66 mm reference. Revise the 80 mm pelvis and wiring before further comparison. The ST-3250-C001 demand set is ready for a bench proposal review. Measurements, equipment, fixtures and cost remain open. No dimensional freeze, procurement, powered test or fabrication approval.

## 01 · Physical interfaces | I02, Q02

[Map](interfaces.csv) · [Datum sketch](datum.svg) · [W13 references](../../experiments/W13/INTERFACES.md)

SDS v0.2 and W02 used C018 for the legs. This review follows W15 with ten C001 leg axes. Five upper C018 axes contribute to body poses and bus analysis. The distributor STEP identifies ST-3235M internally and cannot authenticate a C001 unit. Coordinates refer to the owning link. Tool entry centers come from mesh bounds. The sketch shows the selected row of housing holes.

Each joint has two housing mounts and two center retainers, 40 distinct IDs in all. M2 in Ø2.7 gives 0.35 mm nominal radial clearance. All ten rear retainer lengths remain unknown. Ø6.05 on Ø6 leaves 0.025 mm radial clearance and the rear disc rim has 0.2 mm nominal remaining thickness. Confirm axial clearance, runout and engagement. Physical evidence covers 0/40.

## 02–03 · Fit, sweeps and access | G1, Q02

![Front views and sections](fit-66-80.png)

The study uses W12 hardware geometry, frozen W15 control and 8,660 recorded T02 poses of the nominal 2.769075 kg system. For 80 mm, move each leg and its pelvic forks, hubs and fasteners out 7 mm. Keep the plate, shroud, fixed cable anchors and local joint angles unchanged. This is a geometric comparison. Redesign the connections and update mass, center of mass, inertia and wiring before comparing dynamics.

| Check | 66 mm | 80 mm |
|---|---:|---:|
| Aligned original pelvic holes | 8/8 | 0/8 |
| Zero-angle sole envelope gap | 10 mm | 24 mm |
| Minimum walking box separation | Soles 0.993 mm | Left thigh and forearm 3.590 mm |
| Minimum sole mesh distance at 31.130 s | 0.996 mm | 14.995 mm |
| Sampled left arm and thigh mesh groups at 34.885 s | 24.697 mm | 17.977 mm |
| Leg cable routes with walking interference | 0/10 | 2/10 |
| First sampled foot contact from home, one hip inward | 2° | 5° |

**Retain 66 mm.** Print tolerance, mounting eccentricity, foot flex and motion uncertainty can consume the nominal 1 mm gap. Require a positive lower bound after adverse errors and adequate coverage. That bound remains unknown. Prioritize the inner sole edges at 31.130 s and the roughly 0.384 mm thigh cable gap near the plug.

**Revise 80 mm.** Each of [eight bolts](pelvis.csv) is 4 or 7 mm from the nearest original hole center with only 0.20 mm nominal radial allowance. Under the Ø3 mm cable model, the left torso feed overlaps the rear shroud at 676 samples starting at 32.620 s, worst −0.286 mm. The right hip branch overlaps at 634 samples starting at 31.020 s, worst −0.290 mm. Both layouts have at least 10 mm of spare route allowance using the W08 length estimate. More length alone does not clear the shroud.

![Critical poses](worst-poses.png)

- [Pairwise checks](clearance.csv) · [Excluded pairs](excluded.csv) · [Pose table](poses.csv) · [Drawing](worst-poses.svg). Evaluate 327 W12 box pairs per configuration at each sample. Maximum projected gap over 15 candidate axes gives a separation lower bound when positive. A negative result flags proxy overlap. Exclude same-body and immediate parent–child proxies containing joint interfaces. Adjacent solids are only partially checked.
- [Triangle checks](mesh-check.csv) · [Sole bounds](soles.csv) · [Inward sweep](inward.csv). After pruning by box lower bounds, evaluate edge-to-opposing-triangle distances in both directions. Arm detail at a selected pose is a spot check. Also check zero, home and 1,069 samples across 15 single-axis sweeps at 1° increments. Each layout had 22 proxy pairs overlap during sweeps. With other joints at home, the feet first touched or intersected at 2° and 5° inward hip roll and calf covers at 4° and 8°. These are sampled hazards. They cannot define control limits. Selected cover separation at 90° left knee flexion was 1 mm. Ankle extremes are in the table.
- [Cable model](wires.csv) uses W12 polylines and radii against STEP-derived triangles, trimming electrical terminals as in W12. Bend fatigue, wear and cable-to-cable contact remain untested. [Access](access.csv) uses a hypothetical Ø3 × 60 mm straight bit and Ø5.8 × 7 mm plug center capsule. At both zero and home in both layouts, 28/40 driver paths were blocked and 20/20 plug center paths screened clear. [Staged access](sequence.csv) first seats motors in cradles, then checks hub retainers before forks, shells and opposite modules. All 40 probes cleared per layout. Confirm actual tools, handles, latches, peripheral screws and final joining sequence.
- [Mesh error](mesh-error.csv) · [Sampling](sample-motion.csv). W12 tessellation settings were 0.015 and 0.12. Chord plus radial rounding error was below 0.00124 mm for 32 specified rings only. Estimated endpoint movement bounds for the feet reach about 0.881 mm per 5 ms. These cannot constrain arbitrary motion between samples. Continuous clearance, global mesh error, deformation and tolerance stacks remain open.

## 04–05 · Loads and bench scope | I02, Q03

![Leg demand and synchronized knee traces](loads.png)

[Per-run records](leg-runs.csv) · [Ten axes](leg-demand.csv) · [40 events and trace sources](events.csv) · [Separate derating cases](derating.csv)

Checked 1,240 records across 100 + 8 + 16 runs. Reused available traces and replayed only 21 cases with missing synchronized evidence. Each reproduced the archived JSON. All four extrema per axis matched at archived precision. Nine of ten additional derating tests passed. Reducing the right knee and shoulder by 20% in seed 607 saturated the right knee for 70 ms. Clipped output can understate demand.

- Right ankle pitch had the highest instantaneous load at 1.500768 N·m. The provisional W14 screen implies 1.579756 N·m lower-bound capacity, above the modeled 1.569064 N·m rated reference. Verify transient and sustained performance separately before selecting or rejecting this drive.
- Left hip roll had the highest run RMS at 0.610813 N·m versus 0.608448 on the right. Right knee speed reached 3.00961 rad/s at 7.811 s with 0.2770 N·m torque magnitude. The 1.476156 N·m knee peak came from a separate sawtooth track. Keep independent extrema separate.
- Minimum right hip roll, ankle pitch and knee reserves were 3.93%, 4.35% and 4.61%. Knee seed 1237 missed the lateral screen. The other two are advisory. The 5% target is provisional.

[Coverage](bench-coverage.csv) · [Blank input](bench-input.csv) · [Offline validator](bench.py) · [17 synthetic tests](bench-tests.csv)

Twenty-five axis-specific speed bands, both rotation directions and both torque signs give 100 cells including drive and braking. All await measurement. The original 26-row worksheet remains unchanged. Account for uncertainty at speed boundaries. The W14 conservative comparison requires uncertainty-adjusted peak capacity ≥ axis peak ÷ 0.95 and sustained capacity > maximum run RMS. These screen coverage. Use time-aligned events within approved equipment limits, never issue a combined extrema command. Review backlash, latency, thermal response and duty separately. Synthetic tests check software only.

## 06 · Communication timing | I04

![Timing budgets](timing.png)

[Four budgets](timing.csv) · [24 scenarios](timing-scenarios.csv). W02 sync write uses 8 + 8N bytes. W13 sequential reads use 8 + 21 bytes per axis. Assume 1 Mbps, 8N1, one half-duplex bus, full write and read each cycle and no in-cycle retry. For ten and fifteen axes the wire floors are 3.78 and 5.63 ms. At 5 ms, slack is at most 1.22 and −0.63 ms. At 20 ms, 16.22 and 14.37 ms remain.

Reject this 15-axis full sequential 200 Hz schedule. Measure the other three. W02's assumed 50 µs per reply plus a fixed 500 µs allowance leaves 220 µs at ten axes and 5 ms. One timeout costs a total of 5.52 ms. Evaluate a separate leg bus and independent upper schedule first. No credit for SPI overlap. Turnaround, waiting, computation and worst queue times remain unmeasured. Record packet completion and mechanical response separately. The 25 ms latency is an assumption.

## 07 · Handoff

Use the [nine measurement items](measurements.csv) to verify identity, axes, rear support, access and foot-edge error. Keep 66 mm as the reference. Submit only a representative C001 bench proposal. The [W14 protocol](../../experiments/W14/BENCH.md) still needs lot identity, independent torque and angle calibration, fixture and protection limits, terminal voltage, thermal and duty limits, quotes and Peter's authorization. Suggested acquisition is ≥2 kHz raw, aligned at 1 kHz by common trigger. Missing critical limits or authorization block energization. Stop on faults or exceeded limits and retain the record. Costs await quotes.

Update the model and repeat affected cases only when physical data arrive. No unchanged nominal gait regression, procurement, fabrication, powered work or external release was performed.
