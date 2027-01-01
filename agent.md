# ZM-01 研发与交接规则 / Engineering and handoff rules

## 每项研发任务必须先回答五个问题

从下游需要做的决定倒推本次工作。开工前把下表写入对应任务记录，结束时回填实际值、证据路径和评审决定。可以沿用已有的验证矩阵，不重复建文档。

| 必填项 | 最少记录内容 |
| --- | --- |
| 需求依据 | 要做的决定、需求编号、来源文件及版本。注明是项目要求、暂定工程筛查还是外部标准。 |
| 输入参数 | 模型、机构、控制器及数据版本，数值、单位、来源、误差或范围。区分实测、厂商标称、估算和假设。 |
| 验收标准 | 试验条件、工况范围、指标定义、阈值与依据、采样方式、失败和停止条件。先定再跑。 |
| 输出数据 | 可复现命令、原始记录、同步曲线、单位、最差工况、失败样本及未验证边界。 |
| 下游接收方 | 哪个设计环节使用哪个文件、能做什么决定、缺什么不能决定，改动后需要复验什么。 |

缺项时先补依据。缺实测就标记待测，写清要测什么、为何需要以及怎样改变决策。探索试验注明问题与停止条件，结果不得自动升级为验收标准。禁止用工时、调参轮次、视频或通过数量替代验收。

## 评审与停止规则

- 对照 [总体设计](design/SDS/ZM-01-SDS.md)、[研发计划](plan/plan.md) 和对应版本的验证矩阵。版本冲突必须列明，禁止跨型号、跨工况挪用结论。W15 示例见 [交接报告](design/W15-handoff/README.zh.md) 和 [验证矩阵](design/W15-handoff/matrix.csv)。
- 比较时控制其他变量，保留旧基线，记录失败、改动、代价和同条件复跑结果。明确区分仿真筛查、台架实测和整机验收。交接前逐项核对下游输入范围、单位和时间基准。不同时间的峰值不能拼成同一工作点。
- 判据满足即停止该项。仅在输入版本变化、定位已知失败或发现验收缺项时重开，列出影响范围。新增需求先更新依据与标准。缺实物数据时停止重复仿真，提交有范围、有判据的量测需求。
- 步行优先。按计划依次评审可行性、详细设计与首件、代表关节、单腿、配重双腿、完整上体。真实轴位和驱动能力未确认前不定尺寸或选型。采购、实物试验和对外发布遵从 Peter 的授权范围。
- 工程资料中英文同步。X 内容先读 [发布约定](launch/EDITORIAL.md)，讲清为什么改、AI 对照了哪些记录、如何修改、怎样复验、仍有哪些限制。英文视频静音可读，标出仿真、时间倍率与证据范围。交付素材给 Peter 自行发布，除非另有明确指示。

## English

Work backwards from the decision the next team needs to make. Record these five fields in the task or its existing matrix before starting. Fill in observations, evidence paths and the decision at closeout.

1. **Requirement basis** — Identify the decision, requirement ID, document and revision. Distinguish project requirements, provisional engineering screens and external standards.
2. **Inputs** — Record the model, mechanics, controller and dataset versions, values, units, sources and uncertainty. Separate measurements, vendor ratings, estimates and assumptions.
3. **Acceptance criteria** — Define conditions, case coverage, metrics, justified thresholds, sampling, failure and stop rules before testing.
4. **Outputs** — Provide commands, raw records, synchronized traces, units, worst cases, failures and limits of evidence.
5. **Downstream consumer** — Name the receiving discipline, file, supported decision, blockers and retest triggers.

Resolve missing criteria first. Mark missing measurements explicitly and explain how each will affect the decision. Bound exploratory work. Hours, tuning iterations, video and pass counts do not establish acceptance.

Check the [SDS](design/SDS/ZM-01-SDS.en.md), [plan](plan/plan.en.md) and matching matrix. Log revision conflicts. Preserve the baseline, matched comparisons, failures and tradeoffs. Separate simulation, bench and system acceptance. Verify units, coverage and time alignment. Never pair extrema from different instants as one operating point. See the [W15 example](design/W15-handoff/README.md).

Stop when the stated test is complete. Reopen for changed inputs, known failures or a missed criterion. Define new requirements before new tests. When measurements are missing, specify the required evidence instead of repeating unchanged simulations.

Prioritize walking. Review feasibility, detailed design and first article, representative joint, single leg, ballasted legs and full torso in order. Confirm physical joint geometry and drive response before locking dimensions or selecting hardware. Follow Peter's authorization for purchases, physical testing and publication.

Maintain bilingual engineering documents. Read [EDITORIAL.md](launch/EDITORIAL.md) before drafting X posts. Cover motivation, AI's evidence, intervention, matched tests and remaining limitations. English videos must work muted and identify simulations, replay speeds and evidence scope. Deliver assets for Peter to post unless instructed otherwise.
