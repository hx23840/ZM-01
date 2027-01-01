# ZM-01 · Day 3 walking review

[中文](README.md) · [Interactive results](index.html) · [English video](../../launch/Day03/ZM-01-Day03-EN.mp4) · [Sections](sections.svg) · [Run logs](runs.json) · [Matrix](matrix.csv) · [Timing](bus.csv)

**Keep 66 mm as the simulation baseline at G1.** Keep 80 mm as a comparison. The 96 mm layout shows arm interference. Mechanical fit remains open. There is no release for printing, procurement or PCB fabrication. Wheels, drone and arm motion are out of this walking test.

## Why the wider stance lost ground

Stance is the distance between hip roll axes and between foot centers at zero angles. Shift is the commanded displacement toward the support side. Actual center-of-mass travel can differ. All four examples use 740 ms transfers and the same D exterior.

| Stance / shift mm | Valid steps | Base travel mm | Peak N·m | At limit ms | Outcome |
| --- | ---: | ---: | ---: | ---: | --- |
| 66 / 32 | 6 | 208.68 | 0.871 | 0 | Stopped |
| 80 / 32 | 1 | 11.39 | 0.981 | 9 | Support foot slipped 6.247 mm during step two, then landing timed out |
| 80 / 40 | 6 | 200.91 | 0.981 | 87 | Stopped, left and right hip roll at limit for 45 and 38 ms |
| 96 / 32 | 0 | −7.45 | 0.981 | 667 | Shell contact and landing timeout |

Each stance used lateral commands from 30 to 44 mm in 2 mm increments and transfers of 680, 740 and 800 ms. **19/24, 6/24 and 0/24** passed the six-step and stop checks. Of those, 19, 0 and 0 also avoided clipping and detected dynamic self-contact. These counts describe a parameter grid and cannot predict physical reliability. The 147 main runs include 3 stand and single-step cases, 72 grid cases and 72 stress cases. Geometry revisions and buffering are separate.

## Acceptance checks

The W01 floating base has ten position-controlled joints. Physics runs every 1 ms, simulated foot forces and gyro feedback every 5 ms. Swing takes 620 ms with a 38 mm step command and 14 mm lift. Defaults are 5 ms command updates, 25 ms fixed delay and flat terrain with friction coefficient 0.8. Total mass is 1.864 kg including an estimated 126 g for covers. MuJoCo derives link inertia from individual proxies. Joint armature is provisionally 0.003 kg·m². Backlash, gains, mass distribution, friction, reflected inertia and sensing still need calibration.

- For at least 100 consecutive ms, the swing sole must clear 3 mm with less than 0.5 N on it and over 5 N on the support foot. Swing advance must exceed 10 mm, support slip must stay within 3 mm and touchdown load must exceed 1 N. Settling requires both feet above 1 N and absolute filtered roll rate below 0.15 rad/s for four consecutive samples. Timeout is 0.5 s.
- A stop request arrives about 65% through the last swing, followed by 3 s of physics. During the final second, each horizontal axis must vary by less than 1 mm, both loads must exceed 1 N, tilt must stay below 5° and the controller must return to Stand. Overall peak tilt must be below 10°, steps must alternate with no invalid commands and average base travel must exceed 20 mm per step. Fault displacements are diagnostic only.
- All three 30 s standing tests passed from 0.2 s onward. At 66 and 80 mm one valid step and stop moved the swing foot 37.48 and 36.79 mm, but the base advanced only 18.68 and 18.45 mm. Centering after a single 38 mm step predicts about 19 mm. Both retain the original overall failure flag. The 96 mm case failed the step itself.
- The envelope_ms metric counts each millisecond when any drive reaches its current speed-dependent limit, once per millisecond. The 12 V screening cap is 0.980665 N·m. Motoring derating uses 2.942 N·m stall and 45 rpm no-load speed. Thermal margin and usable hardware torque remain unknown.

## Mechanical audit

