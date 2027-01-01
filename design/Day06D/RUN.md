# Day 6D · 复核与复现 / Audit and reproduction

在解压根目录的副本操作。仅离线，Python 3.12，依赖见 [W15](../../experiments/W15/requirements.txt)。不要用 -O 关闭断言。复核表可能被重写，原始归档另存。 / Work from a copy of the extracted root. Offline only. Use Python 3.12, pinned W15 dependencies and assertions. Keep the archive separate from regenerated outputs.

## 复核记录 / Check the recorded run

```sh
shasum -a 256 -c design/Day06D/SHA256SUMS
export PYTHONDONTWRITEBYTECODE=1
cd design/Day06D
python traces6d.py
python audit6d.py
python verify6d.py
```

## 全量复现 / Replay all 124

从项目根目录重新开始。C++17 编译距离检查，图表需要 rsvg-convert 和中英文字体。按顺序单独启动脚本，复用 Day 6 及 6B、6C 模块，避免旧版同名模块混用。五个工作进程独立重置。临时目录约需 1 GB。 / Start again at root. Use C++17 for clearance and rsvg-convert with CJK fonts for the chart. Execute in separate interpreters to isolate legacy modules. Five worker processes, fresh simulation per case. Allow ~1 GB for a dedicated scratch directory.

```sh
set -eu
export PYTHONDONTWRITEBYTECODE=1
cd design/Day06D
export T="$(mktemp -d)"
printf '%s\n' "$T"
export D6LIB="$T/gap.so"
c++ -std=c++17 -O3 -fPIC -shared ../Day06/gap.cpp -o "$D6LIB"
python pilot6d.py > pilot/initial.log
python follow.py > pilot/reduce.log
python simulate6d.py > full/run.log
python flat6d.py > flat.log
python traces6d.py
python audit6d.py
python bench6d.py
python figures6d.py
python verify6d.py
```

先确认极值波形及验收表已生成，核实临时目录独占且无进程使用后，仅清理本次编译的 gap.so 和清单中 124 例对应的 case- 前缀 .npy 数组。并行日志的排序、压缩时间与浮点末位可能随平台变化。 / Only after extraction and audit, verify scratch ownership and inactivity before cleaning just gap.so and the case- prefixed arrays for the 124 named runs. Worker completion order, archive timestamps and floating-point tails may vary.

## 数据与时基 / Data and timing

- full 中每例 JSON 记录原始场景、质量、步态、限幅、碰撞、控制器版本与逐轴估计。按 [W15 轴序](../W15-handoff/axes-124.csv)。events 依次为零起轴号、指标、时间 ms、速度 rad/s、扭矩 N·m、方向上限 N·m、累计样本数。峰值类计数取本例最大值的 95% 以上。速度格以 1 rad/s 绝对值分段，后缀依次为速度及扭矩正负号，零归正。 / JSON contains original conditions, mass, gait, actuator and controller evidence. Each event lists axis index from zero, metric, ms, rad/s, N·m, directional cap and count. Extrema count samples at ≥95% of the run maximum. Bins span 1 rad/s of absolute speed with velocity and torque signs. Zero groups positive.
- full 同名 NPZ 中 tick 为物理毫秒。q 为浮动基座 7 列及 15 轴角，speed、command、torque、limit 为速度、已送达位置、输出扭矩、同向上限。gap 为 16 对鞋件包络下界 mm。保留最窄时刻 ±90 ms、15 轴所有最低余量时刻、两髋与最小余量轴以及新旧右膝和右踝各 ±120 ms、推扰前 200 至后 1500 ms，非推扰另留每 20 ms。各窗口取并集，不跨断点求导。base_xy 为每 5 ms 的实际基座位置 m，只供观测。 / NPZ tick is simulation ms. q is floating base plus 15 joint angles. Speed, delivered reference, torque and instantaneous cap are SI. Gap is the lower bound in mm across 16 shoe pairs. Retain the union of ±90 ms around minimum gap, every axis minimum, ±120 ms around hip roll, worst axis and both old and new right knee and ankle minima, −200 to +1500 ms around a push or a 20 ms grid otherwise. Do not differentiate across gaps. base_xy is passive 5 ms position in metres.
- feedback 为每 5 ms 的控制前时刻、摆动相位年龄 ms、滤波横滚角速度 rad/s、横滚补偿 rad、估计横滚 rad、左右足底 N、两轴陀螺 rad/s、腿部十轴目标 rad、横偏估计 mm、横向修正 mm、早期恢复有效位、每步漂移修正 mm。最后五列为膝轴号、膝增量 rad、踝轴号、踝增量 rad、滤波俯仰角速度 rad/s。轴号从 0 开始，−1 表示未触发。 / Feedback columns are sample start, phase age, filtered roll rate, hip bias, estimated roll, left and right load, gyro x and y, 10 leg targets, estimated cross track, side target, early response flag and drift increment. Last five are knee index and delta, ankle index and delta, filtered pitch rate. Zero-based indices, −1 inactive. Units are ms, rad, rad/s, N and mm.
- [膝](knee.csv)和[踝](ankle.csv)均以原最低余量为中心，逐毫秒前后各 120 ms。控制采样 t 对应物理步 t+1 至 t+5。请求和已下发目标分列，不能由同一行推断零延迟。6C 未存滤波俯仰列，保留空值。 / Each window spans ±120 ms around the prior minimum. Sample t starts the block of ticks t+1 through t+5. Do not assume the request has reached the axis. Prior filtered pitch is unavailable.
- 探索数据按采样时刻、上述最后五列、双脚负载、十轴目标记录。首轮探索的膝增量诊断沿用更新前时钟，爬升及退出段落后 5 ms，不能用它对齐指令。整批前修正了记录时钟，目标计算未改变。以 full 为准，复现时探索的诊断列也随之校正。 / Pilot columns are sample time, the five appended fields above, loads and ten targets. The original pilot knee delta diagnostic lagged by 5 ms during ramps. The final logger uses the same clock as the recovery gain. Commands were unaffected. Use full for timing. Reproduction corrects this diagnostic in the pilot too.
- 台架波形游标为极值发生时刻，RMS 项保留整例并把游标放在该例峰值。方向能力按同刻配对，各极值不得拼合。批次、传感器校准、反力加载、温升、回差和电压仍按 [台架卡](../Day06B/BENCH.md) 单独评审。 / Peak cursors mark the event. RMS references retain the full run and use its peak as cursor. Do not merge extrema. Keep lot, calibration, loading, heat, lash and voltage under separate fixture review.
