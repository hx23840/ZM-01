# ZM-01 · W10 | Push recovery, steering and continuous terrain

[简体中文](README.zh.md) · [Step viewer](index.html) · [All trials](results/summary.csv) · [Mirror pairs](results/mirror.csv) · [Reproduce and score](RUN.md)

**One MuJoCo controller walked all 12 continuous courses. Ten also passed the tracking limits.** The double-ridge end offset fell from 46.333 to 2.734 mm. Both sides recovered in all 16 mirrored 3 N lateral pairs. Physical validation is pending.

[Download the source](https://github.com/hx23840/ZM-01/archive/refs/heads/main.zip) and open index.html in this folder. Select English to compare W09 and W10 footfalls, scrub individual steps or inspect failures.

## 1　Does the other leg recover too?

The [W08 assembly](../W08/README.md) retains its estimated 2.769 kg mass, free base, 15 drives, sole dimensions, delays and torque limits. The only observations are two sole loads and a three-axis gyro. An 80 ms horizontal pulse is followed by a new landing, stable support, continued walking and a stop.

| 3 N toward the swinging leg at 260 ms | W09 stance slip | W10 stance slip | W10 recovery after release |
|---|---:|---:|---:|
| [Left swing, left push](results/Swing_2_L3.json) | 0.966 mm | 0.199 mm | 660 ms |
| [Right swing, right push](results/Swing_3_R3.json) | 4.293 mm, timeout | 0.201 mm | 660 ms |

Earlier pulses exposed the same sensitivity. As the body leaned toward the swinging leg, the foot struck early and the old support unloaded and slipped. W10 raises lateral shift amplitude from 32 to 34 mm and bilateral ankle roll damping from 0.085 to 0.11 s. Beyond 180 ms of swing, an outward lean over 0.030 rad triggers a shift of up to 12 mm toward the midline over 420 ms. During descent the controller shortens the landing leg reference using the 66 mm hip spacing and estimated roll.

- All 48 cases passed at 1, 2 and 3 N in four directions during both weight transfers and both swings. Another 24 lateral 3 N trials at 150, 200, 320, 390, 480 and 550 ms of swing passed. Across 16 lateral 3 N pairs, recovery times differed by at most 15 ms. Each leg had a different contact history.
- The 4 N lateral check at 260 ms passed 4/4. At 5 N only 2/4 passed. Pushing toward the moving leg caused a [left timeout](results/limit_2_L5.json) and a [right fall](results/limit_3_R5.json). Getting up after a fall was outside this test.

## 2　How can the heading recover while the position drifts?

W09 changed direction near the first ridge, walked several steps at that angle and nearly recovered its heading at the second ridge. The lateral displacement remained. W10 integrates all three gyro rates. During weight transfer it applies opposing fore-aft offsets capped at 2.6 mm per foot. It releases them during swing and estimates lateral travel from stride, heading and the previous lateral command. The lateral correction is capped at 2.5 mm. The controller has no world pose input or added hip yaw drives.

| Course | Steps | Travel | Final base Y | Final yaw | Peak absolute yaw |
|---|---:|---:|---:|---:|---:|
| [W09 double](results/w09_double.json) | 28+6 | 970.435 mm | −46.333 mm | −0.1473° | 7.3371° |
| [W10 double](results/double.json) | 28+6 | 1005.512 mm | −2.734 mm | 0.1001° | 3.5119° |
| [W10 four ridges](results/four.json) | 30+6 | 1010.820 mm | −5.203 mm | 0.0685° | 4.9977° |
| [W10 level](results/level.json) | 50+6 | 1775.850 mm | +2.636 mm | 0.0860° | 0.2775° |

The plus sign indicates a full stop and restart. On the double course the peak sole midpoint offset at touchdown fell from 51.408 to 9.468 mm. Keeping the new shift and damping while [disabling both steering corrections](results/no_steering.json) gave 100.016 mm of end drift. The four-ridge peak was only 0.0023° below the 5° gate. Gyro bias, cumulative integration error and unobserved slip can affect longer runs.

## 3　Continuous profiles and remaining failures

Each course has 12 connected longitudinal ramps with elevations from −2 to +2 mm. Each of three shapes was tested at three combinations of start and spacing. Three further shapes were evaluated separately. Every run requested 26 steps, a stable stop and six more steps. The feet had to contact every segment and clear the exit. Swing clearance was measured above the highest point of the entire course.

| Surface | Walking passed | Also passed tracking |
|---|---:|---:|
| Wave, irregular and sawtooth | 9/9 | 9/9 |
| Additional shapes | 3/3 | 1/3 |

[Removing the extra pitch damping](results/no_impact_35.json) gave 3.069 mm of stance slip. Above 0.42 rad/s of absolute pitch rate, W10 applies 0.015 s of bilateral ankle feedback to the excess only. [The same run](results/saw_130_35.json) then reached 2.807 mm. Higher gains tried during development caused violations and a fall on other courses.

[Extra profile 0](results/holdout_0.json) peaked at 5.666° yaw. [Extra profile 2](results/holdout_2.json) finished at −13.275 mm with a 16.344 mm peak sole midpoint offset. Both walked to completion but failed tracking. Extra profiles were seen during parameter comparisons, so they do not establish blind generalization. Cross slopes, compliant ground and loose gravel remain untested.

All 13 single 2 mm ridge placements passed. Ridge and pulse combinations passed 8/8 at 1–2 N. Four 2 N lateral pushes near the wave entrance passed with recovery in 590–725 ms. Combined runs score walking and recovery. Only lane=true records enforce the additional tracking limits.

The 127 records contain 120 standard W10 trials, four W09 comparisons and three ablations. Read each group under its own criteria. These deterministic cases do not estimate hardware reliability.

[Code and documentation under Apache-2.0](../W08/LICENSES/Apache-2.0.txt) · [Hardware under CERN-OHL-W-2.0](../W08/LICENSES/CERN-OHL-W-2.0.txt)
