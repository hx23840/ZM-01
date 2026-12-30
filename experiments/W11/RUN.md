# W11 · 复现与数据来源 / Reproduction and data

## 环境 / Environment

保持 W08、W09、W10、W11 在同一 experiments 目录。以下命令从工程根目录开始，使用独立 Python 3.12 环境。归档结果可离线校验，重跑会覆盖同名结果。保留原始包以便比较。

Keep W08 through W11 together under experiments. Start in the project root in a Python 3.12 virtual environment. The archived records can be checked offline. Regeneration overwrites named runs, so retain the original archive for comparison.

```sh
python -m pip install -r experiments/W11/requirements.txt
cd experiments/W11
shasum -a 256 -c SHA256SUMS
python test_w11.py
python check_w11.py
python check_w11.py --repeat edge_150_3_R --repeat joint_11_L5
```

全量重跑时，先生成平地标定记录，再跑纠偏试验。最后六项需自行下载 [VN-100 原始 CSV](https://github.com/RobuRishabh/Driver-for-VectorNav-VN-100-Inertial-Measurement-Unit-to-parse-VNYMR/blob/d831d4921b1b0895096abfcfa5b985c0dca35ddd/imu_driver/data/imudata_stationary/imu.csv)。原始数据没有随包分发。若跳过 realgyro.py，汇总沿用包内六条记录。

For a full rerun, generate the flat calibration laps before alignment. Supply the pinned [stationary recording](https://github.com/RobuRishabh/Driver-for-VectorNav-VN-100-Inertial-Measurement-Unit-to-parse-VNYMR/blob/d831d4921b1b0895096abfcfa5b985c0dca35ddd/imu_driver/data/imudata_stationary/imu.csv) separately. Skipping realgyro.py retains six archived results. Exact equality in --repeat is intended for the original numerical environment. Small solver differences may change contact transitions.

```sh
python w11_scenarios.py --workers 4
python alignment.py --workers 3
python realgyro.py /path/to/imu.csv --workers 2
python check_w11.py --repeat vn_limit_2_L5 --source /path/to/imu.csv
python summarize.py
```

## 验收 / Acceptance

- 详见 [W10 测试定义](../W10/RUN.md)。1 ms 物理步长，5 ms 控制周期。左右交替，离地至少 100 ms，单步前进超过 10 mm，支撑脚滑移不超过 3 mm，倾角低于 10°。不许触限、碰撞或越界。80 ms 水平脉冲撤去后须再落脚、双脚承重各超过 1 N、倾角低于 3°、横滚和俯仰角速度均低于 0.15 rad/s，持续 100 ms，恢复时间不超过 2.5 s。从推力开始至少再走三步并停稳。噪声仅注入反馈，评分使用独立的无噪声仿真通道。
- See the [W10 protocol](../W10/RUN.md). Physics runs at 1 ms, feedback at 5 ms. Alternating steps need at least 100 ms clearance, over 10 mm advance, at most 3 mm support slip, tilt below 10° and no saturation, unexpected collision or range violation. After each 80 ms horizontal pulse, require another landing and 100 ms with both loads above 1 N, tilt below 3° and filtered roll and pitch rates below 0.15 rad/s within 2.5 s. Require at least three steps from push onset and a stable stop. Scoring uses an independent clean channel.
- walk_ok 表示步行及适用的越障、恢复通过。带 lane 的工况另验终点横偏 ≤10 mm、终点偏航 ≤1°、全程峰值偏航 ≤5°、落脚中点横偏 ≤15 mm。其余推力工况只记轨迹，不按直线门限评分。catches 记录触发毫秒、腿编号（左 0、右 1）及当时摆动相位毫秒。JSON 保留失败和对照组，CSV 轨迹采样间隔 20 ms。
- walk_ok covers walking and applicable obstacle and recovery checks. Only lane cases add tracking limits of 10 mm final lateral error, 1° final yaw, 5° peak yaw and 15 mm midpoint offset at touchdown. Push-only tests log drift separately. catches stores trigger time in ms, leg index (left 0, right 1) and swing phase in ms. The JSON includes controls and failures. Selected traces use 20 ms intervals.

## 噪声与偏差 / Uncertainties

- [TUM VI 图 5](https://arxiv.org/pdf/1804.06120#page=6) 与 [Kalibr 离散化](https://github.com/ethz-asl/kalibr/wiki/IMU-Noise-Model) 提供陀螺噪声模型参考。每轴白噪声标准差取 8×10⁻⁵/√Δt，偏置随机游走每步取 2.2×10⁻⁶√Δt，Δt=0.005 s。以下是工程假设。陀螺初偏 ±0.003 rad/s，足底零偏 ±0.25 N、标准差 0.15 N、比例 ±3%。15 轴分别抽取零位 ±0.30°、速度及位置和阻尼增益 ±5%、力矩上限和堵转力矩为标称的 95–100%。逐包延迟 23–27 ms。
- Gyro references are [TUM VI Fig. 5](https://arxiv.org/pdf/1804.06120#page=6) and [Kalibr](https://github.com/ethz-asl/kalibr/wiki/IMU-Noise-Model). Per-axis rate noise SD is 8×10⁻⁵/√Δt and the bias increment SD is 2.2×10⁻⁶√Δt with Δt=0.005 s. Assumed stresses include initial bias ±0.003 rad/s, sole offset ±0.25 N, noise SD 0.15 N and scale ±3%. For each of 15 drives, neutral varies by ±0.30°, speed and PD gains by ±5%, rated and stall torque by a common 95–100% factor. Transport varies from 23 to 27 ms per packet.
- [VN-100 手册 / manual](https://www.eol.ucar.edu/sites/default/files/files_live/private/VN100manual.pdf#page=97) · realgyro.py checks the first 5,000 timestamps and angular rates as little-endian float64 by SHA-256. Skip 500 samples including a timestamp gap, estimate static zero on rows 500–899 (zero-based) and replay residuals starting at index 900 or later. Hold each value by its source timestamp, about 40 Hz, over the simulated 200 Hz rates. Windows overlap. Only noise is replayed.
- 实测回放校验前 5,000 行时间戳和三轴角速度的数字摘要，跳过含时间断点的前 500 行。用索引 500–899 估计静态零偏，从 900 或之后开始，按源时间戳保持约 40 Hz 的噪声，叠加至 200 Hz 仿真角速度。片段有重叠。该试验未模拟整套 IMU 的采样延迟或整机振动。

## 自有台架 / Local fixture

[fixture.csv](fixture.csv) 只有表头。按 200 Hz 提供原始读数减参考值。三轴静止陀螺用 rad/s，两个卸载足底通道用 N，15 轴相对独立夹具测得的中位误差用 rad，顺序同模型执行器。前 2,000 行估零，后续至少 400 行估剩余均值和噪声。默认合成夹具的轴测量标准差为 0.05°。该流程不识别动态力矩曲线、回差或热衰减。

The header-only [template](fixture.csv) expects raw minus reference values at 200 Hz. Use rad/s at rest, N with both soles unloaded and rad relative to independently measured joint neutrals in actuator order. Fit zeros on 2,000 rows and estimate means and noise on at least 400 further rows. Simulated jig precision is 0.05° SD. The import uses summary statistics and retains assumed drive dynamics. It cannot identify torque curves, backlash or thermal derating. The example below leaves archived runs unchanged.

```sh
python calibration.py /path/to/stationary.csv
python w11_scenarios.py --case joint_11_L5 --fixture /path/to/stationary.csv
```
