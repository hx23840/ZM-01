# Day 6C · 开工约定 / Preregistered design review

| 五项 / Field | 范围 / Scope |
|---|---|
| 依据 / Basis | [SDS v0.2 T02 Q02 Q03](../SDS/ZM-01-SDS.md)、[计划 v3.1 G1](../../plan/plan.md)、[W15 矩阵](../W15-handoff/matrix.csv)、[Day 6B 逐例失败](../Day06B/exceptions.csv)及[低余量](../Day06B/midpoint-low.csv)。只重开失败项。 / Reopen the three walking regressions and low actuator reserve. |
| 输入 / Inputs | Day 6B midpoint，66 mm 髋距，56 mm 鞋，脚位及横移各 +1.625 mm，W12 2.769075 kg 估计，W15 腿 C001 上体 C018（有别于 SDS 腿 C018），原 124 组含噪声、降额与延迟参数。5 ms 控制、1 ms 物理。 / Frozen midpoint geometry, mass, model and original per-case settings. Nominal simulated hardware. |
| 验收 / Gates | 124 组全部原 pass，无碰撞、限幅、无效指令，鞋件 16 对每毫秒下界 ≥3 mm，另验 T02 六步和 50+6。两组 83 号终点横偏绝对值 ≤10 mm，终点航向 ≤1°、峰值 ≤5°。809 号第四步承重 >5 N、摆脚 <0.5 N 且高 >3 mm 连续 ≥100 ms，位移 >10 mm、滑移 ≤3 mm。右髋横滚全组逐毫秒最差 (1−绝对扭矩/同刻方向上限) ≥5%，双髋一起查。其余轴不引入新增低于 5% 组合，单列原膝与踝余量。3 mm、5% 仅内部筛查。 / Require every original gate plus sampled 3 mm shoe clearance, no clipping or collisions, both hip rolls ≥5% at the instantaneous directional cap. No new sub-5% cases elsewhere. Keep pre-existing knee and ankle issues visible. |
| 输出 / Outputs | 原因、失败、同条件对照、1 ms 同步波形、余量与工况表、可复现命令。 / Failures, matched comparisons, synchronized traces and reproducible runs. |
| 接收方 / Consumer | 控制、结构、台架。只评新控制器，更新负载与量测边界。实测后再核对，不批准采购、制造、上电或发布。 / Controls, mechanics and bench planning only. No hardware or publication release. |

先查漂移标定传递、早期追步净空与晚期受推时的髋部瞬态。限制在标定权重 0–1、早期抬脚增量 ≤1.5 mm、晚期髋部修正 ≤0.01 rad。使用相位、陀螺及足底反馈，禁按场景、种子、仿真真值切换。小组定位后，固定一个控制器全跑。仅在失败或漏项时重开，满足即停。 / Screen drift weighting [0,1], ≤1.5 mm extra early lift and ≤0.01 rad late hip correction using gait phase, gyro and foot feedback only. No scenario labels, seeds or simulator truth. Freeze for full replay. Reopen only for failures or missing evidence.

平地标定按 0.5 倍传递已修正两组横偏，但新增右膝 4.833% 低余量。向原值折中取 0.75，同时检查全部八个有标定值的案例。抬脚与髋部修正分别通过早、晚侧推筛查，早期恢复期间屏蔽晚段动作。 / Half-weight fixed both offsets but introduced 4.833% knee reserve. Test the midpoint weight 0.75 across all eight calibrated runs. Keep the screened early and late responses mutually exclusive.

## 回填 / Closeout

[124/124 步行与逐例约束](matched.csv)，[右髋最低 5.375%，左髋 5.908%](hips.csv)，[T02 通过](T02.csv)，[无新增低余量](below5.csv)。仅进入下一轮仿真基线评审。实物保持 G1。 / All 124 walking cases passed with 5.375% right and 5.908% left minimum hip roll reserve. T02 passed. No new sub-5% pairs. Simulation reference only. Hardware remains at G1.

[中文结论](README.md) · [English review](README.en.md) · [验收记录 / Ledger](verification.csv) · [复现 / Commands](RUN.md)
