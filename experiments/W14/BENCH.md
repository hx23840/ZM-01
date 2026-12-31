# ZM-01 W14 · Servo bench qualification plan

[中文版](BENCH.zh.md) · [Simulation](README.md) · [Mounting and read-only diagnostics](../W13/INTERFACES.md)

**Status — procedure and offline tools ready, no hardware evidence.** Screen one unit per model first, characterize production spread separately, then feed the measured ceilings back to simulation. The bench must distinguish transient capacity, sustained performance and agreement with the simulated drive.

## 1　Samples and targets

| Axis | Sample | Rated reference at 12 V | Required test coverage | Reference |
|---|---|---:|---:|---|
| Right knee | [ST-3250-C001](https://ftservo.github.io/ftservo-wiki/products/models/st-3250-c001/main/) | 16 kgf·cm or 1.5691 N·m | 0–3 rad/s | [Right push, seed 607](results/R_knee_window.csv) |
| Right shoulder | [ST-3215-C018](https://ftservo.github.io/ftservo-wiki/en/products/models/st-3215-c018/main/) | 10 kgf·cm or 0.9807 N·m | 0–2 rad/s | [Left push, seed 83](results/R_shoulder_window.csv) |

- Commission the rig with a single unit of each type. For an initial lot comparison, use at least three individually identified units per model and three repeats per point. Report the weakest result. This is a proposed engineering screen with little statistical power.
- The [15-axis envelope](results/envelope.csv) takes independent maxima of peak torque, whole-run RMS and absolute speed across all cases. [Targets](results/targets.csv) include static force equivalents at 50 mm for range selection. The 5% headroom target is a working screening criterion informed by prior simulated unit spread. Use conservative measured capacity as the denominator.
- Cover both output torque signs throughout each speed bin, including both rotation directions, motoring and braking. Never substitute stall torque for continuous capacity. If the proposed load, exposure or fixture capacity exceeds verified limits, leave the cell untested and hold.

## 2　Fixture and instrumentation

| Part | Setup |
|---|---|
| Existing tools | Use the DC supply and scope to capture terminal voltage, differential shunt voltage, bus and synchronization trigger. Confirm transient output, handling of regenerated energy, grounding and probe ratings first. The X1C can make alignment mockups and cable clips. |
| Fixture | A rigid anchored plate carries a replaceable case mount with rear support and witness marks. Independently qualify load paths, hard stops and guarding. Keep unqualified printed parts off the load path. Verify M2 housing screws on legs, PA2 on arms, center retainers and plugs per W13. |
| Static reference | A calibrated bidirectional load cell, nominally ±100 N, with a measured 50 mm effective arm, spherical joint and stops. Independently support the test shaft to isolate side loads. Keep the force direction close to perpendicular to the arm. |
| Dynamic load | Align the servo, flexible coupling, calibrated bidirectional torque transducer, external encoder and controllable brake or load motor. Verify overload capacity and low-torque resolution. Provide bidirectional energy absorption and independent disabling. A static arm alone qualifies only the static screen. |
| Acquisition | Synchronize external torque, encoder, terminal voltage and supply current. Start with ≥2 kHz raw acquisition, verify bandwidth and anti-alias filtering, then resample to 1 kHz against a common trigger. Timestamp slow case temperature separately at a fixed location. Keep raw bus packets and timestamps. |

**Guarding and energy isolation.** Enclose the motion and pinch zones. Secure the fixture and operate externally. The hardware emergency stop must disable both axes. Isolate all sources and dissipate residual energy before access. Retain loads independently of powered holding. Install verified circuit protection, current limits, low-voltage, thermal and overspeed protection and mechanical stops. Exercise e-stop, power-loss and communication-loss behavior unloaded. Document model, instrument and fixture limits before applying loads. See [machine guarding](https://www.osha.gov/machine-guarding) and [energy control](https://www.osha.gov/control-hazardous-energy).

Both references use 12 V. Constrain this bench to the common 6–12 V range including ripple and regeneration. Start at a qualified low-risk condition and approach the intended operating point by stages. Allow supply headroom for transients and log actual terminal voltage. Keep separate records for different voltage ranges. Cover the intended robot supply range. Avoid stall sweeps and extended locked-shaft tests. Stop and preserve the record on protection trips, abnormal sound, slippage, loosening, communication loss or uncontrolled motion.

## 3　Test order

1. **Intake.** Record model, lot, unit, firmware, disc, ambient temperature, fixture ID, instrument IDs and calibration certificates. Complete copies of the [housing](../W13/inspection.csv) and [disc](../W13/disc_inspection.csv) forms. Inspect alignment, endplay, wiring and free travel with power isolated.
2. **Metrology.** Tare the assembled fixture. Apply at least five traceable reference points in each direction across the intended range, ascending and descending with three returns to zero. Record hysteresis, repeatability, drift and eccentricity. Static torque is (F − F₀) × r × sin θ with r in meters. Budget load-cell, arm, angle, temperature and sampling errors. Preserve expanded uncertainty, coverage factor and method. Dynamic output requires the independent shaft transducer. See [NPL torque calibration guidance](https://eprintspublications.npl.co.uk/4092/1/MGPG107.pdf).
3. **Bus, response and backlash.** Confirm one ID and fault state with a verified half-duplex adapter and [read-only diagnostics](../W13/sts_read.py). A separate interlocked bench controller performs motion. Measure delay from command end to sustained encoder response. Log queue delay and jitter separately. Approach the same target from both directions at matched preload and isolate fixture compliance. Repeat with representative 15-axis bus traffic. Packet round-trip time alone does not measure response.
4. **Speed and torque.** Start unloaded. Progress through 25%, 50%, 75% and 100% of demand after checking protection and remaining capacity. Use knee bins 0–1, 1–2 and 2–3 rad/s and the first two for the shoulder. Cover edges and interior points, both rotation directions and braking. Record the weakest supported level per torque sign. Where allowed test the additional load needed for 5% margin. Leave unverified ranges incomplete.
5. **Transient reproduction.** Push onset is t = 0. Each −200 to +1500 ms reference has 1,701 samples. Ease into the starting angle after validating zero, sign, range and speed. The servo tracks position while the load side supplies the validated reaction profile. Avoid commanding both ends as stiff position sources. The simulated delivered target already includes delay and offset. Do not stream the CSV to a servo or duplicate those errors. Command at the real control rate. Independently synchronize measurements. Increase from reduced load to the full profile in stages and repeat. Preserve phase error.
6. **Endurance.** Plan around maximum whole-run RMS, the intended longest duty cycle, starts, stops and actual cooling intervals. Increase duration in stages. At the planned duration require thermal stabilization as well as verified case and fixture limits. A proposed initial indicator is less than 1 °C rise in each of two consecutive five-minute windows. A 1.7 s replay cannot establish sustained capacity. Recheck backlash, loosening, drift and torque fade after cooling.
7. **Feedback.** Retain failures and raw traces. Follow [RUN](RUN.md) to screen the records and replay both cases with measured lower bounds as additional ceilings. Before hardware release update the delay, backlash, supply and temperature model and repeat the full suite.

## 4　Acceptance and boundaries

- Each [input file](bench_input.csv) represents one pair of individually identified servos. Link trace and calibration to raw evidence. Supply repeatable peak and sustained torque and their absolute expanded uncertainties in N·m. The [STS load register](https://ftservo.github.io/ftservo-wiki/reference/parameter/memory-sts/) reports drive duty. It cannot replace calibrated shaft torque.
- Let P be the smallest supported peak less its uncertainty over all bins and D the largest simulated demand. Require (P − D)/P ≥ 5% and the sustained lower bound strictly above the largest whole-run RMS. This independent-maxima screen is conservative. Reidentify the dynamics when worst delay exceeds 27 ms or bidirectional play exceeds 0.16°. These thresholds come from the simulation assumptions.
- MISSING indicates incomplete evidence, HOLD a failed prerequisite, UNCOVERED insufficient speed range, SHORTFALL inadequate conservative headroom, REMODEL a parameter mismatch, and REVIEW a candidate for engineering review. None releases hardware automatically.
- Use [waveform fields](measured_template.csv) from independent sensors on the reference clock. Use 0 or 1 for fault. Compare torque and angular tracking errors, peak timing, current, voltage and temperature. Mark waveform_ok as no for errors beyond the documented tracking and measurement budget. Investigate and retest without shifting time or discarding failures.

## 5　Additional demands after the revision

Use the original pair for the before/after comparison. Repeat the same procedure with the following five windows and the corresponding mount. The right knee's whole-suite peak of 1.476156 N·m, maximum run RMS of 0.459353 N·m and highest speed of 2.89502 rad/s occur in three different cases. The shoulder demands are 0.742347 N·m, 0.039173 N·m and 1.75976 rad/s. Keep the speed and endurance tests separate.

| Load file | Reason | Absolute peak in N·m | Time origin |
|---|---|---:|---|
| [terrain](results/terrain_load.csv) | Knee, overall peak on sawtooth terrain | 1.476156 | Peak at simulation tick 30986 ms |
| [early](results/early_load.csv) | Knee, lateral peak and greatest run RMS | 1.334577 | Push onset |
| [knee](results/knee_load.csv) | Knee, minimum lateral margin | 1.307977 | Push onset |
| [shoulder](results/shoulder_load.csv) | Shoulder, overall peak and minimum margin | 0.742347 | Push onset |
| [hip](results/hip_load.csv) | Right hip pitch, load transfer diagnostic | 1.516412 | Push onset |

After deducting measurement uncertainty the minimum peak capacities are 1.476156 / 0.95 and 0.742347 / 0.95 N·m. Rounded upward to four decimals these are 1.5539 and 0.7815 N·m. Use unrounded thresholds for decisions. The hip is a diagnostic waveform only, outside the two-servo evidence template.
