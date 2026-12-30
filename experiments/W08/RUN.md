# Reproduction / 复现

[English](README.md) · [中文](README.zh.md) · [Test table / 数据表](results/summary.csv)

Download the folder and open [index.html](index.html) locally in a browser. It contains the 135 mm crossing replay. A browser viewing source on GitHub will show HTML code. Select “Inspect step 7” and play. The timeline uses actual MuJoCo poses and loads at 20 ms intervals.

下载工程后用浏览器打开 [index.html](index.html)。GitHub 源码页会显示文件内容。点击“看第 7 步”再播放。图中足底截面和载荷来自 135 mm 工况的实际仿真轨迹，间隔 20 ms。

## Python 3.12

Run inside this folder. The verifier regenerates the CSV. The optional repeat runs ten fresh steps and compares travel within 0.2 mm and torque within 0.003 N·m. Tests use 1 ms physics, 5 ms sensors and command intervals, and 25 ms nominal delivery latency. Dependency updates may change results.

进入本目录后执行。检查器会重新生成总表，带 --repeat 时会额外重跑十步，终点允许误差 0.2 mm、扭矩峰值允许误差 0.003 N·m。仿真步长 1 ms，感知和下发周期 5 ms，默认传输延迟 25 ms。更改依赖后需重新验证。

```sh
python3.12 -m venv .venv
V=.venv/bin/python
$V -m pip install -r requirements.txt
$V verify.py --repeat
```

## Regenerate / 重新生成

Use a working copy. Commands below replace stored outputs. The 92 rows include repeat runs, deliberate failures and candidate profiles. The table records the controller parameters and file stem. `clean` includes stability and drive checks. `accepted` additionally requires terrain contact and both trailing edges beyond the last ridge on ridge runs. For each step, `unloaded_ms` counts 5 ms samples with either sole at or below 1 N during settling. `no_gyro_` keeps original gyro feedback and disables only the added term.

以下操作会覆盖结果，请用工作副本。92 行中含重复测试、失败工况和备选参数。文件名对应总表第一列。clean 表示满足步行、停稳与驱动要求。凸条工况还要求实际接触且双脚完全通过才标 accepted。unloaded_ms 按落稳阶段至少一脚载荷不超过 1 N 的 5 ms 采样累计。no_gyro_ 只关闭新增修正。

```sh
set -e
V=.venv/bin/python
for file in campaign checks pairs extended boundary cautious routes_test confirm15 strength playback chart verify
do
  $V "$file.py"
done
```

## CAD / 机械模型

Rebuild in a separate environment. Do this before the simulation suite when modifying geometry. `waist.py` builds the baseline geometry from source, applies port and W07 changes, then rebuilds the waist. It uses the supplied W07 part mass properties and wire estimates. No vendor geometry, printer or network service is required after setup. Delete stale generated cache files only in your working copy if revising geometry. The actuator and electronics envelopes are nominal.

在独立环境中执行。修改几何时，先重建 CAD 再运行仿真。waist.py 先生成基础模型，再应用孔道、W07 与腰部改动。使用随包提供的 W07 零件质量属性和线束估算，安装依赖后无需厂商文件、打印机或网络服务。修改模型后如需清理缓存，仅在自己的工作副本内操作。舵机和电子件均为名义包络。

```sh
python3.12 -m venv .cad
.cad/bin/python -m pip install -r cad-requirements.txt
.cad/bin/python waist.py
.venv/bin/python -c "from physics import *; [(M/(mode+'.xml')).write_text(config(mode=mode)[0]) for mode in ('flat','ridge')]"
```
