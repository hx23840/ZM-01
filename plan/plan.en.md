# ZM-01 walking-first plan v3.1

> First deliver an unsupported biped that stands, walks and stops on flat feet. Wheel and aircraft extensions can slip independently without delaying walking.

## Change from v3.0

Remove the preference for wide layout B. Pause PC01, wheel drives, tray, extension power branches and flight integration. Preserve the studies and concept D. Add no extension ballast.

| Phase | Deliverable | Evidence to proceed |
| --- | --- | --- |
| G0 Mission | Walking criteria on SDS v0.2 page 2. | Define stance, transfer, clearance, landing, stop and faults. |
| G1 Feasibility | Replay Microduck and compare 3 spacings on independent W01. | Initial screen done. Check real axes and drives before choosing geometry. |
| G2 Design | Flat-foot assembly, inertias, drives, feedback and stopping. | Match simulation and interfaces. Resolve critical risks and review first article. |
| G3 Walking Alpha | Joint, leg, ballasted biped and upper body. | Run physical T02/T07 and document failures. |
| G4–G6 Validation | Walking EVT, DVT, PVT and kit replication. | Verify repeatability and production consistency. Test options separately. |

Current stage G1. W01’s 6 steps are simulated. Hardware design release, physical testing and production remain open.

---

# Two questions for the next cycle

> Can both 66 and 80 mm fit real joints? Which is more reliable under the same achievable actuator and feedback conditions?

## Proposed 6-hour work cycle

| Effort | Task | Evidence |
| --- | --- | --- |
| 2 h | Locate C018 output centers, lugs and brackets. Check knees and ankles. | Two scaled sections, minimum gaps, first collision and missing measurements. |
| 1 h | Check worst-case ESP32-S3 bus and feedback timing. | Compare 20 ms and 5 ms. Separate targets, IMU updates and servo response. |
| 2 h | Preserve W01. Start W02 with actual offsets, self-contact and inertias. | Retest standing and one step before matched sway. Bound unknowns and flag missing drawings. |
| 1 h | Review peak load, clipping time, low-torque failure and stops. | Decide continuation, revision or measurement. Preserve the 96 mm counterexample. |

## When a physical trial helps

If backlash, friction or output determines the design, propose a single-joint trial. State measurement range, fixture, limits, cost and stop criteria. Use available equipment when appropriate.

Hours budget a screening cycle. Stay at G1 if evidence is missing. Peter decides purchases and physical trials.

---

# From simulation to hardware

> Follow the Microduck feedback loop. Preserve the baseline, reproduce failures, measure the discrepancy and update the model.

| Step | Verification | If it fails |
| --- | --- | --- |
| 01 Baseline | Keep the reference policy separate. Record commands and parameters. | Restore dependencies, model and seeds before interpretation. |
| 02 Body | Stand, shift both ways and step. Add real inertia, contacts and drive errors. | Revise axes for collisions. Check sway, lift, feedback and drives on drag. |
| 03 Control | Start with attitude and contact feedback. Train PPO on the 3090 only if useful. | Compare landing, slip, clipping, falls and compute under shared disturbances. |
| 04 Leg | After review, test one joint and one loaded leg. | Measure backlash, delay, heat and cable clearance before duplicating. |
| 05 Biped | Run protected T02/T07 on a level surface. Replace ballast progressively. | Count loaded arrest as failure. Require evidence for unsupported walking. |

## Evidence handoff

Save revision, commands, state, foot loads, video, actuator data and failures. Align simulation and hardware by contact events before comparing trajectories.

---

# After stable walking

> Keep offline perception and conversation in the integrated product. Optional modules proceed independently of the walking release.

| Gate | Required evidence | Response to failure |
| --- | --- | --- |
| Walking EVT | Repeat stance, gait and stops on one revision. Log recovery and heat. | Trace faults to mechanics, controls or power and repeat affected tests. |
| Interaction | Add head, arms, camera, microphones and compute. Retest gait before T01/T05/T08. | Recheck movement after balance changes. Keep offline tasks independent of cloud. |
| DVT | Set cycle, material, tolerance and reliability goals. External builders repeat T09. | Revise geometry, calibration or instructions. Major changes return to EVT. |
| PVT | Pilot by region. Track yield, costs, rework, packaging and support. | Collect interest only until delivery readiness is known. |

## Two independent options

Keep wheel and aircraft research separate. Each requires mass, inertia, power and stability budgets. Retain the flat-foot build if either degrades gait. ESP-Drone remains a candidate with its own controller and human confirmation.

Peter’s X updates should identify the platform, simulation or hardware, commands and failures. Keep both languages aligned and distinguish Microduck from ZM-01 results.
