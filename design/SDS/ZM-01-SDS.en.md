# ZM-01 System Design Specification

> SDS v0.2 · The first prototype must stand, take steps and stop unsupported on flat feet. Wheels, contact switching and aircraft deployment are outside this acceptance gate.

![Concept D · Heel wheels deferred](figures/concept-D.png)

## First demonstration

On a bounded level surface, stand for 30 seconds, take 6 alternating steps and settle on both feet. Log contact loads, clearance, orientation and travel.

Use a rigid upper-body mass first. Repeat with the intended onboard hardware and moving upper body.

## Priorities

Keep concept D, the printed structure and ESP32-S3. Let gait requirements drive the legs, hips, soles and battery placement.

## Requirements by priority

| Priority | Existing IDs | When to evaluate |
| --- | --- | --- |
| Core | P03 walking, P08 faults and P10 reproducibility. | First gate. Flat feet, no backpack. Voice, wheel drive and flight are optional here. |
| Interaction | P01/P02 sensing, P06 integrated demo and P09 cloud consent. | Develop in parallel. Integrate after walking. Search for the PCB on foot. |
| Optional | P04/P05 wheels and P07 independent aircraft. | Keep earlier studies. Review each separately and repeat walking tests with each addition. |

This issue supersedes the v0.1 priorities. W01 is a study model. Hardware capacity, actuators, geometry and final gait remain open.

---

# Walking acceptance

> Distinguish stepping in place, sliding and forward travel. A step needs contact, clearance and a new landing position.

| Phase | W01 simulation screen | Additional hardware checks |
| --- | --- | --- |
| Stand | Nominal hold 30 s. After the first 0.2 s, each foot exceeds 1 N normal force and tilt stays below 5°. | No support from hands or harness. Calibrate foot load and IMU zero. Log initial contact. |
| Transfer | Stance normal force above 5 N and swing force below 0.5 N. | Rule out sensor drift, external support and swapped sides. |
| Swing | Maintain those forces and more than 3 mm clearance at the lowest sole corner for at least 0.10 s. | Use calibrated side video for toe and heel. Mark unresolved measurements unknown. |
| Land | Swing foot advances more than 10 mm. Stance foot center drifts at most 3 mm horizontally in the swing window. | Use floor references to check placement, slip and fall-arrest load. |
| Stop | 6 alternating steps. Both final loads above 1 N. Base drift along each horizontal axis below 1 mm over the final 1 s. | Check stopping, holding, heating and reset. Propose 3 consecutive hardware repeats. |

## Failure criteria

Also require peak tilt below 10° and no commands outside the joint limits. Abort and log a failure if tilt exceeds 30° or base height falls below 160 mm. Any missed step breaks the sequence.

These screening thresholds await hardware calibration. Report time at actuator limits separately. Simulation cannot release hardware.

---

# Learning from Microduck

> The pinned Microduck RL checkout and v12 walking policy ran locally. Reuse the simulation-to-hardware workflow while keeping geometry, calibration and policies robot-specific.

| Stage | Reference method | ZM-01 application |
| --- | --- | --- |
| Body | Separate appearance, contacts, inertia and actuators. | Screen flat feet and simple inertias, then rebuild with actual axes, brackets and battery. |
| Actuation | Use BAM as a reference for response, delays and backlash. | Measure the intended drives. W01 has ideal position servos with torque clipping only. |
| Policy | The upstream manifest specifies 61 observations, 14 actions and 50 Hz. | W01 has 10 leg axes. Begin with inverse kinematics. Define new observations, actions, offsets and limits. |
| Training | Study mjlab, PPO, randomization, ONNX export and CPU replay. | Decide after calibration whether to train on the 3090. Compare against feedback control on identical tasks and benchmark onboard. |
| Transfer | Align a simulated action with measured behavior. | Compare angles, timing, loads and pose. Update and rerun the model. Retain failure cases. |

