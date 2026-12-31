# W13 · 实物接口核对 / Physical interface review

[中文报告](README.zh.md) · [English](README.md) · [复算 / Reproduce](RUN.md)

**实机状态为待实测。** 机械表按实物图样区分紧固件。仿真延续 W12 的惯量与外廓代理。首件、装配及通电审批均未在本轮进行。

**Hardware remains on hold.** The fastener schedule distinguishes the two FEETECH drawings for the selected parts. Dynamics retain W12 mass properties and geometry proxies. This review covers no fabrication, installation or energization.

## 依据 / Evidence

| 型号与厂家资料 / Part and manufacturer | 机身尺寸 mm / Case | g | 12 V 额定与堵转 kgf·cm / Rated and stall | 壳体 / Case screws | 前轴与背轴中心 / Center retainers |
|---|---|---:|---|---|---|
| [ST-3250-C001](https://ftservo.github.io/ftservo-wiki/products/models/st-3250-c001/main/) · [STS3250 A/0 p.6](https://www.feetechrc.com/Data/feetechrc/upload/file/20260622/6391772424007467984928587.pdf#page=6) | 45.22 × 24.72 × 35 | 74.5 | 16 / 50 | M2.0 | M3×6 / M3.0，长度待测 / length open |
| [ST-3215-C018](https://ftservo.github.io/ftservo-wiki/en/products/models/st-3215-c018/main/) · [C018 A/0 p.6](https://www.feetechrc.com/Data/feetechrc/upload/file/20240507/6385067068652648096680943.pdf#page=6) | 45.23 × 24.73 × 35 | 55 | 10 / 30 | PA2.0 自攻 / tapping | M3×6 / PA3.0×5 |

PDF SHA-256 in row order / 表中两份规格书的 SHA-256

```
92926b0571809316d17f0d9cb3d8da8924a7f234f950c7eabc7330be0665c2d7
3f1dc84e470ac89cbd7b7244183fcc62b7f7a5345aa41a62120280a9b7b26f5e
```

图样中的 25T 输出、Ø6 背轴和壳体安装孔各有用途。两种舵机的外形很接近，壳体螺钉却不同。[壳体表](model/case_fasteners.csv)按现有每轴两孔方案逐一追踪 20 颗 M2 和 10 颗 PA2。CAD 名中的 M2 仅保留为索引。Ø2.7 通孔配 Ø2.0 杆的名义径向余量为 0.35 mm。2 mm 与 3 mm 支架分别先按 5 mm 与 6 mm 头下长度留位，伸入约 3 mm，可用深度与啮合待验。两孔的抗拔、防松和疲劳也待验。

The drawings distinguish 25T outputs, Ø6 rear journals and housing mounts. The [housing schedule](model/case_fasteners.csv) maps the current two holes per axis to 20 M2 machine screws and 10 PA2 tapping screws. M2 inside a legacy CAD name is only an identifier. Ø2.7 clearance holes allow nominally 0.35 mm radial offset with Ø2.0 shanks. The 2 and 3 mm brackets reserve 5 and 6 mm under-head lengths for about 3 mm projection. Usable depth, engagement, pullout, loosening and fatigue still require testing.

[中心紧固件表](model/retainers.csv)另列 15 个前轴和 14 个背轴。颈部无背轴支撑。肩肘的 4 个背轴原 CAD 以 6 mm 圆柱代替，厂家图为 PA3.0×5，不能按 6 mm 备件。按两份规格书第 7 页，盘周均为 4×M3，分度圆 14 mm。29 个盘共 116 个位置。仍需复核实物齿形、中心深度、周孔位置与螺纹。表中的 HOLD 保留至实物确认。未根据公称长度猜算成品质量。

The [retainer map](model/retainers.csv) separates 15 outputs and 14 rear supports. The neck has no rear support. The four rear shoulder and elbow screws use PA3.0×5 in the drawing. Their W12 CAD proxies are 6 mm cylinders. Both accessory drawings on page 7 specify four M3 holes on a 14 mm pitch circle, giving 116 locations across 29 discs. Verify spline fit, center depth, bolt circle and threads on the chosen discs. All items remain on HOLD pending inspection. Nominal lengths alone do not establish mass.

[经销商](https://robotopian.com/products/feetech-sts3250-servo-motor)提供的 [STEP](https://robotopian.com/cdn/shop/files/st-3250m-20211119-B.stp?v=10063011385152634700) 内部名称为 ST-3235M-20211119-A_ASM。以输出轴为原点，圆柱面给出前侧 8.30 / 29.00、背侧 8.30 / 32.75 和横向 ±10.25 mm。与模型参考孔距一致，型号未确认。详见[文件指纹和几何提取](results/supplier.json)。厂家和经销商原件均未随包再分发。

The [distributor STEP](results/supplier.json) identifies its assembly as ST-3235M-20211119-A_ASM. Relative to the shaft, cylinder centers are at 8.30 / 29.00 mm on the drive side, 8.30 / 32.75 mm on the rear and ±10.25 mm transversely. These match the design references. The conflicting identifier prevents using this as authenticated ST-3250-C001 geometry. Vendor originals are omitted.

## 实物数据入口 / Measurement inputs

1. 复制 [inspection.csv](inspection.csv)，沿用 [W12 量测定义](../W12/RUN.md)，填写批次、螺纹、孔位不利偏差、长度、头部最大外径和高度。plug_seated、free_rotation、thread_verified 使用 yes 或 no。颈部不填背轴尺寸。几何余量非正为 OUT_OF_BUDGET，规格冲突为 MISMATCH。两种表中空项均保留 MISSING。REVIEW 只表示可人工复核。
2. 复制 [bench.csv](bench.csv)，按轴提供批次、原始测力记录标识、测试最低端电压和最高壳温、覆盖的绝对角速度上限、该速度范围与正反方向下扣除不确定度后的可用扭矩下界、持续扭矩、回差和最大延迟。要求校准测力和双向覆盖。用各工况的独立峰值、最大整段 RMS 和最大速度组成保守筛选条件。范围不足为 UNCOVERED，扭矩余量非正为 SHORTFALL。回差、温度、电压和延迟须另审。RMS 不能确定温升或寿命。
3. 仿真中的 5 ms 指令周期和 25 ms 标称延迟属于模型参数。试验记录需包含电流、转速和独立输出力矩，分别复核动态响应和重复冲击。不能用堵转指标、占空比或空载速度代替全域带载测量。

1. Copy [inspection.csv](inspection.csv) and follow the [W12 definitions](../W12/RUN.md) for batch, worst-case offsets, diameters and lengths in mm. Add actual thread, maximum head diameter and height, and yes/no for plug seating, free rotation and thread verification. Omit journal measurements at the neck. OUT_OF_BUDGET flags nonpositive clearance. MISMATCH flags an incompatible part. Both forms use MISSING for absent evidence. REVIEW still needs engineering assessment.
2. Copy [bench.csv](bench.csv). Give each joint a lot and load-cell trace ID. Record the minimum terminal voltage, maximum case temperature, covered absolute speed, worst available torque across that full range in both directions after uncertainty, continuous torque, backlash and worst delay. The screening rectangle uses separate maxima of peak torque, whole-trial RMS and speed. UNCOVERED flags insufficient range or instrumentation. SHORTFALL flags a nonpositive torque margin. Review delay, backlash, temperature and voltage separately. RMS cannot establish heat rise or lifetime.
3. The 5 ms command period and nominal 25 ms delay are modeling assumptions. Capture current, speed and independent output torque to evaluate dynamics and repeated impulses. Stall torque, duty cycle and unloaded speed alone cannot qualify loaded performance.

## 总线 / Bus

[FT-SCS 协议 / Protocol](https://ftservo.github.io/ftservo-wiki/reference/protocol/ft-scs/) · [STS 寄存器 / Registers](https://ftservo.github.io/ftservo-wiki/reference/parameter/memory-sts/)

图示 5264 / 2.54 3P，1 GND、2 Vcc、3 TTL，按实物方向与批次图复核。适配器须支持单线半双工、自动换向及无本地回显。软件默认离线。显式给定端口时才发送两条单播 READ，读取 0–6 和 56–70。无写寄存器、广播或运动指令。小端、默认 1 Mbps 8N1。速度保留原码，相位设置影响量纲。负载寄存器是驱动占空比，电流按 6.5 mA 每单位解码。4096 位置计数与 W12 采用的 4095 量化近似分别记录。版本号不能唯一证明型号。

The 5264 / 2.54 3P drawing labels 1 GND, 2 Vcc, 3 TTL. Check orientation and lot drawing independently. A single-wire half-duplex adapter must handle turnaround without local echo. The tool defaults to offline operation. An explicit port enables two unicast READs covering 0–6 and 56–70. It emits no register writes, broadcasts or motion commands. STS uses little-endian fields with default 1 Mbps 8N1. Speed stays raw because scaling depends on phase. Load denotes duty cycle. Current uses 6.5 mA per count. The physical 4096-count convention differs from W12's retained 4095 quantization approximation. Version bytes alone do not verify identity.

仅逐轴读取 15 字节反馈的理想传输下界为 15 × (8 + 21) × 10 / 10⁶ = 4.35 ms，未计回传等待、换向、位置指令、首部读取与系统延迟。该诊断器不能证明 15 轴实时闭环性能。

Sequential feedback alone takes at least 15 × (8 + 21) × 10 / 10⁶ = 4.35 ms. This excludes reply latency, turnaround, position commands, identity reads and OS latency. The diagnostic tool provides no evidence of a 15-axis real-time loop.

[舵盘核对表](disc_inspection.csv)按 29 个中心件录入批次、盘件编号、实际螺纹、头下标称长度、图样或测量记录编号，复查啮合、端隙、自由转动及周边螺钉。肩肘背轴误用 6 mm 会被标记。腿部背轴图样长度缺失，需另附确认依据。

Use the [disc inspection form](disc_inspection.csv) for all 29 centers. Include lot, disc ID, observed thread, nominal length under head and evidence reference. Verify engagement, axial clearance, free rotation and peripheral fasteners. A 6 mm rear arm fastener triggers a mismatch. Rear leg lengths need separate evidence.

## 盘周螺钉尺寸链 / Peripheral screw stack

[3250 图样第 7 页](https://www.feetechrc.com/Data/feetechrc/upload/file/20260622/6391772424007467984928587.pdf#page=7)与 [C018 图样第 7 页](https://www.feetechrc.com/Data/feetechrc/upload/file/20240507/6385067068652648096680943.pdf#page=7)给出盘外径 19.95 mm。按 [W08 结构](../W08/parts.py)的名义几何，前侧 M3×5 穿过 3 mm 支架，在 2.5 mm 厚的盘缘内伸入 2 mm。背侧 M3×6 穿过 3 mm 支架和 1.1 mm 凸台，在 2.1 mm 厚的盘缘内伸入 1.9 mm。螺钉端面至盘缘内表面仅剩 0.5 / 0.2 mm。Ø6.05 的背盘孔与 Ø6 轴仅有 0.025 mm 名义单边间隙。以上均未扣除尺寸公差、倒角、首牙损失和偏心。实物须分别复核伸入量、穿出风险和自由转动。

The two accessory drawings on page 7 specify Ø19.95 mm discs. The W08 nominal drive stack has a 5 mm screw passing a 3 mm support into a 2.5 mm rim. Rear screws pass a 3 mm support and 1.1 mm boss into a 2.1 mm rim. Insertion is 2.0 / 1.9 mm with just 0.5 / 0.2 mm to the inner rim face. A Ø6.05 bore on a Ø6 shaft leaves 0.025 mm radial clearance. Tolerance, chamfer, thread run-in and eccentricity can consume these budgets. Check engagement, protrusion and drag on the actual parts.
