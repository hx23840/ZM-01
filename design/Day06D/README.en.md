# ZM-01 · Day 6D · Right knee and ankle pitch torque reserve

[简体中文](README.md) · [Scope](scope.md) · [Controller and failed trials](METHOD.md) · [Paired cases](matched.csv) · [All axes](all-axes.csv) · [Checks](verification.csv) · [Reproduction](RUN.md)

**Use Day 6D as the next 66 mm walking simulation reference.** Both deficits cleared the internal 5% screen. The knee has only 0.06145 percentage points above it, equivalent to 0.000964 N·m at this operating point. Physical capability remains unmeasured. G1 stays open.

| Minimum across the suite | Day 6C | Day 6D | New time | Speed rad/s | Torque N·m |
|---|---:|---:|---:|---:|---:|
| [Right knee, 5 N rearward push](knee.csv) | 4.9934% | **5.0615%** | 5,847 ms | +0.037684 | −1.489647 |
| [Right ankle pitch, ±2 mm saw profile](ankle.csv) | 4.2856% | **6.5592%** | 27,081 ms | −0.203561 | +1.466146 |

At each millisecond, reserve is one minus absolute torque divided by that instant’s directional cap. Both extrema had a cap of 1.569064 N·m and a screening ceiling of 1.4906108 N·m. Actuator model, derating, scenarios and thresholds stayed fixed. The new ankle minimum moved 5 ms earlier. Looking only at the original time would have overstated reserve at 7.73%.

![Two matched events](loads.png)

## Changes and tradeoffs

- During rearward recovery, reduce support-knee trim from 3 to 1.5 mrad. A trial at 4.5 mrad reduced right knee reserve to 4.6898%. The selected change kept recovery at 725 ms while support slip increased from 1.723 to 1.885 mm in this case.
- During weight transfer with concentrated support and filtered pitch rate above 0.50 rad/s, reduce positive ankle feedback by up to 1.5 mrad. Apply both rules symmetrically. Left ankle pitch minimum fell from 6.8083% to 6.3427%. Its worst full-run RMS rose from 0.242403 to 0.243182 N·m. The bench table reflects this cost.
- Two rearward pushes and three terrain trials activated the changes. The remaining 119 runs had identical outcome fields. This is the same regression set. Independent blind trials and the ten separate derating runs were outside scope.

## Handoff

1. **Walking.** One frozen policy completed 124 runs and 1,372 steps including a separate 50+6, over 2,966,615 physics ticks. All 1,860 joint-case minima reached 5%. A [second calculation](streams.csv) checked 29,666,150 leg samples. No collision, invalid command or torque clipping. Maximum tilt 9.239°, slip 2.519 mm, recovery 1,410 ms. Minimum hip roll reserve was 5.3754% right and 5.9081% left. [Step four in case 809](step4.csv) still reaches exactly 100 ms of qualified swing.
2. **Mechanics.** Minimum sampled gap bound across 16 shoe pairs was 3.340 mm in test_stress_390_3_R_1367. [Separate T02](T02.csv) passed a 30 s stand, six steps and stop. All 43,300 samples matched 6B, retaining the 327 proxy-pair and ten harness checks. The 3.749 mm [linear interpolation bound](continuous.csv) applies to T02 only. Assembly tolerances and flex remain unmeasured.
3. **Actuation.** [Forty synchronized events](profiles.csv) map to 31 traces. Prioritize right knee event 31 and right ankle event 35. These events alone require uncertainty-adjusted directional capability of at least 1.5680491 and 1.5433120 N·m, rounded up. The [100-cell union](coverage.csv) retains stricter historical requirements of approximately 1.5691724 and 1.5808630 N·m respectively and raises sustained demand in 12 left ankle cells. Use unrounded table values. Keep extrema at their own timestamps. Follow the [bench plan](../Day06B/BENCH.md) for directional capability, loaded response, supply, backlash and heating. Measure gyro and foot noise separately. Reopen affected cases for changed inputs or measured shortfalls. Stop tuning here. No hardware freeze, purchase, printing, energization or publication is authorized by this review.
