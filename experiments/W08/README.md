# ZM-01 · W08 | Landing and terrain tests

[简体中文](README.zh.md) · [Replay](index.html) · [Comparison table](results/summary.csv) · [Assembly STEP](cad/ZM01-W08.step) · [Reproduce](RUN.md)

**W08 crossed four 1 mm ridges, stopped after 26 steps, restarted and completed six more in MuJoCo.** It traveled 993.6 mm with 1.38 mm maximum stance slip. The controller uses two sole loads and a body gyro. It receives no ridge coordinates or heights. All measurements here come from simulation or CAD.

![Outcome by ridge height and position](media/positions.svg)

## The failure a step count misses

At 135 mm, an otherwise identical [control run](results/no_gyro_135.json) registered seven valid steps. During the seventh settling window, at least one foot carried 1 N or less for 460 of 500 ms. Roll slowed, but the left foot ended unloaded. With [added damping](results/ridge_135.json), this window took 120 ms and the lighter foot still carried 2.09 N at release. The trial continued to ten steps and stopped.

Every 5 ms, [robot.py](robot.py) adds a roll target to **both** ankles, including the lightly loaded one. The correction is the filtered roll rate times 0.05 s, clipped at ±0.04 rad. The existing load-weighted correction remains active in both runs. The historical filename prefix `no_gyro_` means only the added term is disabled. At the same gait, this change took the pass count from 2/7 to 7/7. It does not isolate all differences from W07.

The timing gates remain unchanged. Settling requires both soles above 1 N and filtered roll speed below 0.15 rad/s for four consecutive samples within 500 ms. A step needs 100 ms of clear swing, over 10 mm advancement and at most 3 mm stance displacement. A pass also requires valid alternation, no forbidden contact, no saturation and a supported stop with less than 1 mm horizontal drift and less than 5° tilt in the last second. The final rear edge of **each** foot must clear the far edge of the last ridge after actual contact with every ridge. Of the seven six-step checks, all stopped cleanly, but only the first fully cleared the ridge. This is why single-ridge comparisons use ten steps.

## Terrain envelope

| Trial | Result | Evidence |
|---|---|---|
| Level stop and restart | 50+6 steps, 1.753 m, peak tilt 2.48°, no saturation | [Trace](results/flat.json) |
| 1 mm high, 10 mm wide | 13/13 positions from 105 to 165 mm at 5 mm spacing, longest settling window 230 ms | [All cases](results/summary.csv) |
| Four 1 mm ridges | 26+6 steps, 0.994 m | [Route](results/route.json) |
| 1.5 mm, standard | 5/7 positions | [Example failure](results/medium_145.json) |
| 1.5 mm, short stride | 7/7 positions and 30+6 steps across four ridges, 0.980 m | [Route](results/route15_1.json) |
| 2 mm, standard | 1/7 positions, including falls among failures | [Failure](results/highx_125.json) |

The standard profile uses 900 ms transfer, 780 ms swing, 36 mm sway, 32 mm stride, 14 mm lift and 8° arms. W07's 38 mm stride covered 2.099 m in 50+6 steps. W08 trades distance for stability. The 1.5 mm short-stride profile uses 1000/780 ms, 38/28/14 mm, 8° arms and 0.075 s damping. Select it explicitly. There is no automatic terrain classification. A [different short-stride candidate](results/care_route.json) passed seven isolated ridges and fell after 12 valid steps on the route. Each route places ridges at 105, 295, 510 and 690 mm. The results describe deterministic test positions, with some used in tuning. They do not estimate reliability. At 135 mm, separate changes to [friction](results/mu0.5.json), [width](results/width16.json), [payload](results/extra100.json) and [delay jitter](results/seed7.json) passed individually.

## Waist joint

[Joint STEP](cad/joint.step) · [Chest](cad/chest_frame.step) · [Spacer](cad/waist.step) · [Pelvis](cad/pelvis.step) · [Geometry checks](results/waist.json) · [Load calculations](results/strength.json)

Four M2.5 × 28 screws remain at X ±18 mm. Moving Y from ±10 to ±16 mm restores the 32 mm roll lever. Bosses extend 2.5 mm into 3 mm deep Ø8 pockets in the spacer, keeping the upper surface at Z 70 mm and increasing nominal engagement from 4 to 6.5 mm. The Ø7.2 bosses have 0.4 mm radial clearance. Install the waist before the hip forks and roll cradles. After disconnecting leads and removing the front cover and its screws, the board envelope slides 60 mm forward with 1.5 mm extra per side in Y and Z. At 1.75 mm it hits the chest. [STEP reimport](results/reimport.json) returned 481 valid solids. The seven changed solids passed standing interference checks. Only their geometry was rechecked here.

[Strength model](strength.py) compares both bolt patterns under the same W08 loads. The upper assembly is 1.283 kg with its center 50.0 mm over the joint. The design screen assumes simultaneous ±1 g along each horizontal axis and ±3 g vertically, in all sign combinations. For four equally stiff screws, the axial demand per screw is bounded in this model by |Fz|/4 + |Mx|/(4b) + |My|/(4a), with half-spacings a and b. No preload credit is taken. Nominal axial demand drops from 34.73 to 28.78 N. Dividing by π × 2.5 mm × engagement gives a nominal thread shear estimate of 1.106 to 0.564 MPa. The 50 Hz inertial reconstruction gives 6.98 N on level ground and 7.60 N for the 135 mm crossing. Sampling can miss impact peaks. W08 mass is estimated at 2.769 kg using W07 sliced masses scaled by changed solid volumes.

**Physical strength remains open.** The outer ligament at the pocket is 1.92 mm. Nominal bores represent screw envelopes. Tap size, preload, pullout, layer splitting, fatigue and actual material properties are unmeasured. [Bench acceptance plan](BENCH.md) covers these risks. Keep this revision in engineering review.

[Software and documentation · Apache-2.0](LICENSES/Apache-2.0.txt) · [Hardware · CERN-OHL-W-2.0](LICENSES/CERN-OHL-W-2.0.txt) · [Notice](NOTICE)
