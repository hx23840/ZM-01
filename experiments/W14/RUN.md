# W14 · Reproduction / 复现与数据定义

[中文结论](README.zh.md) · [Results](README.md) · [台架](BENCH.zh.md) · [Bench](BENCH.md)

使用 Python 3.12，在副本的 experiments/W14 运行，保留其他实验的相对路径。核对归档时启用 Python 断言，重建会覆盖对应结果。浮点库和平台差异可能影响逐字段复现。原始场景取自 W12 C，参考数据取自 W13 verified。

Use Python 3.12 with assertions enabled from experiments/W14 in an extracted working copy. Keep neighboring experiments together. Regeneration replaces named outputs. Floating-point differences may affect exact replay. W12 C supplies the scenario definitions and W13 verified is the baseline.

## Verify / 快速核验

```sh
python -m pip install -r requirements.txt
shasum -a 256 -c SHA256SUMS
python -m unittest test14
python loads14.py
python history14.py
python compare14.py
python final14.py one --name stress_150_3_R_607
python final14.py one --name stress_150_2_L_83
python final14.py one --name level
```

one 从初始姿态重跑整机并与归档逐字段比较。每次仿真 15 轴，机体自由，物理步长 1 ms，传感和控制周期 5 ms，标称延迟 25 ms。联合偏差沿用 W11 的测量噪声、扭矩、速度、增益、零点和时延分布。相同随机种子共享随机流起点。停车时间改变会改变最后一次陀螺随机游走值。

Each one run starts a free-base 15-actuator simulation from rest and compares every field with the archive. Physics runs at 1 ms, feedback and control at 5 ms, with nominal 25 ms delay. W11 supplies combined sensor, torque, speed, gain, zero-offset and timing errors. The same seeds reproduce the same random streams. Different stopping times can change the terminal gyro random walk.

## Rebuild / 全套重建

```sh
python paired.py --baseline
python final14.py all --workers 5
python paired.py --export
python loads14.py --export
python compare14.py --export
python compare14.py
```

- final14.py all 等价于分别跑 active、rest、loss。前两批按 W13 记录分组排队，使用完全相同的 [release.json](release.json) 控制参数。判定来自陀螺与脚底载荷。控制器看不到分组、世界坐标、施力参数和随机种子。每个进程一次只运行一个仿真。resume 只适合中断后参数和代码完全未变的同一批。
- final14.py all is the union of active, rest and loss. The first two batches use earlier logs only to order jobs. Both use the same [final settings](release.json). The controller receives gyro and sole loads, independent of batch, world coordinates, applied forces and seeds. Run one simulation per process. Only use resume for an interrupted job with identical code and settings.
- [release](results/release) 是 100 组主回归。[sensitivity](results/sensitivity) 是对右膝和右肩同时再下调额定与堵转扭矩的 10 组，保留随机偏差和空载速度，单列触限。触限后的输出不能当作完整需求。verified 和 derate 分别是首轮控制及其降额对照。首轮用 run14.py all 重建。首轮没有移重延迟补偿，未触发的场景使用关闭的附加参数并逐项验证与 W13 一致。
- [release](results/release) contains the 100 main regressions. [sensitivity](results/sensitivity) holds ten separate trials with simultaneous additional reductions to rated and stall torque at the right knee and shoulder. Free speed and prior unit variation remain fixed. Clipped torque understates demand. verified and derate hold the intermediate response and its sensitivity controls. Rebuild those with run14.py all. This version lacks the recovery extension change and verifies that dormant cases match W13 exactly.
- [comparison.csv](results/comparison.csv) 的 side_push 指所有横向外力非零的工况，含历史缩腿上限对照。各轴余量按每毫秒的同向可用扭矩减绝对输出，以同刻同向限值作分母取百分比。各轴、各工况分别取全程最小值。保持 W13 原通过条件，另要求横向工况右膝和右肩最低余量均达到项目初筛的 5%。没有只统计触发了补偿的工况。
- side_push in [comparison.csv](results/comparison.csv) includes all nonzero lateral pulses, including the historical relief comparison. Each millisecond, subtract absolute output from the speed-dependent directional limit and divide by that simultaneous limit. Take minima separately per joint and trial. Preserve W13 acceptance and additionally require at least 5% headroom at both target joints across all lateral cases, including dormant ones.
- [负载包络](results/envelope.csv)中各列可来自不同场景。RMS 为整组从起步到停车的均方根。轨迹 NPZ 字段依次为毫秒时刻、含基座的位姿、关节角速度、到达驱动的目标、输出扭矩、同向上限、传感器和步态阶段。视频按受推起点对齐两个独立场景，10 ms 采样姿态重复两帧，25 fps，八倍慢放加定格。曲线使用 1 ms 扭矩绝对值。
- [Envelope](results/envelope.csv) columns can come from different trials. RMS spans the complete run. NPZ fields store millisecond tick, pose including base, joint speeds, delivered target, torque, directional cap, sensors and phase. The video aligns two independent trials on push onset. Pose samples are 10 ms apart, held for two frames at 25 fps for 8× slow motion with a final hold. Curves use absolute torques at 1 ms.
- 短窗筛选仅用于选参。screen14.py、trials14.py、tune14.py、reload_sweep.py 从相同的推前状态分支。记录列为工况、肩滤波时间、额外缩腿量、移重参数、附加保留量、故障、触限毫秒、倾角、步数、位移、最紧轴和若干余量。这里的筛选值以个体额定扭矩估算，交付判据统一改用真实仿真时刻的方向限值。
- The four screening scripts fork a shared pre-push state. Their short windows use per-unit rated torque for tuning only. The final acceptance audit uses the actual directional cap at every simulated tick.

