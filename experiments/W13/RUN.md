# W13 · 复现 / Runbook

在归档副本的 experiments/W13 下运行，保留 W08 到 W13 的相对目录。Python 3.12，核验时开启断言。完整回归会覆盖同名 JSON 和导出表。实测记录请在空白表副本中保存。不同 CPU 和浮点库可能带来差异。

Use Python 3.12 with assertions enabled from experiments/W13 in an extracted working copy. Keep W08 through W13 together. Regeneration overwrites named outputs. Use copies of the blank measurement forms. Exact comparisons can be sensitive to CPU and library differences.

## 快速核验 / Quick verification

```sh
python -m pip install -r requirements.txt
shasum -a 256 -c SHA256SUMS
python check13.py
python -m unittest test_interfaces
python verify13.py force_Swing_2_B
python verify13.py level
```

前两项 Python 核验检查冻结数据与离线接口。单工况命令从初始姿态重新仿真并逐字段比较，保留原记录。level 包含 50 步、停止、重启 6 步和再次停止。force_Swing_2_B 为左腿摆动、右腿支撑，3_B 为反向支撑。数字 2 和 3 为从零开始的摆动序号。

The first two Python checks audit archived evidence and offline interfaces. Single-case commands independently simulate from reset and compare every field without overwriting records. The level sequence walks 50 steps, stops, restarts for six and stops. Swing 2_B has right support, 3_B left support. Swing indices are zero-based.

## 完整重建 / Full rebuild

```sh
python verify13.py
python instrument.py
python fit13.py
python joints13.py
python check13.py --export
python check13.py
python fit13.py inspection.csv
python joints13.py disc_inspection.csv
python assess13.py bench.csv
```

- [verify13.py](verify13.py) 每组重置 2.769075 kg、15 轴自由基座模型，使用 [W12 C](../W12/results/limited/comparison.csv) 的 100 组参数和 21 组额外降额设置。1 ms 动力学、5 ms 控制、标称 25 ms 延迟。降额同步缩小对应舵机的额定与堵转扭矩，保留空载速度。进程内只运行一个仿真，脚本在进程内临时替换控制器与观测函数，不支持同进程并发。逐轴余量按每毫秒当前输出方向的扭矩限制减绝对输出扭矩计算，百分数以同刻该限制为分母，再分别取全程最小值。速度与偏差已计入。各列极值未必同时发生。
- [verify13.py](verify13.py) starts the 2.769075 kg free-base 15-axis model from reset per case. It retains all 100 W12 C settings and adds 21 deratings. Physics runs at 1 ms, control at 5 ms and nominal latency is 25 ms. Derating scales rated and stall torque together and preserves free speed. Hooks are process-local. Run one simulation per process. At each millisecond, headroom is the directional limit less absolute actuator output. Relative margin divides that gap by the simultaneous limit. The minima account for speed and simulated unit variation. Extrema in separate columns can occur at different times.
- [instrument.py](instrument.py) 从头重跑两组后推与两组侧推的 W12 和 W13，各 15 轴。loads.csv 的 RMS 和峰值使用完整工况。NPZ 保存推力开始前 200 ms 到后 950 ms，含基座和关节位姿 q、关节速度 vel、输出 Nm、限值 bound、关节反力模长 F、目标 ctrl、传感器及阶段。按 [W12 简化方法](../W12/RUN.md)估算孔壁承压，仅供比较。
- [instrument.py](instrument.py) replays two rear and two lateral cases from reset on both revisions. The 120 load rows cover full trials. Each NPZ retains −200 through +950 ms relative to force onset. Fields contain pose, joint speed, output torque, directional bound, joint reaction magnitude, command, sensors and phase. Bearing pressure uses the [W12 approximation](../W12/RUN.md) for comparison only.
- check13.py 对每一步和停车、航向、地面通过、故障与限矩复核。要求无碰撞、无越界指令、无触限，倾角小于 10°，支撑脚位移不超过 3 mm。道路工况还要满足终点横偏 ≤10 mm、终点航向 ≤1°、峰值航向 ≤5° 和落脚中点横偏 ≤15 mm。推力持续 80 ms，卸力后须在 2.5 s 内恢复，且完成规定后续步数。恢复沿用 W09 对双脚载荷、姿态和角速度连续 100 ms 的要求。脚底中心位移包含足部转动。
- check13.py verifies steps, stops, tracking, traversal, faults and saturation. No collision, invalid command or limit contact is accepted. Peak tilt must stay below 10° and support-center displacement within 3 mm. Lane cases also require terminal offset ≤10 mm, final heading ≤1°, peak heading ≤5° and landing midpoint offset ≤15 mm. Force cases require an 80 ms pulse, recovery within 2.5 s after release and subsequent steps. W09 requires 100 ms of steady loaded double support, low tilt and low angular rate. Sole-center displacement includes rotation.

## 试错记录 / Rejected designs

```sh
python walk13.py high '{"raise_mm":9,"bias_mm":19}'
python validation.py
python validation.py --loss
```

[high](results/high) 是提高站姿和前后偏置的对照。[final](results/final) 是早期未限制触发步态的版本，保留原试验名以便复现。loss 子目录为该早期版本的双膝降额。正式结果仅使用 [verified](results/verified)、[derate](results/derate) 和 [loss.csv](results/loss.csv)。其他目录为选参记录。screening.py、search13.py、tail13.py、refine13.py 和 arms.py 从推力前状态分支筛选，短窗口不能判定整机通过。probe_scan.py 对照触发信号，见 [记录](results/screening/scan2.log)。

The high comparison changes stance and offset. The historical directory named final contains the earlier ungated trial and loss holds its deratings. Only verified, derate and loss.csv refer to the adopted policy. Remaining subdirectories preserve exploratory outcomes. screening.py, search13.py, tail13.py, refine13.py and arms.py fork short pre-impact windows for tuning. Only full runs from reset qualify. probe_scan.py records early trigger input.

## 只读接口和视频 / Read-only I/O and replay

```sh
python sts_read.py
python -m pip install -r serial-requirements.txt
python sts_read.py --port "$SERVO_PORT" --id 1
```

默认只显示请求帧。端口命令仅用于已核实接口与唯一 ID 的实物台架，须先配置 SERVO_PORT。可用 --replay 加两段十六进制完整应答帧离线解码。见[接口说明](INTERFACES.md)。另在 W12 CAD 环境用 python supplier.py 和原 STEP 路径复核经销商文件，脚本要求文件指纹匹配。

The default prints request frames. The optional port command requires a verified test adapter, unique ID and configured SERVO_PORT. Use --replay with two complete hex replies offline. See [interfaces](INTERFACES.md). The optional supplier.py audit uses the W12 CAD environment and a local STEP path with the recorded hash.

```sh
c++ -std=c++17 -O3 -shared -fPIC ../W12/render.cpp -o ./render.so
python movie13.py ./render.so
```

影片需 FFmpeg 和粗体 TTF，非 macOS 用 W12_FONT 指定字体路径。每帧采样实际仿真相隔 4 ms 的位姿，25 fps，十倍慢放，最后定格。曲线是扭矩绝对值，橙色为 W12，绿色为 W13。静帧取 W13 右膝峰值，展示完整曲线。

Video requires FFmpeg and a bold TTF. Set W12_FONT outside macOS. At 25 fps, simulation poses sampled 4 ms apart yield tenfold slow motion with a final hold. Orange and green show absolute W12 and W13 torque. The still shows the W13 peak pose alongside the complete window.
