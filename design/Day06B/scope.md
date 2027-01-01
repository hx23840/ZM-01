# Day 6B · 开工记录 / Preregistered checks

依据 [Day 6](../Day06/review.md)、[SDS v0.2](../SDS/ZM-01-SDS.md)、[计划 v3.1](../../plan/plan.md)。G1 继续。以下均是离线评审。 / G1 remains open. All checks offline.

| 需求、决定 / Basis | 输入 / Input | 判据和停止条件 / Acceptance | 交付给谁 / Output and consumer |
|---|---|---|---|
| Q02、T02，66 mm 如何避碰 / foot separation | W12 机构、W15 控制器、原始 T02 和 124 组，保持鞋底和髋距 / unchanged hardware | 原 T02 全部通过。另设内部设计目标，T02 左右鞋各部件包络间隙下界 ≥3 mm，按每侧假设误差 1 mm 加 1 mm 剩余量。非实测公差。先试仅摆动脚小幅外移 3、5、7 mm，最小合格改动优先。再核原回归、碰撞、限幅和间隙。失败分列，不能用平地结果替代其他地面。 / T02 plus provisional 3 mm envelope gap from 1 mm per side and 1 mm residual. Compare frozen cases and retain failures. | 机构与步态 / pose logs, margins, reproducible controller and regressions |
| Q03、I02，单颗 C001 如何验 / bench readiness | 十轴 40 个极值、100 格、W14、当前改动 / prior events and changes | 同步原始证据可追溯，分开范围、动态、持续与保护。校验空数据、错型、缺方向、超限和假证据。5% 仅内部初筛。未确认量程、授权、校准与限值不得上电。 / Separate coverage, dynamic, duty and protection. Block incomplete evidence. | 台架 / protocol, fixture, reference traces, intake checks and decision |
| I04，独立总线能否满足周期 / bus | ESP32-S3、1 Mbps、W02 与 W13 读写 / packet assumptions | 比较 10+5 与双腿分路。腿 5 ms、上体 20 ms。计写、读、收发切换、等待、计算、故障超时。单次丢包需在预算内进入禁止更新状态。超限舍弃，不用平均值。实测前仅候选。 / Full timing including timeout, stale data inhibit and deadlines. | 电控 / schedule, timing bounds, fault samples and capture checks |

无采购、上电、打印、固件或发布。/ No purchases, power-up, fabrication, firmware or publication.

## 已知失败后的新增对照 / Bounded follow-up

3 mm 外摆在 saw_120_45、saw_130_35、wave_95_40 超过原 5° 峰值航向门限。落地后 Shift 仍有小间隙。按 3 mm 目标加 0.5 mm 试验余度，比较两条独立路径。A 将两侧脚心参考各外调 1.75 mm，保留原鞋。B 原控制，鞋宽收至 52.5 mm，按对称缩窄更新接触、质量和惯量估计。先试以上三例、平地及高风险侧推，不按地面名称切换。候选必须过原动态判据。若接触变化导致退化则不采用。复用原基准重放补足缺失的 1 ms 间隙和扭矩速度配对。 / The swing-only trial exceeded 5° and left narrow post-touchdown gaps. Pilot symmetrical ±1.75 mm stance targets versus 52.5 mm shoes (3 mm plus 0.5 mm exploration allowance). Preserve dynamics gates. Pair W15 baseline replays for missing per-ms clearance and loads. No case-name tuning.

## 侧推复查 / Lateral recovery

仅加站距，原 34 mm 横移参考不变，150 ms 侧推出现 10.301° 倾角及 1 ms 限幅。增加同量的横移补偿 1.75 mm，使支撑侧脚相对髋的参考值在重心转移结束时回到原值。原动稳定性、限幅、间隙均复核。只验证此物理补偿，不按种子选择参数。 / Wider foot references alone caused a 10.301° tilt and 1 ms clipping. Match lateral travel to the added half-spacing to restore the stance-side target at full weight transfer. Keep thresholds and seeds unchanged.

## 航向复核 / Heading check

等量补偿 1.75 mm 时 saw_95_40 峰值航向 5.4021°，原上限 5°。将横向目标增量限定为 3 mm 总需求及其 ±0.5 mm 设计试验余度内的最小可行改动。先复查半侧 1.50 mm 与 1.625 mm，若均不合格，再看 2.00 mm 作为增加一级 0.5 mm 总余度的边界。只在同一失败工况使用这些探索点，最小通过者须重验全组，保持 5° 和间隙门限。 / The 1.75 mm matched adjustment missed the 5° lane heading gate on saw_95_40. Screen 1.50 and 1.625 mm per side, then at most 2.00 if neither passes. Require a full independent-case comparison for the smallest passing option. Do not relax either gate.

## 保留原横偏限值 / Preserve lane offset gate

1.50 mm 通过单项航向检查，却在 trimmed_combined_83_holdout_2 横偏 11.405 mm，超出 10 mm。仅复查已通过航向检查的另一个 1.625 mm 等量补偿候选。两者均用固定参数，不按场景切换。全量验证后停止，不以步数抵扣失败。 / The 1.50 mm variant exceeded 10 mm lateral drift. Check the remaining 1.625 mm heading-qualified setting, fixed across all runs. Stop after the comparison. Do not substitute step counts for the gate.

## 几何漏项复核 / Geometry coverage

鞋缘 16 对未显式包含脚踝电机、端子和紧固件，离散点也未覆盖间隔。复用 T02 已存 q，每脚四个鞋件加其余脚部刚体零件的联合包围盒，检查 5 × 5 对。按两采样点之间的关节角线性插值，用转轴至最远点的长度和约束边缘移动上界，若区间下界仍 ≥3 mm 才标记可证。不能据此外推真实连续运动。 / Reuse T02 poses, enclose every remaining ankle part in a fifth box per foot. Certify the 3 mm screen for linear joint interpolation only via a path-length bound, separate from recorded samples and physical motion.

## 结项回填 / Closeout

| 项目 / Item | 实际与决定 / Evidence and decision |
|---|---|
| Q02 | [T02](midpoint-t02.csv) 1.625 mm 脚位与横移同步补偿，鞋面组最小网格距离 4.129 mm，线性插值下界 3.749 mm。[124 组逐案对照](paired.csv)和[失败记录](exceptions.csv)交机构与步态。保留 66 mm，步态替换暂停。 / Mesh minimum 4.129 mm, interpolation bound 3.749 mm. Keep 66 mm. Hold controller adoption pending regression resolution and M5 measurements. |
| Q03 / I02 | [三版需求](changes.csv)、[覆盖](coverage.csv)、[操作与停止](BENCH.md)交台架。0 颗实测。 / Three demand sets to fixture review, zero measured units, hardware hold. |
| I04 | [并发预算](deadlines.csv)与[分路和采集](BUS.md)交电控。200 µs 假设下 4.02 ms，剩 0.98 ms。只选测量候选。 / 4.02 ms worst timeout at assumed 200 µs overhead. Capture candidate only. |

[总评 / Review](README.md) · [English](README.en.md) · [审计 / Audit](verification.csv) · [复现 / Replay](RUN.md)
