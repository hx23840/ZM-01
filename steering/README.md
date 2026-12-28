# ZM-01 • Steering test 01

In MuJoCo, how much does wheel contact geometry affect final heading? This is a simplified free-base simulation, with one passive front swivel caster and one rear driven wheel per foot. No hardware measurements. A spherical collision shape still rotates about the wheel axle. It does not model a ball caster.

## Reproduce

Tested with Python 3.12, mujoco 3.17.0, numpy 2.5.5. Run `python compare.py` here to regenerate results.csv and eight motion traces. The optional chart uses Pillow 13 and macOS Arial. On other systems set BOLD and REGULAR to local TrueType font filenames, then run `python chart.py`.

## Inputs and outputs

The left and right rear wheel speed targets peak at 90 and 110 mm/s at the tread. Both follow the same ramp between 1.70 and 3.95 s, with an equivalent full-speed duration of 1.50 s. Track width is 66 mm. Ideal differential-drive heading change assuming pure rolling and exact tracking is (110 - 90) × 1.50 / 66 radians, or 26.04°. That is a reference calculation. The controller does not command a heading.

Final yaw is the last yaw_deg sample at 8.00 s. Prefix fixed_ restores all body masses, inertia tensors and inertial frames to the cylindrical baseline before simulation. Prefix auto_ uses geometry-derived inertia. The four suffixes turn, rear, front and both mean no spherical wheels, rear pair only, front pair only and all four. The graphic uses the fixed_ runs. The source model is based on the ZM-01 D01 study. No walking or flight control is evaluated here.

This experiment shows sensitivity to assumed contact shapes. It cannot identify the best tire shape or establish actual turning performance. To compare with hardware, record actual wheel speeds, caster swivel and chassis heading during the same drive sequence.
