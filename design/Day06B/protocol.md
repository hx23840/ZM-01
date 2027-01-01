# Q02 / T02 · 间隙判读与装配复核 / Clearance and metrology

[预设与更改依据 / Scope](scope.md) · [参考矩阵 / Matrix](../W15-handoff/matrix.csv) · [原记录 / Baseline](../Day06/review.md) · [双脚零件 / Parts](foot-parts.csv) · [区间界 / Intervals](interpolation.csv) · [M5 空表 / Blank form](M5.csv)

## 改哪里 / Intervention

W12 两髋横滚轴中心距 66 mm，左右各 33 mm。两只鞋的名义接触代理均为 112 × 56 mm。零位横向净空 10 mm，无载零位不能代表运动中最近距离。整机自由基座，估算 2.769075 kg。W15 控制周期 5 ms，物理步长 1 ms，默认发送 5 ms、延迟 25 ms，扰动与传感器参数逐例继承。SDS v0.2 的腿用 C018 与本组仿真假设有冲突，沿 W15 使用 C001 腿部、C018 上体。外形、实体和测量仍分开。

W12 hip roll origins lie at ±33 mm. Nominal 112 × 56 mm contact proxies leave 10 mm at zero pose. The free-base 2.769075 kg estimate uses W15 at 5 ms control and 1 ms physics, nominal 5 ms send and 25 ms delay. Preserve per-case errors. Follow W15 C001 legs and C018 upper drives rather than the earlier SDS C018 leg assumption. Neither the unloaded pose nor nominal geometry certifies an assembly.

| 目录 / Folder | 单项对照 / Intervention |
|---|---|
| results0 | 冻结 W15，全量结果与原 JSON 字段对照 / Original W15, every archived field checked |
| results | 摆脚单侧加 3 mm，180 ms 平滑上升，最后 360 ms 退回 / Swing-only 3 mm, 180 ms rise and 360 ms return |
| pilot | 附加缩鞋、站距及航向筛查 / Reduced-width, stance and heading pilots |
| stance | 左右足端 IK 的 Y 目标各外移 1.75 mm，横移仍为 34 mm / Offset both foot targets, keep 34 mm sway |
| balanced | 脚心各外移 1.75 mm，横移 35.75 mm / Add matched transfer |
| candidate | 脚心各外移 1.50 mm，横移 35.50 mm / Matched 1.50 mm |
| midpoint | 脚心各外移 1.625 mm，横移 35.625 mm / Matched 1.625 mm |

在 [pilot.py](pilot.py) 的 stance 中，W10 解算器每拍左、右各调用一次。先给左脚目标加 d、右脚减 d，再由原控制器求逆解。承重脚目标中，脚位增量与重心转移末端的增量互相抵消，摆脚侧相对增量为 2d。实际间隙由接触、跟踪、倾角与航向共同决定。没有将仿真真值、地面名或种子送回控制器。实验未改变髋距或指令频率。缩鞋试验例外地把鞋底接触宽缩到 52.5 mm，支撑矩形面积减少 6.25%，对鞋底、脚床和鞋头按横向仿射压缩估算质量与惯量。未重建孔位或 CAD，此试验仅用于淘汰设计路径。

In [pilot.py](pilot.py), W10 calls inverse kinematics in left-right order once per tick. Add d to the left Y target and subtract d on the right. Matching the sway increase cancels the extra support-side offset at full transfer while the swing side gains 2d. Contact, tracking, roll and yaw determine actual clearance. No ground truth, scenario or seed enters the policy. Hip spacing and command timing remain fixed. Only the rejected shoe pilot changes width to 52.5 mm, removing 6.25% of rectangular support area. Transverse affine scaling approximates mass and inertia of sole, footbed and toe. That trial did not regenerate holes or manufacturing CAD.

## 验收与量测 / Gates and measurement

