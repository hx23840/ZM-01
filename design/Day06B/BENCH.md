# Q03 / I02 · C001 单轴台架验证卡 / Single-axis C001 test card

**文件状态为未上电，零个实测样本。** 提交工装和计量评审。适用 W15 十个腿轴及候选步态，SDS v0.2、W02 的 C018 腿部假设不适用于本卡。上体 C018 另建证据。沿用 [W14 流程](../../experiments/W14/BENCH.zh.md)及 [W13 装配检查](../../experiments/W13/inspection.csv)。
![单轴台架概念 / Fixture concept](rig.png)


**Unpowered, zero measured units.** For fixture and metrology review of ten W15 C001 leg axes and the candidate gait. Supersedes the SDS v0.2 and W02 C018 leg assumption for this screen only. Keep C018 upper-body evidence separate. Follow [W14](../../experiments/W14/BENCH.md) and [W13 fit checks](../../experiments/W13/inspection.csv).

[基准事件 / Baseline events](profiles.csv) · [±1.50 mm](candidate-profiles.csv) · [±1.625 mm](midpoint-profiles.csv) · [差额 / Changes](changes.csv) · [覆盖并集 / Combined coverage](coverage.csv) · [每颗每环境复测 / One unit and environment](repeat-sheet.csv) · [空记录 / Blank record](record.json) · [采样格式 / Samples](raw-template.csv) · [工具验证 / Tests](intake-tests.csv)

## 1　先确定测什么 / Test priorities

