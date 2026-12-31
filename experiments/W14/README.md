# ZM-01 · Day 5 W14 | Why the shoulder and knee need different responses

[中文](README.zh.md) · [10-second replay](side.mp4) · [Case comparison](results/comparison.csv) · [Bench tests](BENCH.md) · [Reproduction](RUN.md)

**Across 69 lateral trials, minimum right knee torque headroom rose from 2.45% to 12.52% and right shoulder headroom rose from 1.87% to 22.07%.** Both clear the project's 5% screening threshold with the same actuator limits and 2.769 kg assembly. Physical servos remain untested. The tightest axis is now right hip pitch at 2.70%.

![Two separate trials. Shading shows the 80 ms pulse. Orange is W13 and green is W14.](side.png)

## The original peaks occurred 420 ms apart relative to push onset

The two limiting cases involved pushes in opposite directions. Both applied 5 N to the torso for 80 ms starting 150 ms into swing. Each row compares runs from reset with the same inputs, seed and plant. Peak timing starts at push onset. Recovery starts at release.

| Original limiting case | Peak N·m | Peak time ms | Run RMS N·m | Minimum margin | Recovery ms |
|---|---:|---:|---:|---:|---:|
| [Right shoulder, left push 83](results/R_shoulder_window.csv) | 0.921 → 0.660 | 184 → 184 | 0.0398 → 0.0384 | 1.87% → 29.64% | 1330 → 1175 |
| [Right knee, right push 607](results/R_knee_window.csv) | 1.467 → 1.280 | 604 → 499 | 0.4581 → 0.4527 | 2.45% → 14.85% | 1370 → 1220 |

1. **Shoulder.** The brief peak coincided with rapid corrective arm motion. A 30 ms first-order filter smooths both shoulder targets and fades out 350–550 ms after detection. Another millimeter of leg shortening alone left the shoulder at 1.87% in the left push. [Parameter screen](results/screening.csv)
2. **Knee.** The longer peak appeared during weight acceptance after landing. The early catch sets the shortening cap to at least 8.5 mm and ramps in another 4 mm of lateral transfer correction between 115 and 270 ms after detection. During the following weight shift the leg retains up to 0.9 mm of shortening before extending gradually. The initial shoulder and lateral response left the worst knee margin at 4.82%. Adjusting extension timing brought it to 12.52%. [Iterations](results/stages.csv)
3. **Foot clearance.** A 9 mm shortening cap gave 10.076° tilt on seed 201, exceeding the 10° threshold. The adopted response briefly adds 0.45 mm to the swing lift parameter. Gait phase and contact dynamics determine actual clearance. [Settings](release.json) · [Hip sensitivity](results/hip.txt)

The same policy on both sides reacts to the existing gyro and sole-load feedback. The new response starts only on a fast lateral catch in the first 320 ms of swing. The controller has no access to the push vector, case name, random seed or world coordinates.

## Whole-body regression

- Free-base MuJoCo, 15 actuators, 1 ms physics and 5 ms control. All 100 runs from reset passed, with 1,228 valid steps across trials and zero torque saturation on all axes. The level run completed 50 steps, stopped, then took another six. It advanced 1.748 m with −5.34 mm lateral offset and 0.05° final yaw.
- The 69 lateral cases include a historical cap comparison with overlapping inputs. The new response activated in 27 trials. The other 73 main runs matched all original W13 result fields. Maximum lateral tilt was 9.767°, worst lateral slip was 0.953 mm and longest recovery was 1,365 ms. Slip across all 100 peaked at 2.562 mm.
- Headroom uses the directional speed-dependent capacity at each millisecond. The lowest lateral knee margin occurred on right push 390 ms, seed 11. The shoulder minimum occurred on right push 150 ms, seed 11. Across the whole suite, sawtooth terrain sets the right knee minimum at 5.92%. [All 15 axes](results/envelope.csv)
- [Eight extra draws](results/extra_comparison.csv) are separate. Revision B passed seven. The right foot on right push 809 stayed airborne for 95 ms. C increased that step to 100 ms and clearance from 4.610 to 5.033 mm. All eight passed on retest. These draws were used for tuning and the step exactly meets the duration floor.
- [Ten additional deratings](results/loss.csv) cut rated and stall torque simultaneously at both target joints. Both original cases passed at an additional 10% reduction. On right push 607, cuts of 15% and 20% saturated the knee for 1 and 71 ms respectively. Both failed despite completing six steps. Eight of ten passed. These limits apply only to the two tested cases.

## Before hardware release

Right hip pitch fell from 6.00% to 2.70% on right push 101. A 0.55 mm lift increment improved that case but clipped left hip pitch for 1 ms on left push 83 in the short screen. It was rejected. Real contact timing, backlash and supply sag require measurement. The 5% target applies to the two selected joints. The full assembly has no hardware clearance.

The [bench plan](BENCH.md) includes two original comparison windows and five revised load windows, static calibration, dynamic measurement, endurance, interlocks and offline replay. Both models are currently [MISSING](results/bench_status.csv) physical evidence. [Licensing](NOTICE)
