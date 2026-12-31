# W12 · 复现与量测 / Reproduction and inspection

## 快速复跑 / Replay

保留 experiments/W08 至 W12 的相对路径，在 W12 目录运行。使用 Python 3.12。首次运行前安装依赖。核验使用原始归档，重建请在副本中进行，同名输出会覆盖。

Keep W08 through W12 together. Run from W12 with Python 3.12. Install dependencies once. Check the original archive first. Rebuild in a copy because generated outputs use fixed names.

```sh
python -m pip install -r requirements.txt
python check.py
python walk12.py holdout_1
python walk12.py force_Swing_2_B
python walk12.py level
python mounts.py --revised --input results/revised/inspection.csv
```

## 重建顺序 / Rebuild order

CAD 使用单独环境，按 cad-requirements.txt 安装并设置 CADPY 为该环境的 Python 路径。下面的编译命令适用于 macOS 或 Linux。影片需要 FFmpeg 和字体，非 macOS 系统用 W12_FONT 指向粗体 TTF。

Use a separate environment with cad-requirements.txt and set CADPY to its Python executable. Shell commands target macOS or Linux. The optional video needs FFmpeg. Set W12_FONT to a bold TTF outside macOS.

```sh
"$CADPY" geometry.py
"$CADPY" revise.py
"$CADPY" geometry.py --revised
python mounts.py
python mounts.py --revised
python replay12.py
python replay12.py --revised
python regression.py --revised
python investigate.py
python investigate.py --revised
python control.py --revised
python replay12.py --contact
python replay12.py --revised --contact
python verify_motion.py --revised --limited --loads
python knee.py --revised --limited
c++ -std=c++17 -O3 -shared -fPIC distance.cpp -o distance.so
python test_distance.py ./distance.so
python harness.py ./distance.so --revised
python guides.py ./distance.so --revised
python verify_motion.py ./distance.so --revised --limited
python guides.py ./distance.so --revised --limited
python check.py --export
c++ -std=c++17 -O3 -shared -fPIC render.cpp -o render.so
python film.py ./render.so
```

## 数据口径 / Data definitions

- A 是 W08 机械与 W11 控制，B 是 W12 机械与 W11 控制，C 在 B 上将每脚纠偏限幅设为 2 mm。A 原始记录在 W11/results，B 和 C 分别在 results/revised、results/limited。历史 cap85 仅改快速缩腿限幅。原有 8 组标定值沿用 W11，尚未对新机械重新标定。复现逐字段比较，平台与浮点差异可能影响结果。
- A uses W08 mechanics and W11 control. B introduces W12 mass properties. C also limits fore-aft corrections to 2 mm per foot. See W11/results, results/revised and results/limited. The cap85 comparison changes the fast relief limit. Eight cases reuse W11 trim without recalibration. Exact comparisons may be sensitive to platform arithmetic.
- 1 ms 采样的安装孔估值为每颗螺钉 F/2 + (1000|T| + Fd)/20.5，F 取同刻关节反力模长 N，T 为执行器扭矩 N·m，d 为 29 mm，颈部 32.75 mm。用 2 mm 杆径乘厚度求投影面积。这里不计预紧、载荷重分配、应力集中、层间性能和疲劳。MuJoCo 仍用 W08 碰撞代理。实体相交仅查初始姿态的六个改动件。
- Bearing estimate per screw at 1 ms resolution uses F/2 + (1000|T| + Fd)/20.5, with simultaneous reaction magnitude F in N, actuator torque T in N·m and d of 29 mm or 32.75 mm at the neck. Divide by 2 mm shank diameter times local thickness. This excludes preload, redistribution, stress concentrations, layer strength and fatigue. The same W08 collision proxies remain in MuJoCo. Solid overlap checks cover six changed parts at home only.
- NPZ 每 10 ms 保存位姿、目标、两脚触地力、扭矩和倾角，另存首毫秒。视频按摆动时刻对齐，图线用 5 ms 支撑脚中心相对起点的水平位移。它包含足底转动影响。相同控制输出的四条 C 轨迹复用 B 文件，脚本先核对完整日志和限幅条件。
- NPZ files hold q, ctrl, foot, Nm and tilt every 10 ms plus the first tick. The video aligns swing onset. Its graph uses 5 ms horizontal sole-center displacement from swing start, including rotation effects. Four C traces reuse B files after checking full logs and inactive clipping.
- 线束按外径胶囊到三角面的最短距离检查，超过 2 mm 仅记下界。对插头、电脑、电池、相机，在首尾线段各排除半径加 0.55 mm 的接线区，因此 0.550 mm 受截断规则影响。折线长度取最大值乘 1.12 加 12 mm 后向上取整至 5 mm。改线不改端点和预留质量。未计线间碰撞、内部穿入、弯曲半径、拖拽和采样间运动。
- Cable screening uses capsule-to-triangle surface distance, capped at 2 mm. For plug, computer, battery and camera surfaces the first and last segments omit radius plus 0.55 mm at terminations. This convention influences the 0.550 mm result. Required length rounds 1.12 × peak path plus 12 mm up to 5 mm. Endpoints and allocated mass stay fixed. Wire-to-wire contact, containment, bend radius, forces and intersample motion remain open.

## 实物记录 / Physical inputs

复制 results/revised/inspection.csv 后填写，每颗螺钉一行。lot 为实物批次。所有尺寸单位为 mm，包含量具误差，使用不利端值。hole_min 和 shank_max 为孔和杆直径，abs_du、abs_dv 为孔轴与实际螺杆中心间两个方向的最大偏差。grip 为夹紧厚度，screw 为头下长度，usable_min 为可用孔深，entry_loss_max 为入口无效螺纹长度。shaft_max 和 bore_min 为背轴与轴孔直径，颈部免填这两项。禁止把 CAD 数值作为实测输入。

Copy results/revised/inspection.csv. Use one row per screw and record the actual lot. Enter adverse bounds in mm including instrument uncertainty. Use minimum hole and maximum shank diameters, worst absolute axis offsets abs_du and abs_dv, clamped grip and under-head screw lengths, minimum usable depth and maximum unthreaded entry. Shaft and bore refer to the rear journal and are omitted for the neck. Keep CAD values out of measured fields.

MISSING 表示缺项，OUT_OF_BUDGET 表示至少一项几何余量非正，REVIEW 仅表示几何初筛有余量。螺纹规格、啮合强度、端隙、转动阻力、接插件和负载曲线另审。项目尚未批准采购或制造。

MISSING flags incomplete data. OUT_OF_BUDGET flags a nonpositive geometric margin. REVIEW requires separate checks of thread specification, strength, endplay, drag, connectors and loaded response. Purchasing and fabrication remain outside this review.
