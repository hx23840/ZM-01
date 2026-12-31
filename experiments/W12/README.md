# ZM-01 · Day 5 | Why did step 10 slip after the ankle revision?

[中文](README.zh.md) · [8-second replay](contact.mp4) · [Assembly STEP](cad/ZM01-W12.step) · [Three-way comparison](results/limited/comparison.csv) · [Run and inspect](RUN.md)

**Keep C as the walking simulation candidate.** The ankle pitch mounting faces grew from 2 to 3 mm. The fore-aft yaw correction limit per foot fell from 2.6 to 2.0 mm. On level ground the model took 50 steps, stopped, then took six more, covering 1.748 m. Right knee torque headroom is small. Plan v3.1 still requires physical interface and actuator data before first-article review.

![Left support motion on step 10 under the two correction limits](contact.png)

## Where the load goes

We evaluated the W07 screw bearing model with simultaneous joint force and torque every millisecond. In seven initial traces the right knee saw the highest torque under a backward 5 N pulse. The left ankle pitch mount had the highest estimated bearing stress. The wall thickness and joint forces differ.

Each shin cradle gained an integral 30 × 9 × 1 mm pad. Four M2 screws grew from 5 to 6 mm, keeping 3 mm nominal protrusion. Estimated mass rose from 2768.650 to 2769.075 g. We integrated the inertia of the six changed solids and updated both shank links. The STEP file reimported with 481 valid solids. At home, the changed solids had no detected overlap above 0.001 mm³. The 30 clearance holes match the nominal screw axes. Actual hole location, effective thread depth and printed strength remain open.

Under the same push, estimated left ankle load per screw fell from 123.36 to 120.20 N. Nominal bearing dropped from **30.84 to 20.03 MPa**. Applying the old load to the new projected area gives 20.56 MPa. The small remaining difference comes from rerunning the dynamics. Across eight detailed C traces the highest estimate moved to the left ankle roll mount at 28.68 MPa. Material allowables remain unknown.

[Revision](results/revision.json) · [Interfaces](results/revised/mounts.csv) · [Baseline loads](results/loads.csv) · [Candidate loads](results/limited/loads.csv)

## Following the error back one step

With unchanged control and terrain, the revised mass properties gave 3.104 mm of left support movement while the right foot swung on step 10 of holdout_1, a continuous ±2 mm course. This exceeded 3 mm. Neither a fast catch nor torque clipping occurred. The previous step had reached the −2.6 mm yaw correction bound.

| Same course | A · Day 4 | B · Mechanical revision | C · Revised limit on B |
|---|---:|---:|---:|
| Step 10 support motion | 0.365 mm | 3.104 mm | 0.920 mm |
| Course maximum | 1.409 mm | 3.104 mm | 1.433 mm |
| Valid steps | 32/32 | 31/32 | 32/32 |
| End offset | −5.801 mm | −7.989 mm | −8.103 mm |

B and C matched at the end of step 8. C limited correction to −2.0 mm on step 9. Step 10 passed. A 1.5 mm limit also passed the single course. We took the smaller change into regression. The test supports limiting correction on this course. Contact timing is sensitive to small changes, so the extra 0.425 g alone cannot explain the failure.

[2.6 mm](results/revised/steps_2.6.csv) · [2.0 mm](results/revised/steps_2.0.csv) · [1.5 mm](results/revised/steps_1.5.csv) · [5 ms support data](results/limited/contact.csv)

## Regression under unchanged criteria

| Cases | A | B | C |
|---|---:|---:|---:|
| Level and two ridge courses | 3/3 | 3/3 | 3/3 |
| Continuous uneven surfaces | 12/12 | 11/12 | 12/12 |
| Nominal 5 N × 80 ms pulses | 28/28 | 28/28 | 28/28 |
| Side pushes with sensor and drive variation | 48/48 | 48/48 | 48/48 |
| Terrain with existing W11 calibration | 8/8 | 8/8 | 8/8 |
| Separate historical 8.5 mm leg relief comparison | 0/1 | 1/1 | 1/1 |

Across 12 continuous courses the largest final lateral error fell from 9.433 to 8.775 mm between A and C. Peak yaw increased from 4.175° to 4.607°, within 5°. Push cases score recovery. The historical comparison uses a special setting. Standard fast relief remains 7.5 mm. These 100 selected W11 records include tuning data. They cannot establish physical reliability.

## What blocks hardware release

- **Right knee.** The backward pulse demanded 1.56450 N·m with 0.00456 N·m remaining. Scaling only that drive's rated and stall torque down 0.2% passed. At 0.3% loss all six steps completed but 1 ms of clipping failed the unchanged gate. At 10% loss slip reached 3.515 mm with five valid steps. [Eight settings](results/limited/knee.csv) · [Axis maxima across 100 cases](results/envelope.csv)
- **Cables.** The 19 branches were screened over 35,393 poses in eight C traces. Four 4 mm perpendicular exits raised modeled ankle gaps from 0.143 to 0.550 mm and hip gaps from 0.202 to 0.550 mm within original length budgets. The new global minimum is approximately 0.299 mm between supply and inner spine. Terminal exclusions affect these numbers. Real bends, slack and wear remain open. [Original](results/limited/harness.csv) · [Four changes](results/limited/guided.csv)
- **Joint review.** Check actual ST-3250-C001 dimensions, backlash and loaded response around the right knee demand. Review the left ankle bearing surfaces and moving harness next. Actuator selection, printing and leg assembly remain open. [Inspection sheet](results/revised/inspection.csv) · [Licensing](NOTICE)
