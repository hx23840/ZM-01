# Day 6 · 复核 / Reproduction

在项目根目录的工作副本中使用 Python 3.12、[W15 依赖](../../experiments/W15/requirements.txt)、C++17、librsvg 的 rsvg-convert 及中英文字体。不要关闭断言。使用解压副本时先从根目录运行摘要检查。以下命令只做离线计算，会重新写入派生结果。

Use a working copy with Python 3.12, W15 dependencies, C++17, rsvg-convert and CJK fonts. Keep assertions enabled. Check the archive hashes from its root before regenerating derived results. All commands are offline.

```sh
set -eu
shasum -a 256 -c design/Day06/SHA256SUMS
export PYTHONDONTWRITEBYTECODE=1
cd design/Day06
export D6BUILD="$(mktemp -d)"
printf '%s\n' "$D6BUILD"
export D6LIB="$D6BUILD/gap.so"
export D6RENDER="$D6BUILD/render.so"
c++ -std=c++17 -O3 -shared -fPIC gap.cpp -o "$D6LIB"
c++ -std=c++17 -O3 -shared -fPIC ../../experiments/W12/render.cpp -o "$D6RENDER"
python mapping.py
python geometry.py
python accuracy.py
python wiring.py
python detail.py
python sequence.py
python sweep.py
python soles.py
python capture.py
python loads.py
python bench.py
python timing.py
sh draw.sh
python verify.py
```

只有本次新建的临时目录和两个共享库属于编译中间件。确认使用结束后按项目清理约定处理。仿真日志、曲线、报告和摘要应保留。

The two libraries in the recorded temporary directory are rebuildable. Apply project cleanup rules after checking ownership and use. Preserve evidence, traces, reports and manifests.

## 记录格式 / Evidence

- [位姿](poses.csv)以骨盆为参考，角度为 rad。t 后数字为原始 ms。zero 为全零，home 为归档初态，@ 后是单轴角度 °，其余关节保持 home。按时间顺序或由小角度数值至大角度数值列出首次包络重叠。[内收](inward.csv)另从 home 向内扫描。
- [事件](events.csv)的 source 从项目根解析。traces/*.npz 包含 joints、tick_ms、position_rad、speed_rad_s、output_Nm 和 cap_Nm，列顺序见 joints。RMS 行光标标记该整段内峰值。整段 RMS 必须用全段计算。W15 旧窗口只验证对应事件，不估算整段 RMS。
- [台架空表](bench-input.csv)仅复制到新文件后填写。每份表限同一型号和样件。记录批次、校准与原始记录路径。measured_from/through 用绝对角速度，区间首段含零，其余下开上闭。填写完整后运行 `python bench.py MY.csv`。空表预期返回 MISSING 和非零退出码。工具无法证实记录真伪或代替授权。
- [位姿和间隙](clearance.csv)中的 sat_gap_mm 为有向包络的分离轴指标。负值表示代理重叠。网格表中的零表示三角面相交或接触，不提供穿透深度。线束和工具按中心线到三角面距离减半径，censored=True 仅有距离下界。所有长度默认为 mm。

Angles in poses.csv are radians relative to the base. A t label is time in milliseconds. Zero and home are distinct. The @ suffix is the swept joint angle in degrees with others held at home. Sweeps in clearance.csv run from lower to upper limit. inward.csv starts at home. The signed separating-axis score applies to proxy boxes. Mesh zero indicates touching or intersecting surfaces. Capsules use centerline distance minus radius. Censored distances are lower bounds.

Event sources are relative to project root. Read the joints array for NPZ column order. RMS markers show peak torque in the corresponding full run. Use entire runs for RMS and short W15 windows only for their archived events. Fill a copy of bench-input.csv for one serial number per file. Speed intervals use magnitudes, include zero only in the first bin, and include the upper end. Run `python bench.py MY.csv`. Blank evidence returns MISSING and a nonzero exit code. Data provenance and authorization require human review.

## 版本 / Version

按 W15 归档读取 124 组与另列 10 组。capture.py 仅在缺少目标文件时，以原始参数恢复缺失的同步曲线。21 组复跑必须逐项匹配原 JSON。成套归档已有这些文件。要独立复验时，在新工作副本中更名保留原 traces 目录并新建空 traces。不要覆盖原始资料。平台差异导致不一致时保留偏差。

The 124 primary and additional cases are distinct from the ten added derating cases. The 21 recovered traces are bundled. To repeat the frozen replays, preserve the existing traces under another name in a separate working copy and start with an empty traces directory. Each replay must match its archived JSON. Record platform differences.
