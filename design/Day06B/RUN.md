# 离线复核 / Reproduction

使用完整交付包的工作副本，在项目根目录运行。Python 3.12、[W15 固定依赖](../../experiments/W15/requirements.txt)、C++17、librsvg 的 rsvg-convert 和中英文字体。所有脚本均离线，勿使用 python -O。脚本只写工作副本的派生数据及独占的临时目录。不要把实测记录放在模板目录。 / Work on a copy of the bundle from its root. Use Python 3.12, pinned W15 dependencies, C++17, rsvg-convert and CJK fonts. Keep assertions enabled. Keep measurements outside the reproducible templates.

## 快速复核 / Quick checks

先在解压根目录核验 SHA256SUMS。若使用源工作区，改由交付包中的清单核对。无需再跑物理仿真即可复核记录。 / Verify the manifest at the extracted root first. For a source checkout use the manifest supplied inside the archive. The recorded audit requires no physics replay.

```sh
shasum -a 256 -c design/Day06B/SHA256SUMS
export PYTHONDONTWRITEBYTECODE=1
cd design/Day06B
python verify.py
python intake.py .
python repeat.py repeat-sheet.csv
python bus.py capture-blank.csv
```

后三条在未填数据时分别输出 MISSING、MISSING、INHIBIT。检查项通过只说明记录一致。 / Expect MISSING, MISSING and INHIBIT on empty forms. An audit confirms record consistency only.

## 全量复现 / Full replay

从工作副本根目录开始。预留临时数组约 1.9 GB 及交付空间。以下按顺序运行，不要并发调用同一输出目录。原始 W15 与 Day 6 文件保持只读。 / Start from the project root. Allow about 1.9 GB for scratch arrays plus output space. Run sequentially. W15 and Day 6 inputs are read-only.

```sh
set -eu
export PYTHONDONTWRITEBYTECODE=1
cd design/Day06B
export T="$(mktemp -d)"
printf '%s\n' "$T"
export D6LIB="$T/gap.so"
c++ -std=c++17 -O3 -fPIC -shared ../Day06/gap.cpp -o "$D6LIB"
python gait.py
python replay.py 0 > results0/run.log
python replay.py 3 > results/run.log
python pilot.py > pilot/run.log
python stance_t02.py
python confirm.py > stance/run.log
python validate.py
python balanced_t02.py
python confirm.py balanced > balanced/run.log
python check_final.py
python heading.py > pilot/heading.log
python candidate.py > candidate/run.log
python check_candidate.py
python candidate.py midpoint > midpoint/run.log
python check_candidate.py midpoint
python sweep.py
python clearance_check.py
python profiles.py
python handoff.py
python gates.py
python bus.py
python interlock.py
python intake.py
python visuals.py
python rig.py
python review.py
python verify.py
```

胶水脚本继承原仿真模块的同名依赖，用独立进程运行，不能在同一解释器内混用 Day 6 的 bench 和 W09 的 bench。全量曲线提取完并校验后，临时目录内仅有本次构建的 gap.so 和每例 case-、midpoint- 前缀的 .npy 数组。复核归属和无占用后仅清理这些可重建项。 / Run replay and bench scripts as separate processes to avoid the legacy W09 and Day 6 bench module name collision. After verification the scratch directory contains the dedicated gap.so and derived case- and midpoint- arrays. Verify ownership and inactivity before cleaning only those entries.

## 记录格式 / Data dictionary

- t02_*.npz 的 tick 单位 ms，phase 是步态阶段，gap 是 16 对鞋件的最小下界 mm。values 按列依次为摆动腿编号 −1/0/1、左右负荷 N、左右最低点 mm、左右脚各 XY mm、基座 XYZ mm、倾角 °，再依 [W15 轴序](../W15-handoff/axes-124.csv)各 15 列的关节角 rad、角速度 rad/s、执行扭矩 N·m、已送达的模拟位置 rad。 / T02 tick is in ms. Each values row contains swing ID, two forces, two vertical clearances, two XY pairs, base XYZ, tilt, then groups of 15 angles, velocities, torques and delayed references, in the stated units.
- 各组 JSON 保留场景、状态、步态和轴数据。events 每项由零起始轴号、指标、时间 ms、同刻速度 rad/s、扭矩 N·m、方向上限 N·m 和采样数构成。peak、speed、fraction 的计数为达到本例相应最大值 95% 的累计毫秒数，不代表连续保持。其余名称如 1+- 表示速度绝对值 [1,2) 且速度正、扭矩负。 / Each event is zero-based axis, metric, ms, simultaneous velocity, torque, directional cap and sample count. For extrema counts mean cumulative samples ≥95% of that run’s maximum. Signed bins count all included samples.
- 工况同名 NPZ 覆盖最小间隙前后各 180 ms，边界处截断。q 含自由基座 7 列和 15 轴，速度、扭矩和上限按同轴序。基准和外摆组保留低间隙、失败、限幅及关键样本，其余组保留每个案例。波形目录另存台架事件 1 kHz 时间轴与 RMS 整段。 / Matching NPZ files retain ±180 ms around limiting gap, clipped to available frames. q contains seven floating-base coordinates then 15 joints. Baseline and swing retain flagged and priority cases, the other groups all cases. Separate 1 kHz profiles preserve event and full RMS runs.
- 组目录与算法对应见 [判读](protocol.md)。每组 case 名相同。run.log 的并行完成顺序可变，浮点、渲染和压缩包元数据可能随平台变化。 / See [trial mapping](protocol.md). Compare by case, never parallel completion order. Floating-point, render and zip metadata may vary.