The [FEETECH ST-3215-C018 drawing, p. 6](https://www.feetechrc.com/Data/feetechrc/upload/file/20240507/6385067068652648096680943.pdf) places the shaft 12.5 mm from the longitudinal midpoint. The inferred near-end distance is 45.23 / 2 − 12.5 = 10.115 mm. W01 used 12.5 mm from the end. W02 uses a conservative 45.23 × 24.73 × 36.5 mm box including both projections at 55 g. The 38 mm spacing within each hip and ankle pair and the locations and 3 mm thickness of the bracket plates are provisional.

[Offline checks](fit.json) sampled separate bodies every 10 ms, including parent-child pairs normally filtered from dynamics. They exclude overlaps within a rigid body, wiring and actual wall thickness. Straight-leg sole gaps are 10 and 24 mm. At 66/32 the minimum sampled sole gap is 4.72 mm. Hip, knee and ankle minima are 0.52, 2.25 and 1.86 mm. At 80/40 the sole gap increases to 17.66 mm but hip clearance drops to 0.29 mm.

| Isolated left joint, 1° increments from zero | First W02 overlap | W02b proxy change | 66 mm sweep minimum |
| --- | --- | --- | ---: |
| Hip roll ±25° | ±14°, pelvis and M1 | Raise pelvis lower edge 1.5 mm | 0.77 mm |
| Knee 0–100° | 95°, thigh and calf covers | Trim both facing edges by 3 mm | 0.39 mm |
| Ankle roll ±22° | ±13°, bracket and shoe | Lower shoe top by 6 mm | 2.26 mm |

Hip pitch from −70° to 25° and ankle pitch ±38° cleared their adjacent pairs. At 80 mm the revised arm and hip bracket still overlap at +17° hip roll. Each isolated sweep covers the adjacent bodies at that joint only. Combined poses remain open. W02b changes physical proxies and recalculates inertia at constant mass. Cosmetic meshes are unchanged. See the [revision tests](revision.json) and [long run](endurance.json). The video shows the original W02 comparison.

**W02b 66/32** walked 50 steps to a stable stop at 1.881 m, then six more steps to a second stable stop at 2.109 m. Peak torque was 0.871 N·m and peak tilt 2.212°. There was no clipping or detected self-contact. Minimum sampled walking clearance was 1.52 mm. The 0.39 mm minimum belongs to the separate 100° knee sweep.

## ESP32-S3 and fault behavior

The UART1 proposal uses [ESP-IDF UART](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-reference/peripherals/uart.html). The half-duplex estimate follows [SyncWritePosEx](https://github.com/Robot-Maker-SAS/FeetechServo/blob/main/SMS_STS.cpp), the [register map](https://github.com/Robot-Maker-SAS/FeetechServo/blob/main/SMS_STS.h) and [packet implementation](https://github.com/Robot-Maker-SAS/FeetechServo/blob/main/SCS.cpp). Verify the actual firmware map and response behavior.

- At 1 Mbps 8N1 each byte takes 10 µs. Ten synchronous targets use 8 + 10 × (1 + 7) = 88 bytes. Reading addresses 56–70 separately needs 8 request and 21 response bytes per joint. The wire time alone is 3.78 ms.
- Reserve 0.50 ms locally and assume 0.20 ms turnaround and extra waiting per response. With all responses this takes 6.28 ms. With a 1 ms deadline from each request end to full reply and no in-cycle retries, all missing responses cost 12.18 ms. The assumed full-read budget fits 20 ms and exceeds 5 ms. Actual worst-case delay, late packets and missed deadlines require measurements.
- Candidate schedule per 5 ms tick writes ten targets and reads rotating groups of 3, 2, 3 and 2. Each joint updates every 20 ms. Three missing responses cost 4.62 ms. Plan a separate 200 Hz SPI IMU. Internal servo response remains unknown. Simulated feedback uses foot force and gyro only. The 25 ms injected delay is independent of this bus estimate.
- At 66/32, 20 ms target updates completed six steps with 354 ms of clipping. A 0.85 N·m cap clipped for 438 ms. At 0.70 N·m the model fell after two valid steps. Five seeds with 15–30 ms delay completed with 74–83 ms of clipping. An ideal receiver applying every command at 30 ms removed clipping by making delay constant. This assumes a capability unverified on the servo. At 80/40 none of the five jitter trials passed and the 20+6 restart test yielded only 22 valid steps.

## Next checks

Verify knee end faces, 25T horn, rear support, mounting holes, tool clearance, 3P connectors and wire bends in CAD. Include wall thickness and tolerances, then test combined poses and deflection under single-leg load. Record packet start, bus turnaround, last byte, IMU timestamp, loaded servo response and recovery from lost replies. Prioritize knee clearance and the failure at 0.70 N·m.

## Reproduce

Use Python 3.12 in the project root. Skip the first two lines if the environment exists. The first seven scripts run without a display. Rendering requires a graphical session and FFmpeg.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r experiments/W01/live-requirements.txt
.venv/bin/python experiments/W02/study.py
.venv/bin/python experiments/W02/fit.py
.venv/bin/python experiments/W02/revision.py
.venv/bin/python experiments/W02/endurance.py
.venv/bin/python experiments/W02/bus.py
.venv/bin/python experiments/W02/sections.py
.venv/bin/python experiments/W02/report.py
.venv/bin/python experiments/W02/movie.py
.venv/bin/python experiments/W02/play.py
```

On macOS double-click [ZM-01-W02.command](../../ZM-01-W02.command). Press 1, 2 or 3 for the three video cases. W walks, S requests a stop, Space pauses, R resets and Tab switches to physical envelopes. The viewer walks continuously. The automated tests request stops. Code and documents use Apache-2.0. Hardware designs use CERN-OHL-W-2.0.
