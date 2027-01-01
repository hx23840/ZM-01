# 复核与复现 · Verification and reproduction

在解压后的独立副本中运行。使用 Python 3.12，初次运行前检查文件摘要。脚本只做离线计算。不要使用 -O，脚本依赖断言。

Use an extracted working copy and Python 3.12 with assertions enabled. Verify hashes before regenerating evidence. All tools are offline and have no serial output.

```sh
cd design/W15-handoff
shasum -a 256 -c SHA256SUMS
python -m pip install -r ../../experiments/W15/requirements.txt
python audit.py
python mechanics.py
python -m unittest test_inputs
python bench_check.py input-26.csv
```

预期 6 步，3 条低余量记录，4 项测试通过，5 轴均缺数据。W13 旧读取函数可能提示未显式关闭 CSV。前两条 Python 脚本会重建派生表。矩阵为人工评审快照，变更版本后需重新审核。

Expect six steps, three low reserves, four passing tests and five MISSING results. An upstream W13 reader can emit a CSV ResourceWarning. The first two scripts regenerate derived tables. Review the static matrix again when changing versions.

## 重新计算 · Regeneration

```sh
python test_t02.py
python repeat.py
python capture.py
python audit.py
python mechanics.py
python bench_check.py --template
python -m unittest test_inputs
```

T02.csv 为 200 Hz。pose.npz 同步记录位姿。五份工况 CSV 为 1 kHz，工况名见 capture.py。tick_ms 为仿真时间，from_push_ms 为相对侧推时间。转速和扭矩带符号，delivered_rad 为模型接收的目标角。不能直接下发给实物。不同平台浮点误差可能使逐字节检查失败，应保留偏差记录。

T02.csv and pose.npz share the 200 Hz time base. The five 1 kHz traces use the case mapping in capture.py. tick_ms is simulation time and from_push_ms is relative to the push. Speed and torque are signed. delivered_rad is the target received in simulation. Never send these traces directly to hardware. Record any cross-platform numerical differences if exact replay fails.

## 实测回填 · Measured inputs

复制 input-26.csv 后按 W14/BENCH.zh.md 填写，保留原始记录、校准与测量不确定度。按 intervals.csv 解读分段。右膝编号 4 仅覆盖 (3, 3.00961] rad/s，各段按正负扭矩分行并覆盖两个转向。五轴筛查仅供评审。实测回放只能向下限制模型输出，不能替代延迟和热模型标定。

Fill a copy following W14/BENCH.md with raw evidence, calibration and uncertainty. Use intervals.csv for absolute speed. Knee bin 4 denotes (3, 3.00961] rad/s. Cover both directions for each torque sign. Offline replay can only reduce modeled capacity. Thermal and delay calibration require separate work.

```sh
python bench_check.py MY.csv
python bench_check.py MY.csv test_stress_390_3_R_1367
```

## 可选回放 · Optional replay

需要 FFmpeg、C++17 和可用字体。非 macOS 通过 W12_FONT 指向本机粗体字体。预站十倍速，随后原速。需完整保留两份 surfaces.npz。

Requires FFmpeg, C++17 and a bold font. Set W12_FONT outside macOS. Keep both surfaces.npz files. The initial 30 seconds play at 10× and the remainder at real time.

```sh
c++ -std=c++17 -O3 -shared -fPIC ../../experiments/W12/render.cpp -o ./render.so
python replay_t02.py ./render.so
```