- **T02**　预站 30 s，0.2 s 后双足各 >1 N、倾角 <5°。左右交替六步，每步承重脚 >5 N、摆脚 <0.5 N 且离地 >3 mm 同时连续 ≥100 ms，前进 >10 mm，支撑漂移 ≤3 mm，落地 >1 N。结束 1 s 双足 >1 N，X、Y 各峰峰值 <1 mm。全程倾角 <10°，无无效命令、提前中止、碰撞、限幅或停稳失败。5 ms 重新计算。 / Stand 30 s. After 0.2 s require each foot >1 N and tilt <5°. Six alternating steps, simultaneous support >5 N, swing <0.5 N and vertical clearance >3 mm for ≥100 ms, advance >10 mm, drift ≤3 mm and landing >1 N. Final second requires each foot >1 N and XY span <1 mm per axis. Tilt <10° overall, no invalid commands, abort, collision, clipping or failed stop. Recomputed at 5 ms.
- **124 组 / Cases**　比较、复查、留出各 100、8、16 组，含 50＋6 步长走，保留原步数、接触、停止、障碍越过、恢复与路线判据。路线终点横偏 ≤10 mm、终点航向 ≤1°、航向峰值 ≤5°、脚中点偏移 ≤15 mm。外推恢复 ≤2500 ms，推后至少三步。动力采用原程序 pass，另列限幅、间隙与估计余量。沿用旧留出集做回归，不宣称新盲测。W15 另列的十个降额试验未复用为本版证据。 / Keep 100 comparison, eight retest and 16 prior holdout cases including 50 + 6 steps. Retain original contact, stop, obstacle and recovery criteria. For lane runs require final lateral ≤10 mm, final yaw ≤1°, peak yaw ≤5° and midpoint ≤15 mm. Recovery ≤2500 ms and at least three subsequent steps. Report original pass, clipping, clearance and reserve separately. These are reused regression cases. The ten separate W15 deratings are outside this comparison.
- **几何 / Geometry**　对每毫秒的十五轴关节角作正运动学，左右鞋底、脚床、鞋头、鞋跟的局部包围盒按 15 个分离轴求最大投影间隔，取 16 对中的最小值。正值是距离下界。T02 按下界排序、用双向边对三角面查询复核最短距离。另加每侧其余 13 个零件的联合包围盒，共 25 对。按各关节至最远点的连杆长度和与角位移绝对值乘积之和 B 限定两脚相对位移。线性插值点距较近端点的运动量 ≤B/2，任一区间下界取两端较小包络值减 B/2。此界只用于保存的 T02 路径。 / Forward kinematics at 1 ms. Use the largest separation along 15 SAT axes as a lower bound for each of 16 cross-shoe pairs. For T02, sort by bound and query edges against triangles both ways. Enclose 13 additional components per foot in a fifth box. Bound relative travel B by summing absolute joint changes times conservative downstream radii. Every linearly interpolated pose is within B/2 of one endpoint. Subtract B/2 from the smaller endpoint bound. This certificate applies only to archived T02 interpolation.
- **装配 / Assembly**　复用 Day 6 的 327 对非相邻碰撞代理及十支路线束检查，按 5 ms，排除同体、父子和工具包络。亲缘件、插头拔出路径、紧固、实际线径、动态弯曲与柔性仍按 [M1–M6](../Day06/measurements.csv) 单独审查。 / Recheck 327 nonadjacent proxy pairs and ten harness branches at 5 ms. Exclusions include same-body and parent-child pairs. Tool access, retention, plug removal, real cable diameter and flex remain under [M1–M6](../Day06/measurements.csv).

## M5　实物输入 / Hardware inputs

从给定版本的最差姿态和邻域取得两侧髋轴、脚内边及脚端姿态基准。先用经批准的无驱动定位工装，在同一基准下量左右鞋向内偏差。再按审核过的代表载荷量弹性内移、动作跟踪误差和组合扩展不确定度，按最不利方向相加。原目标按两侧各 1 mm 误差加 1 mm 余隙假设。实物剩余量下界须 ≥1 mm 且模型门槛 ≥3 mm，才可提交尺寸复核。任何量缺失、擦碰或其余工况更差，保持开放。费用、量具精度与负载夹具待核实。不得靠通电保持测量姿态。

Register hip axes, inner edges and poses around the limiting event. Use an approved unpowered locator to measure inward offsets. Obtain deflection under reviewed representative loads, tracking error and combined expanded uncertainty separately. Sum worst inward losses. The provisional allocation is 1 mm per side plus 1 mm residual. Numerical gap ≥3 mm and lower residual ≥1 mm are required for dimensional review. Missing data, contact or a worse case blocks closure. Confirm instrument capability, fixture and cost before physical tests. Do not depend on energized holding.
