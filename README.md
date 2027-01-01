# ZM-01 · Open desktop humanoid

I'm building a desktop robot with AI, starting with the part that touches the ground. My goal is a robot that can take steps, roll across a workbench and launch a small, independent drone. I want to share the drawings, tests and failed prints along the way.

## Day 6 · The shoes came within a millimeter

[Day 6 engineering log](design/Day06.md) · [Video](design/Day06D/Walk.mp4) · [中文评审](design/Day06D/README.md) · [Matched runs](design/Day06D/matched.csv) · [Replay archives](https://github.com/hx23840/ZM-01/releases/tag/day6)

Moving the feet apart alone cost 34 walking tests. Coordinating foot placement and weight transfer, then correcting recovery and joint feedback, brought all 124 simulations back within the walking limits. The right knee clears our 5% torque reserve screen by just 0.0615 percentage points. Hardware validation is pending.

## Day 5 · What a 1 ms gap revealed

[Review](experiments/W15/README.md) · [中文评审](experiments/W15/README.zh.md) · [Video](experiments/W15/Day05.mp4) · [Reproduce](experiments/W15/RUN.md)

All 100 main MuJoCo runs passed. Across 69 lateral pushes the worst right hip pitch reserve rose from 2.70% to 13.84%. One of 16 new trials left only 4.61% at the knee. Hardware validation is pending.

[W12 ankle CAD](experiments/W12/README.md) · [W13 actuator interfaces](experiments/W13/INTERFACES.md) · [W14 lateral control](experiments/W14/README.md)

## Day 4 · W11 push recovery, heading control and calibration

[English report](experiments/W11/README.md) · [中文报告](experiments/W11/README.zh.md) · [Trials](experiments/W11/results/summary.csv) · [Reproduce](experiments/W11/RUN.md)

In MuJoCo, ZM-01 recovered in all 28 nominal 5 N tests and met tracking limits on 12 continuous courses. The report includes failed controls, measured gyro noise from another device and simulated servo variation. Hardware testing is pending.

## Day 4 · W10 steering, mirrored pushes and continuous ramps

[English report](experiments/W10/README.md) · [中文报告](experiments/W10/README.zh.md) · [127 trials](experiments/W10/results/summary.csv) · [Mirror pairs](experiments/W10/results/mirror.csv) · [Reproduce](experiments/W10/RUN.md)

In MuJoCo, double-ridge drift fell from 46.33 to 2.73 mm. Both sides recovered in 16 mirrored 3 N lateral push pairs. All 12 continuous courses were walked, with two tracking failures. The 5 N outward pushes failed. Hardware validation is pending.

## Day 4 · W09 adaptive walking and push recovery

[English report](experiments/W09/README.md) · [中文报告](experiments/W09/README.zh.md) · [97 trials](experiments/W09/results/summary.csv) · [Reproduce](experiments/W09/RUN.md)

W09 crossed 2 mm ridges at 13 positions in MuJoCo and switched stride using only sole loads and a gyro. It recovered in all 24 flat-ground 1–2 N pulse trials. A rightward 3 N push in right swing still failed. Physical validation is pending.

![W09 results](experiments/W09/overview.svg)

## Day 4 · W08 walking in MuJoCo

[English report](experiments/W08/README.md) · [中文报告](experiments/W08/README.zh.md) · [Assembly STEP](experiments/W08/cad/ZM01-W08.step) · [Test results](experiments/W08/results/summary.csv) · [Reproduction](experiments/W08/RUN.md)

W08 walked 50 steps, stopped, then took six more on level ground. It also crossed four 1 mm ridges, stopped and restarted. A separate short-stride profile crossed four 1.5 mm ridges. The 2 mm tests still include falls. The revised waist needs physical validation.

![W08 ridge trials](experiments/W08/media/positions.svg)

## Earlier bench study

**Day 2 · D03 Rev A** is a single guided wheel-foot bench rig. Its motor drives the rear wheel. A hand screw changes the contact surface. The assembly is unprinted and untested in hardware. Walking, powered mode switching, autonomous balance and flight are future work.

[中文装配说明](docs/assembly-zh.md) · [Assembly notes](docs/assembly.md) · [Parts list](hardware/BOM.csv) · [Test log](docs/checks.txt)

![Exploded drawing with the two contact states](hardware/exploded.png)

## Start on the bench

1. Print the [fit coupon](hardware/print/00_coupon.stl) first. Check the actual 625 bearings and 3 mm D shaft. The three pairs of holes are ordered from tight to loose starting at the corner mark.
2. Inspect the [standing](hardware/standing.step) and [rolling](hardware/rolling.step) assemblies in Fusion. Both use the same deck coordinate system. Screw heads, springs, ties and motor are simplified envelopes. The spring envelopes appear as teal tubes.
3. Check the [rigid parts plate](hardware/rigid-plate.stl) in a slicer. It contains 14 separate solids. Print the [elastic tire](hardware/print/06_tread.stl) separately. [Individual parts](hardware/print/) and [STEP solids](hardware/step/) are also available.
4. Constrain roll and pitch with an external guide before testing. The two wheels lie on one line. The single foot cannot balance on them unaided. Start unpowered. Record the [measurements](docs/measurements.csv).

## Two separate experiments

| Study | Method | What I learned |
|---|---|---|
| [D01 steering](steering/) | Two feet in a free-base MuJoCo model, identical wheel commands and fixed inertia | Changing all four contacts from cylinders to spheres changed simulated heading from 1.33° to 24.92°. A spherical contact still rotates around an axle. |
| [D03 translation](sim/D03.xml) | One guided foot, 0.70 kg assumed total mass, ideal actuators | About 129.44 mm forward during one run. Both wheel and pad clearance exceed 2 mm during their respective steady phases. |

![Steering contact sensitivity](steering/turn.png)

These results describe different geometries. The 80 mm deck is wider than the original 66 mm track. Mounting two Rev A feet requires a wider fixture or narrower decks. The steering results cannot validate the new foot.

## Reproduce

Use Python 3.12 from a clean checkout. The scripts write generated files inside their respective folders. The two environments can be separate.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python steering/compare.py
.venv/bin/python sim/run.py

python3 -m venv .venv-cad
.venv-cad/bin/python -m pip install -r requirements-cad.txt
.venv-cad/bin/python hardware/design.py
.venv-cad/bin/python tests/plate.py
.venv-cad/bin/python tests/clearance.py
.venv-cad/bin/python tests/illustrate.py
```

The CAD generator overwrites STEP and STL files. Keep local changes in source control. The drawing script accepts a bold TrueType path in FONT. Share issues with the revision, print settings, measured fits and a photo if possible.

## Licenses

[Apache-2.0](LICENSE) for software, documentation and experimental data. [CERN-OHL-W-2.0](hardware/LICENSE) for the open hardware design. Read the [hardware notice](hardware/NOTICE) for scope and source location.
