# ZM-01 | W15 simulation handoff

[中文](README.zh.md) · [Evidence matrix](matrix.csv) · [Reproduction](RUN.md) · [T02 video](T02.mp4)

**G1 remains open.** Keep W15 for comparisons. The [development plan](../../plan/plan.en.md) requires physical axis geometry and drive data before selecting dimensions. Procurement, powered tests and first articles need separate decisions.

## What the walking evidence supports

[SDS v0.2](../SDS/ZM-01-SDS.en.md) sections 2 and 7 define the project screen. We applied the W01 numerical suggestions unchanged to W15. The 100 main runs, eight retests and 16 additional cases started with a one-second hold. We reran the flat-ground case with a 30-second hold and one six-step bout, keeping geometry, controller and gait parameters fixed.

| Test | Project criterion | Observed in one continuous run |
|---|---|---|
| Stand | 30 s, after 0.2 s each foot >1 N and tilt <5° | Left/right minima 13.22 / 13.27 N, peak tilt 0.6904° |
| Transfer and swing | Support >5 N, swing <0.5 N, lowest sole point >3 mm together for ≥100 ms | 410, 390, 390, 385, 390, 385 ms |
| Landing | Each foot advances >10 mm, support drift ≤3 mm | Minimum 30.554 mm, maximum drift 0.160 mm |
| Stop | Six alternating steps, each foot >1 N, final second span <1 mm on each horizontal axis | Base advanced 172.816 mm, minimum 12.925 N, spans 0.0759 / 0.0481 mm |
| Whole run | Tilt <10°, no invalid commands, abort if tilt >30° or base height <160 mm | 1.690° peak, zero invalid commands, no abort, zero torque saturation time |

Free base, 15 axes with modeled head and arms, 1 ms integration and 5 ms logging. A second run reproduced all 8,660 samples and the JSON result byte for byte locally. [Step events](T02-steps.csv) · [Telemetry](T02.csv) · [Result](T02.json). Physical ballast and upper-body tests remain open.

## Inputs and decisions

* **Mechanical design** — [16 bodies](bodies.csv) and [15 joints](interfaces.csv) give layout inputs. Hip roll origins are 66 mm apart. Modeled solids total 2,730.445 g and harness estimates add 38.630 g. Measurements are missing for [30 mounts](../../experiments/W13/inspection.csv) and [29 disc interfaces](../../experiments/W13/disc_inspection.csv). Four upper rear supports use 6 mm proxies versus 5 mm in the drawing. Leg rear support length is unknown.
* **Structure** — [W12 loads](../../experiments/W12/results/limited/loads.csv) are historical. Sizing requires W15 joint reactions at matching times, material and print-direction allowables, joint and life evidence.
* **Actuation** — [15-axis demand](axes-124.csv), [five priority axes](bench-targets.csv), [intervals](intervals.csv), [26 empty rows](input-26.csv) and [low reserves](below-5pct.csv) define the review scope. SDS I02 lists C018 for the legs. W15 models ten ST-3250-C001 leg drives and five ST-3215-C018 upper drives. Keep evidence separate by model and revision.
* **Electronics** — [W13 timing](../../experiments/W13/INTERFACES.md) gives 4.35 ms for ideal sequential reads at 1 Mbps before writes and turnaround. A 5 ms update and 25 ms nominal delay are assumptions. Measure full cycle time, simultaneous current, terminal voltage and temperature before sizing power.
* **Controls** — T07 needs five fault injections, state transitions, stopping distance, manual confirmation and no automatic restart. Set timing and stopping limits before testing. T09 includes independent reproduction and external kit assembly before release.

## Correction to the original bench scope

The [old targets](../../experiments/W15/results/targets.csv) covered the main 100 only. We included all 124 runs without added derating. Overlapping conditions preclude treating this as an independent reliability sample. Keep 10 additional derating trials separate, including one failure. Clipping can mask demand. T02 increased none of these extrema.

| Demand | Original → revised | Synchronized trace |
|---|---|---|
| Right knee maximum speed | 2.89502 → 3.00961 rad/s | [Torque magnitude 0.2770 N·m at 7811 ms](knee_speed.csv) |
| Right knee maximum run RMS | 0.459963 → 0.461462 N·m | [Trace](knee_rms.csv) |
| Right hip pitch peak | 1.319818 → 1.359548 N·m | [Trace](hip_peak.csv) |
| Right shoulder peak | 0.749466 → 0.781480 N·m | [Trace](shoulder_peak.csv) |
| Right ankle pitch maximum speed | 2.84973 → 2.89088 rad/s | [Trace](ankle_speed.csv) |

W14 introduced a provisional 5% engineering screen. The SDS specifies no such margin. The conservative bench review compares uncertainty-adjusted capacity with peak demand divided by 0.95 and requires sustained capacity above run RMS. Actual time histories and thermal tests remain essential. Peak torque and peak speed occurred separately. W14 screened lateral knee and shoulder cases and W15 also tracked hip pitch. The knee reached 4.61% on added seed 1237. Hip roll 3.93% and ankle pitch 4.35% are advisory.

## When to reopen simulation

Stop repeating nominal T02. Reopen on changed inputs, a known failure under investigation or a gap in the original criteria. Prioritize actual ST-3250-C001 geometry and response. [Bench protocol](../../experiments/W14/BENCH.md) still needs unit identity, calibration, fixture capacity, cost and Peter’s authorization. Compare 66 and 80 mm with identical measured constraints, clearance sweeps, transfer, delay, feedback and drive curves. Reject interference or task failure, then compare mass and serviceability. Unknown tolerances keep the choice open. Repeat affected tests after replacing masses, axes, mounts or actuator models.
