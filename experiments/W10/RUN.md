# W10 · 复现与验收 / Reproduction and scoring

在新环境保留 experiments/W08、W09、W10 的相邻目录结构。以下命令从项目根目录运行。完整重跑会覆盖 W10 的同名结果，仅核对用 verify.py。网页可直接离线打开。

Keep the W08, W09 and W10 directories together. Use Python 3.12 from the project root. A full run overwrites the matching W10 evidence files. Verification and optional repeats leave records unchanged. Open index.html locally.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r experiments/W10/requirements.txt
cd experiments/W10
python test_w10.py
python verify.py
python verify.py --repeat double --repeat Swing_3_R3 --repeat saw_130_35 --repeat limit_3_R5
python run.py --workers 4
python verify.py
python report.py
```

单独生成一例可用 `python run.py --case four`，一组可用 `python run.py --group timing`。指定复跑会严格比较整个 JSON。若不同平台有数值差异，应另存新结果并比较阈值。清单仅校验原始发布文件，重跑前可执行 `shasum -a 256 -c SHA256SUMS`。

Select one case with `python run.py --case four` or a group with `python run.py --group timing`. Repeats compare the entire JSON exactly. If another platform diverges, keep its output separately and compare acceptance metrics. Check the unmodified release using `shasum -a 256 -c SHA256SUMS` before regeneration.

## 验收口径 / Acceptance rules

- 自由基座、15 个驱动、1 ms 物理步长、5 ms 控制周期、25 ms 指令延迟。沿用 W08 扭矩与转速包络、量化、回差和碰撞检查。没有外部支撑、位置重置或地形预告。
- 每步足底最低角点高出整条路线最高点 3 mm 以上，同时摆动脚载荷低于 0.5 N、支撑脚高于 5 N，连续至少 100 ms。摆动脚前进超过 10 mm，支撑脚摆动期滑移不超过 3 mm。左右交替，落稳等待最多 500 ms。全程倾斜小于 10°，无触限、越界或意外碰撞。每段停步末秒漂移小于 1 mm，双脚各承重超过 1 N。
- 通过障碍须接触所有目标几何体，最终两个鞋底后缘都过终点。坡面有进出平台和 12 个连续斜面。横向宽 500 mm，沿前进方向变化，底部安全平面在 −50 mm。斜面表格的 past_mm 是两只脚中较小的通过余量。
- 世界坐标 +X 向前、+Y 向左。80 ms 水平力作用于基座刚体质心。撤力后须完成下一次落脚，双脚各超过 1 N，倾斜小于 3°，滤波后的横滚、俯仰角速度绝对值均低于 0.15 rad/s，连续维持 100 ms，恢复时间不超过 2.5 s。从施力起至少再走三步，最终停稳。
- lane=true 时额外限制终点机身横偏 10 mm、终点航向偏差 1°、5 ms 采样及终点的最大航向偏差 5°、落脚时双脚中心的中点横偏 15 mm。机身自然摆动不算路径误差。阈值为本阶段工程目标，非行业标准。walk_ok 标明步行和适用的越障、恢复条件。pass 另含指定的轨迹门限。
- JSON 的 landings 每行依次为时间毫秒、落脚序号、机身偏航度、足底中点横向毫米、机身前向毫米。history 为落稳后的控制器记录。带 trace 的场景另存 20 ms 采样 CSV。短步与常步沿用 W09。镜像配对比较左、右摆腿或对应移重阶段，同时翻转侧推方向。两种摆腿分属不同步序，存在机械质量和接触历史差异。

The 15-drive free base uses 1 ms physics, a 5 ms loop and 25 ms transport delay. W08 speed and torque limits, quantization, backlash and collision checks remain active. There is no pose reset, extra support or terrain preview.

Each swing requires at least 100 ms of simultaneous clearance above the route maximum by more than 3 mm, swing load below 0.5 N and stance load above 5 N. Advance must exceed 10 mm and stance slip must remain at most 3 mm during swing. Feet alternate. Settling has a 500 ms timeout. Tilt must stay below 10° with no saturation, invalid commands or unintended collision. Each stop requires under 1 mm drift and over 1 N per foot in its final second.

Both sole rear edges must clear the course after touching all required surfaces. The ramp course has approach and exit platforms plus 12 connected panels 500 mm wide. Only longitudinal elevation varies. A safety plane is 50 mm below zero. past_mm reports the smaller exit margin.

World +X is forward and +Y left. Horizontal pulses act for 80 ms at the base body center of mass. Within 2.5 s of release, a touchdown must occur and both feet must carry over 1 N each with tilt under 3° and both filtered roll and pitch rates below 0.15 rad/s in magnitude for 100 ms continuously. At least three further steps from pulse onset and a stable stop are required.

For lane=true, absolute end offset, absolute end yaw, peak absolute yaw sampled at 5 ms plus the terminal frame, and absolute sole midpoint offset at touchdown must be at most 10 mm, 1°, 5° and 15 mm respectively. This excludes natural body sway from the intermediate path metric. These are project targets. walk_ok includes applicable crossing and recovery checks. pass adds the designated tracking checks.

Each landings row stores time in ms, touchdown number, base yaw in degrees, sole midpoint Y in mm and base X in mm. history lists accepted landings. Selected traces use 20 ms sampling. W09 still selects short or regular strides. Mirror pairs swap both the direction of the lateral force and the leg or weight transfer phase. Different step indices, mass distribution and contact histories prevent perfect symmetry.