[厂商 C001](https://ftservo.github.io/ftservo-wiki/products/models/st-3250-c001/main/) 标称 6–12 V，12 V 额定 16 kgf·cm，约 1.569 N·m。标称、堵转、仿真方向上限、实测能力分开。[STS 表](https://ftservo.github.io/ftservo-wiki/reference/parameter/memory-sts/)的负载字不能充当标定扭矩。用同步事件选择测试点。以下为 W15 基准，候选变化见三份事件表和差额表。工况标识为失败时保留作诊断。

[FEETECH’s C001 sheet](https://ftservo.github.io/ftservo-wiki/products/models/st-3250-c001/main/) lists 6–12 V and 16 kgf·cm rated at 12 V, about 1.569 N·m. Separate ratings, stall, directional model limits and measured capability. The [STS feedback word](https://ftservo.github.io/ftservo-wiki/reference/parameter/memory-sts/) cannot replace a calibrated torque sensor. Start with these W15 events and check all three event sets before scheduling. Retain failed simulations for diagnosis.

| 顺序 / Order | W15 event | ms | rad/s | N·m | 设计问题 / Decision |
|---|---|---:|---:|---:|---|
| 1 | R_ankle_pitch #33 | 27006 | −0.148415 | +1.500768 | 低速制动，扣不确定度后至少 1.57976 N·m / Low-speed braking lower bound |
| 2 | R_hip_roll #21、#23 | 6042 | +0.151756 | −1.463478 | 低余量侧推，辨识方向上限 / Lateral transient |
| 3 | R_knee #29 | 30986 | +0.067753 | −1.476156 | 低速峰值，至少 1.55385 N·m / Low-speed peak |
| 4 | R_knee #30 | 7811 | −3.009605 | −0.277020 | 高速覆盖 / Speed coverage |
| 5 | R_knee #31 | 7794 | −2.082141 | −1.426548 | 方向相关余量 / Directional reserve |
| 6 | L_hip_roll #4 | 全段 / full | — | 0.610813 RMS | 最高持续需求，热试验 / Thermal duty |
| 7 | 全部 / All | 1 ms | ± | ± | 三版十轴的峰值、最低余量、最高速度与整段 RMS / Three revisions, all ten joints |

[W15 同步速度格](results0-cells.csv)、[1.50 mm](candidate-cells.csv) 和 [1.625 mm](midpoint-cells.csv)按绝对速度每 1 rad/s 分格，左闭右开，最末含最高值。零值归正，零速静态另核双向。每格给出实际同刻最大绝对扭矩及其有符号速度。无样本保留空白，不能插值代测。峰值下界按整轴峰值 ÷ 0.95，持续下界严格大于最大整段 RMS，三个版本取严，计算用未舍入值。该保守筛查沿用 W14，每格阈值供覆盖评审，严禁当成高速加载指令。持续表若只有四舍五入的数值，回看原波形计算最大值后上取整。

[Baseline](results0-cells.csv), [1.50 mm](candidate-cells.csv) and [1.625 mm](midpoint-cells.csv) groups use absolute 1 rad/s bins, lower inclusive, upper exclusive except at maximum. Zero is grouped positive. Check static loading both ways. The highest absolute torque and signed speed within a cell share a timestamp. Empty bins require independent coverage. Use the stricter W14 screen across versions. Peak capability less expanded uncertainty must reach the axis peak divided by 0.95. Sustained lower bound must exceed the worst full-run RMS. Use unrounded values. Never command a rectangular combination of extremes.

**首轮量测范围 / First measurement envelope**　合并三版的峰值筛查下界最大为 1.58087 N·m（右踝俯仰），最大整段 RMS 约为 0.615350 N·m（左髋横滚），速度覆盖至 3.00961 rad/s（右膝）。实测前须在量程审查中计入不确定度和意外过载。 / Across the three revisions the highest peak lower screen is 1.58087 N·m at right ankle pitch. The largest full-run RMS is about 0.615350 N·m at left hip roll. Speed reaches 3.00961 rad/s at the right knee. Include uncertainty and accidental overload in fixture review.

## 2　上电前停点 / Hold before power

| 要素 / Item | 工程要求 / Requirement | 缺件和成本 / Availability |
|---|---|---|
| 试件 / DUT | C001 序号、批次、固件、输出盘、背轴、中心紧固件，核验 [W13](../../experiments/W13/disc_inspection.csv) / Verify lot, serial, firmware, hub, rear axis and fasteners | 版本待核，先一颗 / Confirm first unit |
| 静态 / Static | 校准双向测力、实测 50 mm 名义力臂、球铰、独立轴承。1.58 N·m 在 90° 约 31.6 N，±100 N 是仪器候选量程 / Independent support, calibrated load cell, measured nominal 50 mm arm. At right angles 1.58 N·m gives 31.6 N. ±100 N is a candidate instrument range | 待报价 / Quote pending |
| 动态 / Dynamic | 固定舵机 → 柔性联轴 → 独立扭矩计和外编码器 → 独立支承加载机及回灌吸收。预留双向制动 / Fixed DUT, coupling, torque transducer and encoder, independently supported dynamometer with regeneration handling | 额定、意外过载及双向范围待核 / Ratings, overload and quote pending |
| 采集 / DAQ | 同触发轴扭矩、角度、转速、端子电压、电流、温度、原始总线和方向沿 / Synchronized shaft, electrical, thermal and raw bus evidence | 已有示波器和电源，带宽、探头、隔离及吸收能力待核 / Scope and supply available, capabilities unknown |
| 保护 / Safety | 受力夹具、防松、机械限位、封闭罩、两端独立硬件失能、失能后负载不坠落 / Reviewed fixture, retention, stops, guard, independent dual disable and passive retention | 仅可做无载打印适配评审，费用待报价 / Unloaded fit concept only, quote pending |

先登记并批准各器件允许的电压、电流、回灌、温度、速度、角度、扭矩、时长及误差预算。以最严者限制全链，独立审查急停、开罩、掉电、失联与能量隔离。缺额定、校准、夹具审核或 Peter 授权，停在方案阶段。参考 [机械防护](https://www.osha.gov/machine-guarding)和[能量隔离](https://www.osha.gov/control-hazardous-energy)。这些步骤仍需合格人员按所在地和工装复核。

Document and approve voltage, current, regeneration, temperature, speed, angle, torque, duration and uncertainty limits across the chain. Apply the strictest limits. Independently review E-stop, guards, power loss, communications loss and isolation. Missing ratings, calibration, fixture review or Peter's approval block power. See [guarding](https://www.osha.gov/machine-guarding) and [energy isolation](https://www.osha.gov/control-hazardous-energy). Qualified local review is required.

## 3　顺序与停机 / Sequence and stops

1. 断电核实装夹与方向。静态 T = (F − F₀)r sin θ。双向各至少五点，升降和回零三轮，记录迟滞、重复性、角度、偏心、漂移、覆盖因子和扩展不确定度。静态结果只评静态。 / Verify fit unpowered. Use at least five calibration points per direction, ascending, descending and back to zero, three rounds. Record hysteresis, repeatability, alignment, drift, coverage factor and expanded uncertainty. Static evidence is limited to static tests.
2. 获批后先空台证明联锁与失效保护，再单颗空载、方向、行程、死区、指令尾至编码器持续响应延迟。0.16° 或 27 ms 超过任一项即重辨识模型。分别测单颗与三路并发。 / After approval, validate safeguards on the empty fixture first. Check one unloaded device, direction, travel, backlash and command-end to sustained encoder response. Re-identify above 0.16° or 27 ms. Test single and concurrent buses separately.
3. 在每一级审核允许负载，按 W14 在获批范围内分段复现，覆盖边界、内部、正反转和制动。先一颗跑通，随后同批至少三颗，每点每颗三次，取最差。波形使用机械关节角和加载反力，禁止双端同时强制位置。参考文件无设备命令。 / Review every load stage under W14, including boundaries, interior, drive and brake in each direction. Pilot one unit, then at least three same-lot units with three repeats per point. Use the worst lower bound. Control position on one end only. Profiles contain mechanical references, no device commands.
4. 全段 RMS 配合实际启停、计划最长连续工作和冷却周期。分别覆盖额定及整机最低批准端电压和冷热状态。最后连续两个五分钟窗口各升温不足 1 °C 只作热稳初筛，仍须满足材料及批次限值。冷却后复核零位、回差和能力。未知工作周期保持未验。 / Match full-run RMS to actual start, stop, longest duty and cooling. Cover nominal and lowest approved terminal supply under cold and hot conditions. Under 1 °C rise in each of two final five-minute windows is provisional only. Check absolute limits and repeat zero, lash and capacity after cooling. Unknown duty stays open.
5. 超限、松动、异响、通信异常、触发丢失或失控，按获批停机程序立即停止并保留失败证据。不得扫堵转或靠通电保持防坠。 / Stop under the approved procedure for excursions, motion faults, loosening, noise, lost links or triggers. Retain failures. No stall sweep or powered-only retention.

## 4　证据与复核 / Evidence

每次单独建目录。填写 record.json 的字符串值，原始波形、标定证书和总线帧在同目录使用不同文件，分别记录 SHA-256。reference 使用表内相对路径。原始采样至少 2 kHz，保留原件，经过带宽及抗混叠复核后统一到 2 kHz 分析副本，温度另留原始时间戳。from_cursor_us 相对事件游标，保留负值，每 500 µs 一点，程序按共同触发每两点比较 1 kHz 参考，禁止事后平移。按预先批准的跟踪误差、保护值与不确定度核对。授权和证书真伪、闭环带宽、热稳、端电压尖峰、三次重复及负载范围仍须人工签核。

Use a separate folder per run. Fill record.json with strings. Store distinct wave, calibration and raw frames in that folder with SHA-256. Use the indexed relative reference. Keep originals at ≥2 kHz plus timestamped temperature. After bandwidth and anti-alias review provide a synchronized 2 kHz analysis copy. Signed cursor time is in µs at 500 µs increments. Compare every second sample to 1 kHz references without post hoc shifts. Review limits and error budgets before testing. File integrity does not authenticate evidence. Review certificates, approvals, bandwidth, thermal stability, spikes, repeats and coverage manually.

`python intake.py /path/to/run` 最多返回 WAVE_REVIEW_ONLY。实测更新驱动上限、速度曲线、供电、回差与延迟后复验相关侧推及全组。 / At most WAVE_REVIEW_ONLY. Apply measured caps, speed curves, supply, lash and delay before rechecking affected pushes and the full set.

`python repeat.py repeat-sheet.csv` 复核每颗、每环境完整三次复测表，附件与表同目录，记录由审核者填写 REVIEWED。校准、原始证据及环境条件均须人工复查。缺方向、缺重复、重复引用同一次数据、型号冲突、扣减后不足等均需拦截。 / Use one sheet per unit and environment with raw files alongside. Only reviewers may enter REVIEWED. Missing directions, missing or duplicated repetitions, model conflicts and shortfalls block document review. Independently inspect raw evidence and calibration.
