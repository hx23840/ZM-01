# ZM-01 · W11 | Push recovery and heading on uneven ground

[简体中文](README.zh.md) · [Offline viewer](index.html) · [281 records](results/summary.csv) · [Mirror pairs](results/mirror.csv) · [Reproduction and data](RUN.md)

**ZM-01 recovered from all 28 nominal 5 N pulses lasting 80 ms. All 12 continuous courses passed walking and tracking checks.** These results use the 2.76865 kg, 15-drive free-base model in MuJoCo. Physical walking, device noise and servo performance still need measurements on ZM-01. Each group below has its own conditions.

## Catching an outward push

With W10, a push toward the moving foot 260 ms into swing caused an unstable landing on the left and a fall on the right. W11 adds a smooth 2 mm shift toward the support leg during normal swing and 6 mm in cautious mode. Recovery took **1.15 s and 1.20 s** in the two original failures.

At 150 and 390 ms this adjustment alone still failed. When roll toward the swinging foot exceeds 0.018 rad and filtered roll rate in the same direction exceeds 0.36 rad/s, the controller speeds up the swing reference over 125 ms and eases off near touchdown. It temporarily raises the leg shortening cap from 6 mm to 7.5 mm. Physics time, command latency, contact counts and drive limits stay in force. The controller receives sole loads and gyro rates. It has no advance knowledge of the push, terrain or world pose.

| Trial | Outcome |
|---|---|
| 5 N during transfer at 430 ms or swing at 260 ms, four directions and both legs | 16/16 recovered |
| Lateral 5 N at 150, 390 and 550 ms into swing, both legs and directions | 12/12 recovered. Disabling the catch failed all four difficult cases |
| Outward 5 N at 150 and 390 ms, both legs, 12 sets of combined errors | 48/48 recovered. Longest recovery 1.375 s, maximum support slip 0.926 mm |
| Sensor errors, drive variation and both together, 3 N and 5 N | 16/16 each after static calibration, using four common seeds |
| Noise from an [external stationary VN-100 recording](https://github.com/RobuRishabh/Driver-for-VectorNav-VN-100-Inertial-Measurement-Unit-to-parse-VNYMR/blob/d831d4921b1b0895096abfcfa5b985c0dca35ddd/imu_driver/data/imudata_stationary/imu.csv) added to simulated gyro rates | Four pushes and two courses passed. Three-axis noise only, with overlapping windows |

**Margins are narrow.** Backward push force_Swing_2_B reached 2.973 mm of slip, only 0.027 mm below the limit. Trial stress_150_3_R_201 reached 9.728° of tilt, leaving 0.272°. In the same case, 7 and 8 mm caps caused 12 and 1 ms of saturation respectively. At 8.5 mm tilt exceeded the limit. The first eight parameter sets informed development. Seeds 307, 401, 503 and 607 added 16 successful trials after fixing the cap at 7.5 mm. The push gate measures recovery. Final yaw in the difficult case was 2.087°, outside the separate 1° straight-line limit.

## Terrain and calibration

Cautious stride dropped from 28 to 24 mm. Regular stride remains 32 mm. Each continuous course spans heights within ±2 mm and includes 26 steps, a stop and 6 more steps. W10 tracking limits still apply. The routes named holdout were used in W11 development.

| Metric | W10 | W11 |
|---|---:|---:|
| Courses passing both walking and tracking | 10/12 | 12/12 |
| holdout_0 peak yaw | 5.666° | 1.429° |
| holdout_2 absolute end offset | 13.275 mm | 7.957 mm |
| Four ridges, peak yaw | 4.998° | 2.826° |
| Double ridge, absolute end offset | 2.734 mm | 5.387 mm |
| Level 50+6 steps, absolute end offset | 2.636 mm | 5.269 mm |

Level travel reached 1.748 m. Offsets increased on level ground and the double ridge while remaining inside 10 mm. Across 12 courses the worst peak yaw was 4.175° and maximum final lateral error was 9.433 mm.

Without calibration, four 12-step trials with combined errors yielded a missed touchdown, a sole collision and two yaw failures. Simulated static fixture calibration passed 4/4. All eight trials on two difficult courses then completed walking and seven passed tracking. For each simulated unit we rounded its separate flat lap offset to the nearest mm and divided by 12 to estimate drift per step. Fresh runs passed **8/8**. The previous 11.447 mm miss fell to 2.115 mm and the worst final offset was 9.607 mm. Hardware use needs an external ruler or camera to measure the flat lap.

## Limits of the evidence

Of 281 records, 265 passed. The 16 failures comprise four W10 runs, four with the catch disabled, three cap comparisons, four uncalibrated laps and one ramp with static calibration alone. The suite separates recorded gyro noise, synthetic errors, terrain and force tests. It cannot establish recovery for arbitrary timing, repeated impacts, long thermal drift or all factors applied together. Actual sole noise and loaded drive curves still need physical measurements. Use the [CSV header](fixture.csv) for static measurements.

[Controller](balance.py) · [Errors](errors.py) · [Calibration](calibration.py) · [Scenarios](w11_scenarios.py) · [Checks](check_w11.py)
