# Day 6D · 开工约定 / Preregistered review

| 项目 / Field | 约定 / Scope |
|---|---|
| 依据 / Basis | [SDS v0.2 Q03、Q02、T02](../SDS/ZM-01-SDS.md)、[研发计划 v3.1 G1](../../plan/plan.md)、[W15 验证矩阵](../W15-handoff/matrix.csv)、[6C 两项失败](../Day06C/below5.csv)。只重开剩余的驱动余量缺口。 / Reopen the two remaining simulated drive margin failures. |
| 输入 / Inputs | Day 6C，髋距 66 mm，脚宽 56 mm，1.625 mm 补偿，W12 估算质量 2.769075 kg，原 124 例，5 ms 控制、1 ms 物理，标称 25 ms 延迟及逐例误差。保留 W15 C001 腿与 C018 上体，SDS 早期 C018 腿假设不混用。 / Preserve 6C model, geometry, actuator parameters, nominal 25 ms delay and per-case errors. C001 legs, C018 upper body. |
| 验收 / Gates | 按每毫秒同一时刻的执行器力矩和对应方向上限计算 100 × (1 − abs(τ)/cap)。全部 124 × 15 轴组合最小值 ≥5%，不按四舍五入值判定。124 组全部通过原步态、停步、接触、外推恢复和路线判据，无碰撞、限幅或无效命令。16 对鞋件采样间隙 ≥3 mm。保留 T02 预站 30 s 加 6 步、独立 50+6 和第 4 步有效腾空 ≥100 ms。5% 和 3 mm 沿用内部筛查，非实物标准。 / All 1,860 joint-case minima ≥5% without rounding. All original walking gates, no collision, clipping or invalid commands, sampled shoe gap ≥3 mm, T02, 50+6 and 100 ms swing test retained. Internal screens only. |
| 输出 / Outputs | 逐例原始记录、同步峰值、前后对照、最坏值、失败与复现命令，重算速度方向负载及台架输入。 / Matched runs, synchronized traces, failures, worst cases, reproduction and bench demand. |
| 接收方 / Consumer | 步态、机构、驱动及台架。判断是否能交接新仿真基线，不能据此定型、采购、打印、上电或发布。 / Simulation reference for controls, mechanics and bench review. No hardware or publication release. |

**探索边界 / Limits**　先按原始信号查触发范围。后推时只调整已有承重膝补偿，增量不超过 3 mrad。重心转移中只在高俯仰角速度与足底负载转移同时发生时削减承重踝目标，幅值不超过 3 mrad。按控制周期、量化步长与原阻尼项选择初值。左右镜像，禁用工况名、种子、外力真值、离线峰值时刻和模拟关节力矩作为反馈。针对失败复核，固定策略全量重跑。只因判据未过或发现漏项重开。 / Limit additional rearward push knee response and transfer ankle reduction to 3 mrad each. Use existing trigger, phase, pitch rate and foot signals only. Mirror left and right. No labels, seeds, injected force, known peak times or true simulated torque as feedback. Freeze and rerun all cases. Reopen only for a failed gate or missing evidence.

## 回填 / Closeout

[23 项离线核验 / 23 offline checks](verification.csv) · [逐轴 / All axes](all-axes.csv) · [原始记录索引 / Run index](matched.csv) · [台架 / Bench](profiles.csv) · [中文决定](README.md) · [Decision](README.en.md)

同一输入版本，124 组 1,372 步，1,860 项无低于 5% 者。右膝 5.061451%，右踝俯仰 6.559173%，最小间隙 3.339841 mm。T02 通过。接受为 66 mm 步行仿真参考。左踝持续要求提高，右膝余量窄，实测待补。暂停调参，G1 未关闭。

Matched inputs, 124 runs, 1,372 steps, zero of 1,860 minima below 5%. Right knee 5.061451%, right ankle pitch 6.559173%, minimum gap 3.339841 mm. T02 passed. Accept for 66 mm simulation regression. Higher sustained left ankle demand and narrow knee margin require physical evidence. Stop tuning. G1 stays open.