## Independent reference run

Five delay seeds, 1 s idle, 5 s forward and 2 s idle. The 0.30 m/s command yielded mean travel of 0.6563 m and mean speed of 0.1313 m/s. All five arrays match the archive. These figures describe Microduck alone.

[Pinned training repository](https://github.com/pollen-robotics/microduck_rl/tree/5cb94acc14fdaeca0e0e2b20e076b18761db0aaf) · [Policy release](https://huggingface.co/pollen-robotics/microduck-policies/tree/v12) · [Hardware platform](https://pollen-robotics.com/blog/introducing-microduck/)

---

# Flat-foot mechanical baseline

> Remove the wheel packaging constraint on pelvis width. Compare 66, 80 and 96 mm center spacing with identical 112 × 56 mm flat feet.

## W01 floating-base model

X forward, Y left, Z up. Each leg uses hip roll, hip pitch, knee pitch, ankle pitch and ankle roll, in that order. Both links are 100 mm. Ankle height is 64 mm and initial vertical hip-to-ankle distance is 180 mm.

Each hip and ankle pair shares a pivot here. Ankle order differs from the original sketch. Actual offsets, links, lugs, wiring and self-collision remain open. The rigid upper body includes the head and arm allowance.

| Item | Mass allocation | Implication |
| --- | --- | --- |
| Prior input | 2,068 g including wheel drives 20, lifts 90, old shoes 200, tray 100 and aircraft 40 g. | Remove 450 g to leave 1,618 g. Retire the old balance, runtime and price assumptions. |
| Flat feet | Assume 60 g each. Add back 120 g for a study mass of 1,738 g. | Comparison only. Re-estimate shells, fittings and bearings. |
| Model split | Upper body 898 g. Each leg 155 + 140 + 65 + 60 = 420 g. | Provisional distribution. Replace with CAD and measurements. |

## Mechanical review

Retain concept D head, shoulders, chest and limbs. Omit exposed heel wheels. Check servo shafts, knee plates, ankle support and sole contact. Revisit the K1 interference warning with true 3D geometry.

---

# W01 gait comparison

> Equal soles, mass, timing and actuator limits. Nominal lateral sway is 65% of spacing. The 96 mm case moved forward but missed every clearance criterion.

![Nominal runs · Horizontal axis is simulation time](../../experiments/W01/clearance.en.svg)

| Spacing / sway | Valid steps / base travel | Peak tilt / time at torque limit |
| --- | --- | --- |
| 66 / 42.9 mm | 6/6 · 129.98 mm | 0.972° · 278 ms |
| 80 / 52.0 mm | 6/6 · 130.27 mm | 1.057° · 343 ms |
| 96 / 62.4 mm | 0/6 · 133.22 mm | 3.802° · 3,752 ms |

## A counterexample changes the decision

At 43 mm fixed sway all three achieve 6 steps. Clipping totals 280, 275 and 1,789 ms respectively. Tune stance and sway together. Study 66 and 80 mm first and retain 96 mm as a control.

At 0.70 N·m, the 80 and 96 mm cases abort. The 66 mm case completes the sequence but clips for 3,331 ms. At the original limit, changing setpoint updates from 50 to 200 Hz removes clipping for 66 and 80 mm.

Variants use a 1 s pre-hold. Clipping counts time with any axis at the limit. These tests omit actual actuator dynamics, self-collision and body feedback.

---

# Walking control and faults

> W01 uses joint servos and a prescribed sequence. Add body feedback, contact events and calibrated delays next. Do not send study angles to hardware.

## Motion states

Self-test → stand → shift → confirm support → swing → verify landing → alternate or settle. Block new lifts on unknown support. A stop during walking must respect the support phase. Recheck state before resuming.

| Interface | Role | Checks |
| --- | --- | --- |
| I01 | Host sends walk and stop requests to ESP32-S3. Log session, sequence, expiry, checks and acknowledgment. | No new gait after replay, loss of link, reset or stale commands. |
| I02 | 10 candidate C018 leg drives on proposed UART1. Log position, speed, current, heat and clipping. | Measure shaft geometry, loaded speed, latency, sustained torque, thermal derating and backlash. |
| I04 | Proposed SPI IMU and foot contact feedback with time and validity. | Compare 50 Hz and 200 Hz setpoints. Time the attitude loop separately and budget worst-case bus traffic. |
| I06 | Protected battery, separate logic and servo rails, monitoring and independent stop. | Test sag, transients, resets and loss of support with protection. Re-estimate runtime. |

## Authority and deferred links

ESP32-S3 retains final motion authority. Host, voice models and cloud cannot directly drive joints. I03 upper body and I08 media follow later. I05 wheels and I07 tray are absent here.

Boundary sensing, recovery steps and independent stop remain untested. Use a controlled level area for future protected tests, away from desk edges.

---

# Requirements and verification

> Keep existing IDs. Validate walking first, then repeat with onboard interaction. Options do not block flat-foot development. All hardware results remain untested.

| Test / need | Verification | Evidence |
| --- | --- | --- |
| T02 · P03 | Use page 2 for stance, 6 steps and stop. Score simulation separately from hardware. | Foot loads and heights, placement, slip, pose, torque and video. |
| T07 · P08 | Test link loss, contact errors, unknown boundaries, heat and resets. No automatic resumption. | Fault inputs, transitions, stopping distance, recovery and approval. |
| T09 · P10 | Repeat W01 independently. External builds follow before kits. | Versions, commands, inputs, discrepancies and build notes. |
| T01 · P01/P02 | Later, run 10 offline voice and vision tasks. At least 8 correct, zero unauthorized moves. | Transcripts, decisions, latency and failures. |
| T05 · P06 | On one battery-powered unit, repeat listen, walk, stop, observe and answer 3 times. | No host. Continuous video and synchronized logs. |
| T08 · P09 | Cloud off by default and revocable. Check offline fallback. | Consent and traffic audit. |
| T03 · P04 | Optional switching. Test 5 loaded cycles separately. | Lock, contact and travel logs. |
| T04 · P05 | Optional rolling, steering and braking review. | Speed, path and stopping distance. |
| T06 · P07 | Optional independent flight. Check dummy and approval first. | Separate tray, aircraft and video logs. |

W01 has run. T02 still needs real axes and physical steps. T07 and T09 need complete fault and external build evidence.

---

# Decisions for the next review

> Close the gap between the model and real mechanics first. Keep 66 and 80 mm until packaging and actuator data discriminate between them.

| Question | Next evidence | Decision rule |
| --- | --- | --- |
| Q01 Task | Fix floor, start, duration, valid step and stop criteria. | Repeat all candidates after a task change. |
| Q02 Fit | C018 pivot, lugs, ankle plates, inner gap and knee sweep. | Eliminate fit, service or swing conflicts. Then compare mass and access. |
| Q03 Drive | Torque-speed curves, voltage, heat, backlash, delay and errors. | Shorten stride, reduce mass or change drives if sustained limits fail. |
| Q04 Control | Foot and IMU feedback, closed-loop transfer and recovery. | Compare shared commands and perturbations. Resolve failures before speed. |
| Q05 Upper body | Actual head, arm, compute and battery mass and placement. | Replace ballast in stages. Repeat T02/T07. |
| Q06 Options | Retain wheel, ESP-Drone and tray studies separately. | Review after walking. They do not fix the first shoe, pelvis or power design. |

## Reproduction and release

The package includes W01 models, scripts, logs and comparison video. Microduck is an independent reference. Its meshes and weights are excluded. Code and docs use Apache-2.0, hardware CERN-OHL-W-2.0.

No physical walking, GPU training, purchases, printing or board fabrication in this study.
