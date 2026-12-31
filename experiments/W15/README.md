# ZM-01 · Day 5 review | Why did the robot keep walking with 2.70% left?

[中文](README.zh.md) · [20-second video](Day05.mp4) · [100 paired cases](results/comparison.csv) · [All 15 axes](results/envelope.csv) · [Bench and reproduction](RUN.md)

**Keep W15 as a simulation candidate.** Across the same 69 lateral trials, minimum right hip pitch torque reserve improved from 2.70% to 13.84%. All 100 main runs passed. Right hip roll and right ankle pitch remain below the project's 5% screen. No hardware measurements are available. Actuator selection, first articles and manufacturing remain open.

![Right hip pitch reserve on one matched rightward push rose from 2.70% to 23.58%](Day05.png)

## Finding the spike

A 5 N rightward torso push lasted 80 ms starting 150 ms into right swing, seed 101. W14 still had positive reserve and completed six steps. An AI-assisted comparison of the [old](../W14/results/hip_load.csv) and [new](results/R_hip_pitch.csv) 1 kHz traces showed target updates reaching the original drive at +158 and +159 ms despite a 5 ms control period. The second change was about 0.01534 rad. Torque reached −1.5164 N·m against a directional limit of 1.5585 N·m. This observation includes simulated delay variation. Physical timing needs synchronous measurement.

The [controller](ctrl15.py) uses the existing gyro and sole feedback. On a fast lateral catch within the first 320 ms of swing, it limits successive pitch targets at both hips to changes of 0.012 rad per 5 ms cycle for the rest of that swing. This acts on commands before delivery. Timing variation remains. Gains, torque curves, the 2.769 kg assembly, error distributions and acceptance criteria are unchanged.

The [short screen](results/screen.txt) records rejected choices. A 0.014 rad cap left only 4.53% right hip reserve on right push 11. At 0.011 rad the right foot on push 23 stayed airborne 80 ms against a 100 ms floor. All final trials started from reset.

| Comparison | W14 | W15 |
|---|---:|---:|
| Right push 101, peak right hip pitch torque | 1.516 N·m | 1.191 N·m |
| Same case, minimum reserve | 2.70% | 23.58% |
| Same case, recovery after release | 1,210 ms | 1,220 ms |
| Same case, peak tilt | 9.250° | 9.333° |
| Minimum across 69 lateral runs, right hip pitch | 2.70% | 13.84% |
| Same set, right knee | 12.52% | 11.56% |
| Same set, right shoulder | 22.07% | 21.33% |

## Test boundaries

- **Main suite.** 100/100 passed, 1,228 valid steps across resets and zero saturation on all 15 axes. On level ground, 50 steps, a stop and six more steps yielded 1.748 m forward travel, −5.34 mm lateral offset and 0.05° final yaw. Worst slip was 2.562 mm and peak tilt 9.804°. The response changed 27 runs. All original outputs matched in the other 73. The lateral subset includes a historical cap comparison with overlapping inputs. The suite includes tuning data.
- **[Known retests](results/retest.csv).** 8/8 passed. The marginal step on seed 809 increased from 100 to 105 ms airborne.
- **[New draws](results/holdout.csv).** Four new seeds, both directions, two push times after locking the settings. All 16 passed walking criteria. Fifteen also met the 5% screen on right hip pitch, right knee and right shoulder. Right push at 390 ms on seed 1237 left the knee at 4.61%. The [W14 control](results/W14_test_stress_390_3_R_1237.json) matched every original output field. The new limiter stayed dormant in that trial.
- **[Additional derating](results/loss.csv).** Ten trials reduced rated and stall torque at the right knee and shoulder together. Nine passed walking criteria. Right push 607 left 0.59% knee reserve at a 15% cut. A 20% cut saturated the knee for 70 ms and failed despite completing six steps. All three additional batches are separate from the main 100.

## Day 5 decisions

| Revision | Evidence retained | Still open |
|---|---|---|
| [W12](../W12/README.md) | Ankle mount thickened from 2 to 3 mm, [481-solid assembly](../W12/cad/ZM01-W12.step), inertial updates, cable routing, landing correction | Bearing stress, effective threads, print strength and wear at about 0.299 mm clearance |
| [W13](../W13/README.md) | Stance knee relief under backward pushes, [interfaces](../W13/INTERFACES.md) | Shoulder and elbow rear retainers use 6 mm CAD placeholders against 5 mm drawings. Check hole depth, axes and plugs |
| [W14](../W14/README.md) | Arm smoothing and weight acceptance, [bench procedure](../W14/BENCH.md) | Synchronized drive response, backlash, thermal behavior and supply |
| W15 | Pitch slew limit, [five-axis bench demands](results/targets.csv) and nine load windows | Right hip roll 3.93%, right ankle pitch 4.35%, extra knee trial 4.61% |

Prioritize physical leg drive capacity and latency under late pushes and sawtooth loads. Repeat the suite with identified parameters before a separate first-joint review. [All five evidence records](results/bench_status.csv) remain MISSING. [License](NOTICE)
