# ZM-01 · Day 5 W13 | Reducing support-knee load during a rearward push

[中文](README.zh.md) · [9 s simulation](knee.mp4) · [All trials](results/comparison.csv) · [15-axis envelope](results/envelope.csv) · [Physical interfaces](INTERFACES.md) · [Reproduce](RUN.md)

**Keep the W12 assembly and stance. Change how the body responds to rearward rotation.** In the paired 5 N, 80 ms rearward pushes, right knee headroom increased from 0.29% to 6.71% and left knee headroom from 0.72% to 8.07%. Other cases have smaller reserves. Hardware performance remains unverified.

![W13 at the right knee peak. The shaded interval marks the push.](knee.png)

## What failed and why

W12 completed the steps, but its right knee peaked 4 ms after the rearward force ended with only 0.00456 N·m to spare. Reducing the right knee's rated and stall torque by 0.3% caused 1 ms of saturation. [W12 sensitivity](../W12/results/limited/knee.csv)

Three full-body experiments used the same 100 W12 conditions, original acceptance tests, 15 actuators, 1 ms physics and a free base. Every run started from rest. Torque limits stayed fixed for the main comparison. No pose resets occurred during a run.

| Experiment | Passed | Decision |
|---|---:|---|
| [Stance rise 5 → 9 mm, offset 16 → 19 mm](results/high) | 88/100 | Rearward right knee peak fell to 1.344 N·m. Two falls and three missed touchdowns ruled it out. |
| [Original stance, rapid pitch response](results/final) | 98/100 | Triggered in 12 cases. Sawtooth terrain caused 4.497 mm sole displacement on one course and 7 ms ankle saturation on another. |
| [Gate by gait state and sole load](results/verified) | 100/100 | Activated only in the two rearward swing tests. The other 98 runs matched all original W12 outcome fields. |

## What changed

The [controller](absorb.py) uses existing feedback. During swing cycles 20–79 in normal gait, the swing foot must carry less than 1 N and the stance foot more than 8 N. Pitch rate must be below −0.21 rad/s, its filtered value below −0.11 rad/s and the filtered minus raw difference above 0.095 rad/s. Cautious gait disables the response. Neither force timing nor terrain labels reach the controller.

The two rearward pushes began about 260 ms into swing. The response was logged roughly 30 ms later. [Final settings](verify13.py) add 6, 3 and 3 mrad to support hip, knee and ankle pitch, subtract 60 mrad at both shoulders and subtract 15 mrad at the swing hip. The change builds over 45 ms, holds until 175 ms after detection and fades over 500 ms. Short windows helped tune the response. Only independent runs from reset count toward the results.

## Load and stability trade-offs

| Rearward push | Right support W12 → W13 | Left support W12 → W13 |
|---|---:|---:|
| Peak knee torque, N·m | 1.56450 → 1.46377 | 1.55770 → 1.44242 |
| Peak time after onset, ms | 84 → 142 | 81 → 59 |
| Whole-trial RMS, N·m | 0.4392 → 0.4307 | 0.4507 → 0.4435 |
| Minimum reserve, N·m | 0.00456 → 0.10529 | 0.01137 → 0.12664 |
| Estimated knee hole bearing pressure, MPa | 21.12 → 20.77 | 21.19 → 21.12 |
| Maximum stance center displacement, mm | 2.807 → 1.982 | 2.567 → 1.545 |
| Recovery after release, ms | 740 → 715 | 730 → 665 |
| Peak tilt | 4.284° → 4.780° | 4.371° → 4.876° |
| Same-side shoulder peak, N·m | 0.230 → 0.577 | 0.230 → 0.579 |

Both cases completed six steps and stopped. More shoulder torque and about half a degree of extra tilt accompanied the lower knee peak. Bearing pressure fell only slightly, especially at the left knee. Material strength, fatigue, cable motion and solid interference over the new motion require independent verification. [120 load records](results/loads.csv) · [Millisecond traces](results/traces)

## Full-body regression and limits

**100/100 passed with zero saturation across all 15 drives.** The set covers three level and ridge cases, 12 continuous courses, 28 nominal 5 N pushes, 48 lateral pushes with simulated errors, eight terrain runs reusing calibration and one historical 8.5 mm relief comparison. Separate runs totaled 1,228 valid steps. Maximum stance displacement was 2.562 mm and the slowest recovery after release took 1.380 s. The suite includes tuning cases and does not estimate hardware reliability.

- **Level walking** included 50 steps, a stop, six more steps and a second stop. The 2.769075 kg [W12 assembly model](../W12/cad/ZM01-W12.step) reached 1.747708 m with −5.344 mm lateral offset and 0.050° final heading.
- **Extra deratings** yielded 16 passes and five saturation failures in [21 tests](results/loss.csv). Reducing just the right knee by 6% passed. At 7% it saturated for 12 ms. With both knees reduced 6%, both support sides passed. At 7%, the right support test failed and the left passed. At 10%, both saturated. Clipped outputs understate unconstrained demand.
- **Across all cases** peak right and left knee torques were 1.47833 and 1.44242 N·m. Left knee minimum reserve was 3.91%. Right knee minimum was 2.45% in stress_150_3_R_607. The right shoulder had the smallest reserve of any actuator at 1.87% in stress_150_2_L_83. These were lateral pushes with simulated variation. Reserves use the instantaneous directional speed-dependent limit for each drive.

## Physical servo readiness

The revised housing schedule separates 20 leg M2 machine screws and 10 PA2 tapping screws on the arms and neck. The 29 center retainers have their own schedule. Four rear arm retainers use 6 mm CAD proxies while the drawing specifies PA3.0×5. Inertia remains unchanged for comparison. A conflicting internal STEP identifier restricts the distributor model to hole-spacing reference.

[Drawings, sources and checks](INTERFACES.md) cover mounts, discs, shafts, connectors, read-only half-duplex diagnostics and bench data. Packet and mock-port tests passed. No physical readback, torque curve, backlash, thermal, latency or thread-depth data were available. Actual fit, sustained load and physical walking remain unverified. No fabrication, printing or firmware work began.

[Licensing](NOTICE)
