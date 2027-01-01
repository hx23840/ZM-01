# Day 6D · 控制与对照 / Controller and paired experiments

[范围 / Scope](scope.md) · [参数 / Policy](policy.json) · [实现 / Controller](feedback6d.py) · [复现 / Replay](RUN.md)

沿用 Day 6C、W15 的估算机构和驱动模型，髋距 66 mm、鞋宽 56 mm、双脚各外移 1.625 mm、横移参考 35.625 mm、W12 估算总重 2.769075 kg。C001 腿、C018 上体。5 ms 控制，1 ms 物理步，标称 25 ms 指令延迟，噪声与执行误差按原场景。没有把 C018 早期腿部假设用于 C001。5% 是内部仿真筛查线。

We preserved 6C and W15 assumptions. Hip spacing 66 mm, soles 56 mm, foot offsets 1.625 mm per side, sway reference 35.625 mm, estimated W12 mass 2.769075 kg. C001 legs supersede the early C018 leg assumption. Upper axes remain C018. Control every 5 ms, physics every 1 ms, nominal command delay 25 ms. Original per-case noise and actuator errors. The 5% gate is an internal simulation screen.

## 后推 / Rearward push

第 2 步摆动时，5.715 s 开始施加 −5 N，持续 80 ms。沿用 [W13 反应](../../experiments/W13/absorb.py)，由俯仰角速度突变、相位和足底负载联合触发。承重膝目标增量原为 3 mrad，起升 45 ms、从触发算至 175 ms 后用 500 ms 退出。对称地改到 1.5 mrad，约减一个位置量化步长。5.735 s 采样触发，控制器递增后记为 5.740 s。5.847 s 关节速度从 +0.040342 变为 +0.037684 rad/s，同刻扭矩绝对值下降 0.001067 N·m。从已下发目标、角度和速度共同判断，单看目标角差无法预测闭环结果。

A −5 N push starts at 5.715 s during swing two and lasts 80 ms. Retain the W13 trigger based on pitch-rate change, gait phase and foot loads. Reduce support-knee trim by approximately one position increment, from 3 to 1.5 mrad on both sides. Ramp for 45 ms, then hold until 175 ms after detection and release over 500 ms. Sample time 5.735 s corresponds to controller time 5.740 s after increment. At 5.847 s, speed fell from +0.040342 to +0.037684 rad/s and torque magnitude dropped by 0.001067 N·m. The closed-loop effect depends on delivered reference, position and velocity together.

| 承重膝补偿 / Knee trim | 右膝 / Right, swing 2 | 左膝 / Left, swing 3 | 处理 / Decision |
|---|---:|---:|---|
| 3 mrad | 4.9934% | 6.9589% | 6C |
| 4.5 mrad | 4.6898% | 6.5952% | [淘汰 / Reject](pilot/initial.log) |
| 1.5 mrad | 5.0615% | 7.0453% | [改动较小 / Selected](pilot/reduce.log) |
| 0 mrad | 5.0615% | 7.0453% | 同批对照，无进一步改善 / Same batch, no further gain |

## 换脚 / Load transfer

[锯齿地面](full/saw_120_45.json)从 120 mm 处开始，每 45 mm 按 0、+2、0、−2 mm 变化。27.035 s 采样时右脚 24.305 N、左脚 4.319 N，滤波俯仰角速度 +0.52434 rad/s。原踝目标随正向角速度继续增加，此时关节沿负方向运动，制动需求上升。仅在 Shift 开始本控制周期、支撑脚 >22 N、另一脚 <5 N、滤波俯仰角速度 >0.50 rad/s 时回退超出部分。修正幅度为 0.012 × 超出角速度 × 承重占比，最大 0.0015 rad。0.012 s 沿用原反馈系数，22/5 N 对应约 27 N 总重下接近单脚支撑。0.50 rad/s 为本回归集的试验参数，需实测复核。

The saw profile starts at 120 mm, stepping through 0, +2, 0 and −2 mm every 45 mm. At 27.035 s, right and left loads measured in simulation were 24.305 and 4.319 N. Filtered pitch rate reached +0.52434 rad/s. Positive pitch feedback raised the ankle target during negative motion, increasing braking demand. Only for updates starting in Shift with support above 22 N, opposite load below 5 N and filtered pitch rate above 0.50 rad/s, subtract the excess rate times the original 0.012 s gain times support fraction, limited to 0.0015 rad. The load limits represent near single support under approximately 27 N body weight. The rate trigger is empirical and needs sensor validation.

两侧使用同一规则。控制器不读工况名、种子、施力真值、关节真值力矩或历史极值时刻。保留失败测试。复用回归集不能证明未见地形或真实传感器下的泛化能力。

Both rules are symmetric. No case names, seeds, injected force, simulated torque or prior peak times enter feedback. Failed probes remain available. The reused regression set cannot establish performance on unseen terrain or physical sensors.
