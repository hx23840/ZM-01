# W15 · Reproduction and bench handoff / 复现与台架交接

[中文结论](README.zh.md) · [Results](README.md) · [台架流程](../W14/BENCH.zh.md) · [Bench procedure](../W14/BENCH.md)

Use Python 3.12 with assertions enabled in experiments/W15. Keep W08–W15 together. Verify before regenerating. Rebuild in a separate copy, as named results are overwritten. Platform differences can affect exact floating-point equality.

使用 Python 3.12，保持断言开启，在 experiments/W15 中运行。保留 W08 至 W15 相对目录。先校验，重建请用副本，避免覆盖归档。浮点环境可能影响逐字段比对。

```sh
python -m pip install -r requirements.txt
shasum -a 256 -c SHA256SUMS
python -m unittest test15 test14
python audit15.py
python peaks15.py
python run15.py one --name stress_150_3_R_101
python run15.py one --name level
```

## Rebuild / 完整重建

```sh
python screen15.py
python run15.py all --workers 6
python run15.py extra
python run15.py new
python run15.py loss
python control15.py
python peaks15.py --export
python audit15.py --export
```

- all runs 100 cases. The archive was produced in two disjoint batches, early and other, scheduled by prior logs. Every job starts from reset with the same settings. The original 5 ms loop, 1 ms physics, nominal 25 ms delay and simulated variation remain active. Each tick uses 100 × (1 − |torque| / same-direction limit). Report the minimum, separately from the maximum torque. The 5% screen is an engineering target. The walking criteria are documented in [W14](../W14/RUN.md).
- all 覆盖 100 组。归档分成 early 和 other 两个互斥批次按历史记录排队，控制器看不到分组。每组从初始姿态独立运行。保持 5 ms 控制、1 ms 物理步长、标称 25 ms 延迟及原误差模型。每毫秒计算 100 × (1 − 绝对扭矩 / 同向可用上限)，全程取最小值。5% 是工程筛选目标。步行验收沿用 [W14](../W14/RUN.md)。
- screen.txt columns are case, target step in rad, correction count, airborne ms, peak tilt in degrees, clipped ms, weakest axis, lowest rated margin, left and right hip pitch, right knee and shoulder percentages. Screening uses short branches. Full scoring uses direction and speed. The new seeds are 1123, 1237, 1367 and 1483.
- screen.txt 依次记录工况、目标角步长、修正次数、离地毫秒、最大倾角、触限毫秒、最紧轴、最低额定余量、左髋与右髋俯仰、右膝与右肩百分比。短窗按额定值初选，最终按同刻方向和速度验收。新增种子为 1123、1237、1367 和 1483。

## Offline evidence / 离线实测回填

Use the W14 procedure linked above. Use **W15 tables** for this revision. Copy [bench_input.csv](bench_input.csv) for one set of five identifiable units. For each 1 rad/s absolute speed bin record both output signs, covering both directions of motion. Evaluate the weakest proven capacity after uncertainty. Required peak capacity is peak demand divided by 0.95. The [targets](results/targets.csv) use independent extrema over the main 100. Compare new draws separately. Keep sustained, timing, backlash and temperature checks separate. This software sends no motor commands.

沿用上方 W14 测量流程，本轮采用 **W15 数据表**。复制 [bench_input.csv](bench_input.csv)，每套五轴独立编号。每 1 rad/s 一个绝对速度区间，按输出正负各记一行，均覆盖两种转向。用扣除不确定度后的保守能力，要求峰值能力至少为需求除以 0.95。[目标表](results/targets.csv)按主回归 100 组分别取极值。新增工况另查。持续负载、响应延迟、回差与温升分别核对。程序不驱动舵机。

| Axis / 关节 | Default trace / 对照 | Additional / 补测 |
|---|---|---|
| R_hip_pitch 右髋俯仰 | [101](results/R_hip_pitch.csv) | [hip_peak](results/hip_peak.csv) |
| R_hip_roll 右髋横滚 | [307](results/R_hip_roll.csv) | — |
| R_knee 右膝 | [607](results/R_knee.csv) | [knee_peak](results/knee_peak.csv), [late_knee](results/late_knee.csv) |
| R_ankle_pitch 右踝俯仰 | [terrain](results/R_ankle_pitch.csv) | — |
| R_shoulder 右肩 | [83](results/R_shoulder.csv) | [shoulder_peak](results/shoulder_peak.csv) |

Use [wave_input.csv](wave_input.csv) per trace. The 1,701 offsets span −200 to +1,500 ms. Zero is scheduled peak time for R_ankle_pitch and knee_peak, otherwise push onset. Do not realign measured peaks. Delivered targets already include simulated delay and offset. These are analysis traces, unsuitable for direct servo playback. The empty evidence file returns five MISSING decisions and blocks the simulation overlay. Validated measured ceilings can only reduce model limits. A SHORTFALL may be replayed for diagnosis. REVIEW requires manual assessment. Never substitute synthesized evidence.

每段复制一份 [wave_input.csv](wave_input.csv)。1,701 个采样点，offset_ms 从 −200 至 +1500。右踝和 knee_peak 的零点为仿真计划峰值，其余为施力开始。保留实测相位差。目标角已含模拟延迟和零偏，禁止直接下发。缺数据时返回五行 MISSING 并阻止实测回填。实测下界只能收紧上限。SHORTFALL 可复跑定位失败，REVIEW 仍需人工复核。不得用合成数据代填。

```sh
python bench15.py bench_input.csv
python bench15.py my_units.csv --simulate stress_150_3_R_101
python bench15.py my_wave.csv --waveform R_hip_pitch
python bench15.py my_peak.csv --waveform R_knee --source late_knee
```

## Optional film / 可选视频

Use a new empty working directory for frames. FFmpeg and C++17 are required. Set W15_BOLD and W15_REG to Arial-compatible font paths outside macOS. The music is synthesized locally. Use the CLI argument below as a scratch folder, with no trailing slash required.

视频需要 FFmpeg、C++17 和独立的空临时帧目录。非 macOS 需通过 W15_BOLD、W15_REG 指定兼容字体。配乐由本地代码合成。

```sh
work=$(mktemp -d)
mkdir "$work/poses"
c++ -std=c++17 -O3 -shared -fPIC ../W12/render.cpp -o "$work/render.so"
python render15.py "$work/render.so" "$work/poses"
python film15.py "$work"
```