## Hardware evidence / 实测接口

```sh
python bench14.py bench_input.csv
python bench14.py my_pair.csv --simulate stress_150_3_R_607
python bench14.py my_pair.csv --simulate stress_150_2_L_83
python trace14.py R_knee measured_knee.csv
python trace14.py R_shoulder measured_shoulder.csv
```

第一条应返回两行 MISSING。其余命令需要按台架方案在模板副本中录入实测。正负号代表电机输出扭矩方向，角速度按绝对值分段，边界 1 属于第一段，2 属于第二段。每段须在两个转向都成立。温度填壳体实测最高值及已经审核的停机上限，时间为毫秒。五项 yes/no 分别指电源工况覆盖、达到热稳定、持续负载合格、波形复核合格、无故障。插值或缺测不能填 yes。

The first command must report MISSING twice. The rest require copies of the templates filled with real evidence. Signs indicate output torque. Absolute speed bins include their upper endpoint, with zero in the first bin. Cover both rotation directions. Record highest measured case temperature, approved shutdown threshold and worst delay in ms. The five yes/no fields attest to supply coverage, thermal stability, sustained capacity, waveform review and fault-free operation.

--simulate 只在原同向上限和实测下界之间取小值，用于定位问题。不会用实测值抬高原限值。缺记录、安全条件未满足、延迟和回差超出假设、转速超出实测范围时禁止复跑。扭矩不足可以复跑以暴露失效，但不能获得放行。保留原执行器动态和额外误差分布。测得的时延与回差没有自动拟合。该工具不驱动电机。

--simulate adds the smaller of the original cap and the measured lower bound. It never increases torque limits. Missing evidence, unsafe conditions, parameter mismatches or out-of-range speed block replay. Low capacity may be replayed for failure analysis only. Existing dynamics and variations remain. Delay and backlash are screened without automatic fitting. No motion command is sent.

## Video / 视频

```sh
c++ -std=c++17 -O3 -shared -fPIC ../W12/render.cpp -o ./render.so
python movie14.py ./render.so
```

需 FFmpeg，非 macOS 环境用 W12_FONT 指定可用粗体 TTF。Requires FFmpeg and a bold TTF selected with W12_FONT outside macOS.

## Development history / 试验版本

| Stage / 版本 | Command / 命令 | Parameters / 参数 | Archived runs / 结果 |
|---|---|---|---|
| A · arm and lateral response / 肩和侧移 | `python run14.py all` | policy.json | verified, derate |
| B · extension timing / 接重后伸腿 | `python mid14.py all` | final.json | final, weaker |
| B · new seeds / 新种子 | `python unseen14.py` | final.json | unseen |
| C · adopted / 本轮采用 | `python final14.py all` | release.json | release, sensitivity |
| C · same extra seeds / 追加复测 | `python retest14.py` | release.json | retest |

目录名 final 沿用试验进行时的命名，交付以 release 为准。8 组新种子在 B 版首次测试，C 版使用相同种子复测，归为已知回归。它们和 10 次独立降额均不计入主 100 组。筛选记录中正值表示原侧移参数，负值的绝对值表示延后加入的侧移量。肩滤波时间单位为 ms，长度为 mm。

The historical folder final belongs to B. Use release for the adopted revision. Eight new draws were first evaluated on B. They became known regression tests on C. Neither those cases nor the ten additional deratings enter the main 100. In the tuning tables a positive transfer parameter replaces the original retreat and a negative one encodes the magnitude of the late addition. Filter time is in ms and lengths in mm.

### 追加波形 / Additional waveforms

```sh
python trace14.py R_knee terrain_measurement.csv --load terrain
python trace14.py R_knee lateral_measurement.csv --load knee
python trace14.py R_knee early_measurement.csv --load early
python trace14.py R_shoulder shoulder_measurement.csv --load shoulder
python trace14.py R_hip_pitch hip_measurement.csv --load hip
```

各文件均使用 measured_template.csv 的列名。terrain 的 from_push_ms 列按计划峰值对齐，即仿真 30986 ms 对应零点。请在采集前固定同步基准，保留测得峰值的时间偏移。其他波形按受推时刻对齐。loads14.py --export 从初始姿态重跑五组并逐字段校验，再导出窗口。history14.py --export 汇总三轮控制试验和 W13 基线，需要保留所有中间记录。hip_sweep.py 的短窗列依次为工况、替代种子（0 表示原值）、附加抬脚幅度、离地时间、间隙、倾角、触限时长、最紧轴、额定最低余量、右膝与右肩额定余量。

Use measured_template.csv headers throughout. For terrain the from_push_ms field refers to the scheduled peak at simulation time 30986 ms. Lock synchronization before acquisition so the measured peak shift is preserved. All other windows start relative to push onset. loads14.py --export replays five full runs and checks equality before writing windows. history14.py --export summarizes all three iterations and the W13 baseline using the archived intermediates. Columns in hip_sweep.py are case, seed override (0 retains the original), lift increment, airborne time, clearance, tilt, saturation time, tightest axis, minimum rated headroom, right knee and right shoulder rated headroom.
