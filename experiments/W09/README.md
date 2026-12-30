# ZM-01 · W09 | Terrain response and push recovery

[简体中文](README.zh.md) · [Offline replay](index.html) · [97 trials](results/summary.csv) · [Reproduction and criteria](RUN.md) · [Full assembly](../W08/cad/ZM01-W08.step)

**One controller crossed 2 mm ridges, shortened its stride in response to contact and gyro readings, and restored normal walking on level ground.** In MuJoCo, all 24 trials with 1 N and 2 N horizontal pulses passed. One 3 N case failed. Performance on physical hardware remains unmeasured.

![W09 crossing, gait switches and recovery times](overview.svg)

## 1　What changed

The W08 free base, estimated 2.769 kg mass, flat soles, 15 drives, transport delay, torque limits and stop tests remain in place. Repeating the W08 controller gave four valid steps and a missed landing at [115 mm](results/previous_115.json), then five valid steps and a settling timeout in a separate [135 mm trial](results/previous_135.json).

During the first 800 ms, the [controller](controller.py) ramps the forward reference 16 mm to match the ankle-to-sole-center offset. It also raises the nominal stance 5 mm to reduce knee flexion. Bilateral ankle roll damping rises from 0.05 to 0.085 s. The sole geometry and contact properties remain unchanged.

- **Forward reference.** Removing just this offset caused falls at [115 mm](results/unbiased_115.json) and [135 mm](results/unbiased_135.json).
- **Height.** With a 16 mm offset, a 3 N backward push in the fourth swing saturated the drives for [116 ms at the original height](results/posture_16_0_3_3.json). The [5 mm taller stance](results/mirror_B.json) peaked at 1.484 N·m without saturation.
- **Stride selection.** With switching disabled, both [115 mm](results/fixed_115.json) and [135 mm](results/fixed_135.json) passed. At 135 mm switching reduced peak tilt from 5.118° to 4.342° and reduced ten-step progress from 298.4 to 266.1 mm. The posture changes explain part of the improvement independently of switching.

## 2　How switching works

The controller receives two sole loads and body gyro measurements. It has no terrain map, obstacle height or push timing input. After 65% of the 780 ms swing, it records the first swing-foot load over 1 N. Contact before 700 ms, peak absolute filtered pitch rate over 0.205 rad/s or roll rate over 0.32 rad/s requests short steps. Changes take effect only after double support settles.

| Mode | Stride target | Transfer | Lift |
|---|---:|---:|---:|
| Normal | 32 mm | 900 ms | 14 mm |
| Short | 28 mm | 1000 ms | 14 mm |

Three consecutive steps with contact at or after 700 ms and peak pitch and roll rates below 0.18 and 0.30 rad/s restore normal walking. Intermediate conditions reset the quiet count. Arm swing uses a fixed normalization to prevent a command jump. Each JSON record contains step observations in history and switch events in modes.

| Test | Result |
|---|---|
| [Level](results/level.json) | 50 steps, stop, six more and stop. 1.723 m, no switch |
| 2 mm high, 10 mm wide at 105–165 mm in 5 mm increments | 13/13 ten-step runs. Minimum trailing clearance 41.825 mm. Longest settling window 185 ms |
| 2 mm high, 12 mm wide at 107, 127, 147 and 167 mm | 4/4 twelve-step runs |
| [Four ridges](results/route.json) at 105, 295, 510 and 690 mm | 30+6 steps, 992.4 mm forward, final lateral offset +6.2 mm |
| [Separated ridges](results/autonomy.json) at 135 and 585 mm | 28+6 steps, 970.4 mm forward. Short after steps 2 and 18, normal after 11 and 27. Final lateral offset −46.3 mm |

**Balance and path tracking are separate.** There is no closed-loop heading correction. Every ridge must register foot contact, and both trailing edges must clear the last ridge. These counts reflect deterministic positions, some used for tuning. Passing one location at 2.5 and 3 mm does not establish general performance above 2 mm.

## 3　Recovery after a push

The [test harness](bench.py) applies an 80 ms horizontal force at the base body's center of mass. On level ground it acts 430 ms into weight transfer or 260 ms into left or right swing, in each of four directions. No support or state reset is introduced during the trial.

After the pulse ends, a subsequent landing must occur. Each sole must carry more than 1 N, tilt must be under 3° and both absolute filtered rates below 0.15 rad/s for 100 continuous ms. This must occur within 2.5 seconds. The robot must take at least three valid steps counted from pulse onset, stop successfully and stay within all drive limits.

| Conditions | Passed | Limits |
|---|---:|---|
| Level, 1 N and 2 N | 24/24 | Four directions and three phases. Recovery includes waiting for dual support |
| Level, 3 N | 11/12 | [Rightward push in right swing](results/mirror_R.json) caused 4.293 mm stance displacement against the 3 mm limit and a settling timeout |
| Level, 5 N in left swing only | 2/4 | [Leftward](results/force_SwingL5.json) timed out. [Backward](results/force_SwingB5.json) settled but saturated for 6 ms |
| 2 mm ridge with 1 N and 2 N | 8/8 | One ridge at 135 mm and a pulse in the third swing. Recovery at 2 N took 600–750 ms across the four directions |

Recovery here means regaining stable support while continuing to walk. Getting up after a fall is outside the test. Actual drives, load-cell noise, terrain materials and printed strength remain unverified. The common tested range across directions and phases is 1–2 N for 80 ms.

[Software and documentation Apache-2.0](../W08/LICENSES/Apache-2.0.txt) · [Hardware CERN-OHL-W-2.0](../W08/LICENSES/CERN-OHL-W-2.0.txt) · [Notice](NOTICE)
