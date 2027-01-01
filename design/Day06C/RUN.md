# Day 6C · 复核与复现 / Audit and reproduction

在解压根目录的副本操作。仅离线，Python 3.12，依赖见 [W15](../../experiments/W15/requirements.txt)。不要用 -O 关闭断言。复核表可能被重写，原始归档另存。 / Work from a copy of the extracted root. Offline only. Use Python 3.12, pinned W15 dependencies and assertions. Keep the archive separate from regenerated outputs.

## 复核记录 / Check the recorded run

```sh
shasum -a 256 -c design/Day06C/SHA256SUMS
export PYTHONDONTWRITEBYTECODE=1
cd design/Day06C
python audit6c.py
python traces6c.py
python verify6c.py
```

## 全量复现 / Replay all 124

从项目根目录重新开始。C++17 编译距离检查，图表需要 rsvg-convert 和中英文字体。按顺序单独启动脚本，复用 Day 6 及 6B 模块，避免旧版同名模块混用。五个工作进程独立重置。临时目录约需 1 GB。 / Start again at root. Use C++17 for clearance and rsvg-convert with CJK fonts for the chart. Execute in separate interpreters to isolate legacy modules. Five worker processes, fresh simulation per case. Allow ~1 GB for a dedicated scratch directory.

```sh
set -eu
export PYTHONDONTWRITEBYTECODE=1
cd design/Day06C
export T="$(mktemp -d)"
printf '%s\n' "$T"
export D6LIB="$T/gap.so"
c++ -std=c++17 -O3 -fPIC -shared ../Day06/gap.cpp -o "$D6LIB"
python pilot6c.py > pilot/first.log
python calibration.py .75 > pilot/trim75.log
python simulate6c.py > full/run.log
python flat6c.py > flat.log
python traces6c.py
python audit6c.py
python bench6c.py
python figures6c.py
python verify6c.py
```

先确认极值波形及验收表已生成，核实临时目录独占且无进程使用后，仅清理本次编译的 gap.so 和清单中 124 例对应的 case- 前缀 .npy 数组。并行日志的排序、压缩时间与浮点末位可能随平台变化。 / Only after extraction and audit, verify scratch ownership and inactivity before cleaning just gap.so and the case- prefixed arrays for the 124 named runs. Worker completion order, archive timestamps and floating-point tails may vary.

## 数据与时基 / Data and timing

- full 中每例 JSON 记录原始场景、质量、步态、限幅、碰撞、控制器版本与逐轴估计。按 [W15 轴序](../W15-handoff/axes-124.csv)。events 依次为零起轴号、指标、时间 ms、速度 rad/s、扭矩 N·m、方向上限 N·m、累计样本数。峰值类计数取本例最大值的 95% 以上。速度格以 1 rad/s 绝对值分段，后缀依次为速度及扭矩正负号，零归正。 / JSON contains original conditions, mass, gait, actuator and controller evidence. Each event lists axis index from zero, metric, ms, rad/s, N·m, directional cap and count. Extrema count samples at ≥95% of the run maximum. Bins span 1 rad/s of absolute speed with velocity and torque signs. Zero groups positive.
- full 同名 NPZ 中 tick 为物理毫秒。q 为浮动基座 7 列及 15 轴角，speed、command、torque、limit 为速度、已送达位置、输出扭矩、同向上限。gap 为 16 对鞋件包络下界 mm。保留最窄时刻 ±90 ms、两髋和最小余量轴各 ±120 ms、推扰前 200 至后 1500 ms，非推扰另留每 20 ms。各窗口取并集，不跨断点求导。base_xy 为每 5 ms 的实际基座位置 m，只供观测。 / NPZ tick is simulation ms. q is floating base plus 15 joint angles. Speed, delivered reference, torque and instantaneous cap are SI. Gap is the lower bound in mm across 16 shoe pairs. Retain the union of ±90 ms around minimum gap, ±120 ms around each hip and worst-axis reserve, −200 to +1500 ms around a push or a 20 ms grid otherwise. Do not differentiate across gaps. base_xy is passive 5 ms position in metres.
- feedback 为每 5 ms 的控制前时刻、摆动相位年龄 ms、滤波横滚角速度 rad/s、横滚补偿 rad、估计横滚 rad、左右足底 N、两轴陀螺 rad/s、腿部十轴目标 rad、横偏估计 mm、横向修正 mm、早期恢复有效位、每步漂移修正 mm。pilot 的反馈以控制器时钟更新后标记，时间需减 5 ms，止于十轴目标。早期独立试验与最终版差别见下。 / Feedback records pre-update time, phase age, filtered roll rate, applied hip offset, roll estimate, foot loads, two gyro channels, ten requested leg angles, estimated cross-track error, side target, early-response flag and per-step drift. Units are ms, rad, rad/s, N and mm. Pilot feedback ends after ten commands and uses the post-increment label. Subtract 5 ms to recover its acquisition instant.
- 首轮单项试验按 6B 重放两个脉冲。仅改变早期抬脚时髋补偿为零，仅改变髋补偿时三个脉冲都在晚段。最终版额外要求早期恢复未激活才允许晚段触发。旧基线的原结果字段均须完全相同。 / The two baseline push replays require exact field matches. The lift pilot uses zero hip offset. All three hip-only probes are late pushes. The integrated policy additionally prevents triggering the late correction during active early recovery.
- 台架波形游标为极值发生时刻，RMS 项保留整例并把游标放在该例峰值。方向能力按同刻配对，各极值不得拼合。批次、传感器校准、反力加载、温升、回差和电压仍按 [台架卡](../Day06B/BENCH.md) 单独评审。 / Peak cursors mark the event. RMS references retain the full run and use its peak as cursor. Do not merge extrema. Keep lot, calibration, loading, heat, lash and voltage under separate fixture review.
