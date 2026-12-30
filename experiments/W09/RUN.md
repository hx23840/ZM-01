# W09 simulation / W09 仿真复现

[English](README.md) · [中文](README.zh.md) · [Results / 数据表](results/summary.csv) · [Replay / 离线回放](index.html)

Keep the sibling folder `experiments/W08` intact. W09 imports its dynamics generator, controller base class and evaluator. The public repository and local archive include both folders. Run inside `experiments/W09` with Python 3.12. Open the local HTML file in a browser for the offline replay. On GitHub, download the file first.

请保留同级目录 `experiments/W08`，W09 从中加载动力学模型生成器、控制器基类和评测器。公开仓库和本地压缩包都含两个目录。以下命令在 `experiments/W09` 中使用 Python 3.12 执行。浏览器可直接打开本地 HTML，GitHub 上需先下载文件。

```sh
python3.12 -m venv .venv
V=.venv/bin/python
$V -m pip install -r ../W08/requirements.txt
$V test_controller.py
$V verify.py --repeat ridge_135 --repeat force_SwingB3
```

The verifier regenerates the summary CSV. Fresh runs keep the stored traces intact. Compare mode logs, pass/fail, recovery timing, distance within 0.2 mm and peak torque within 0.003 N·m. Small solver or platform differences can move contact events across thresholds. Inspect any divergence before using results.

验证程序会重新生成汇总 CSV，复跑不会覆盖原始记录。核对切换日志、判定、恢复时间，距离允许误差 0.2 mm，峰值扭矩允许误差 0.003 N·m。不同平台、求解器或版本可能改变越过阈值的时刻，如有差异请先检查原始记录。

## Full reproduction / 全量重跑

In a working copy, use these commands to regenerate all cases, traces, figures and the offline replay. To rerun only one case and update its record, append `--case route` to the first command. The full matrix includes negative controls and failures. A reproduced failure is an expected experiment outcome.

在工程副本中运行以下命令可覆盖并重建所有结果、图表和离线回放。第一条命令加上 `--case route` 可只更新指定试验。全量测试包含反例和失败样本，应核对它们是否能复现。

```sh
.venv/bin/python run.py --workers 3
.venv/bin/python verify.py
.venv/bin/python report.py
.venv/bin/python replay.py
```

## Measurement conventions / 测量口径

- Free-base MuJoCo simulation at 1 ms. Feedback and target packets every 5 ms with 25 ms nominal latency. Position quantization, deadband and speed-dependent torque limits are inherited from W08. Most runs use friction 0.8. A recorded `seed` enables 15–30 ms delay jitter.
- A step needs at least 100 ms of swing clearance, more than 10 mm forward travel, at most 3 mm stance slip and a loaded touchdown. Within 500 ms, both loads must exceed 1 N and the filtered absolute roll rate must stay below 0.15 rad/s for four samples. Alternation, exact step counts, joint targets, no forbidden collision, no drive saturation and peak tilt below 10° are checked. During the final second of each stop both feet must support the body, tilt must stay below 5° and horizontal drift below 1 mm. Overall progress must exceed 20 mm per requested step.
- A ridge trial must contact every modeled ridge and finish with both sole rear edges beyond the last far edge. `past_mm` is the smaller final clearance. `lateral_mm` is signed final base Y. It differs from support-foot displacement during swing.
- Pulse settings are [phase, completed swings, delay in phase (ms), world Fx (N), world Fy (N), duration (ms)]. X points forward and Y left. Pulse application at the base body center of mass is external to the controller. A test pulse is never sent as a controller input.
- The recovery clock starts at force removal. After a subsequent touchdown, both loads must exceed 1 N, tilt must be below 3° and both absolute filtered roll and pitch rates below 0.15 rad/s for 100 continuous ms. This must happen within 2500 ms, with at least three more valid steps counted from pulse onset and a successful final stop. `recovery_ms` includes waiting for dual support. It measures the end of that window and can be present even when torque saturation invalidates the trial.
- The replay downsamples to 20 ms. Forces and limits use the original physics ticks, and recovery checks run every 5 ms. The instantaneous display is not the acceptance evaluator.

- 自由基座 MuJoCo 仿真步长 1 ms。反馈与目标指令周期 5 ms，名义延迟 25 ms。沿用 W08 的指令量化、死区和速度相关扭矩上限。多数工况摩擦系数为 0.8。设置 seed 的试验采用 15–30 ms 延迟波动。
- 每步需离地至少 100 ms、前移超过 10 mm、支撑脚位移至多 3 mm 并承重落地。500 ms 内须连续 4 次采样双脚各超过 1 N、滤波侧倾角速度绝对值低于 0.15 rad/s。还检查交替、目标步数、关节目标、异常碰撞、触限与峰值倾角小于 10°。每次停止末秒双脚承重、倾角低于 5°、水平漂移小于 1 mm。总前进量须超过目标步数乘以 20 mm。
- 每一条凸条都须有真实仿真接触，结束时双脚后缘都应超出末条远端。past_mm 取两个后缘较小的越过距离。lateral_mm 表示结束时基座在 Y 轴的有符号位置。摆腿时的支撑脚滑移另行统计。
- 外力参数依次为阶段、已完成摆腿数、阶段内延时（ms）、世界坐标系 Fx（N）、Fy（N）、持续时间（ms）。X 向前、Y 向左。测试台在基座刚体质心施力，控制器收不到施力计划。
- 从撤力开始计时。之后至少一次落脚，双脚各超过 1 N、机身倾角低于 3°、滤波侧倾与俯仰角速度绝对值均低于 0.15 rad/s，连续保持 100 ms。需在 2500 ms 内满足，从施力开始至少再完成 3 个有效步并最终停稳。recovery_ms 含等待双脚支撑的时间，记录该窗口结束的时刻。即使达到恢复条件，出现扭矩触限仍判整轮失败。
- 回放每 20 ms 取样。施力和驱动触限按原始物理步统计，恢复每 5 ms 判断，验收以原始数据为准。
