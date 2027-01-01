# I04 · 独立总线 / Independent actuator buses

[端口表 / Ports](ports.csv) · [全预算 / Budgets](budgets.csv) · [逐帧时序 / Transactions](transactions.csv) · [三路截止时间 / Deadlines](deadlines.csv) · [采集空表 / Capture](capture-blank.csv) · [失效测试 / Tests](interlock-tests.csv)
![三路最晚超时 / Latest timeout](schedule.png)


**保留 5＋5＋5 作为上板量测候选。** 采用 [ESP32-S3 的三个硬件 UART](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/uart.html)，每路独立半双工收发器、独立方向控制和线束。UART1 左腿、UART2 右腿、UART0 上体，ID 仅提案。每路 5 轴，10 个 C001 腿轴与 5 个 C018 上体轴分开。三路同周期并行启动，先保留 W15 的上体 5 ms 目标刷新。20 ms 对照每四拍刷新，忙拍预算相同，降低上体频率前重验摆臂与侧推。UART0 启动和调试输出须与执行器隔离，复位时硬件默认断开发送，核实具体板的下载电路、引脚、电平、方向和上电波形前禁接。若只有两路可用，返回架构评审。

**Shortlist three separate five-axis links for measurement.** Use one independently gated half-duplex interface per [ESP32-S3 UART](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/uart.html). UART1 left, UART2 right, UART0 torso. IDs are proposals. Keep the ten C001 legs separate from the five C018 upper axes. Start all links concurrently. Prefer 5 ms for all axes to preserve W15 arm timing. A 20 ms upper link runs every fourth tick with the same busiest tick. Recheck arm compensation and pushes before changing rate. Keep UART0 isolated during boot, programming and logging. Require hardware TX isolation through reset and board-specific pin, voltage, direction and startup checks. Reopen the design if only two ports are usable.

## 时序 / Timing

继承 [W02](../../experiments/W02/bus.py) 与 [W13](../../experiments/W13/sts_read.py)。假设 1 Mbps、8N1，每字节 10 µs。广播同步写 8＋8N 字节，无应答。每轴顺序读寄存器 56 起 15 字节，8 字节请求、21 字节回复。单轴额外 h 包含方向切换、等待、间隙和服务排队。超时从请求尾到完整回复限 1000 µs，含换向，首个超时即终止该路，本周期不重试。共享的 500 µs 是三路最坏启动偏差、IMU、足底、校验、控制、故障锁存和排队的合计预算，尚未测量，不能重复抵扣。

[W02](../../experiments/W02/bus.py) and [W13](../../experiments/W13/sts_read.py) assumptions are 1 Mbps 8N1 at 10 µs per byte, unacknowledged 8 + 8N byte group writes and sequential 8 + 21 byte reads of 15 bytes from address 56. Per-reply h covers direction, waiting, gaps and servicing. From request end allow 1000 µs inclusive of turnaround for a complete reply. Abort that lane at the first timeout. No retry this tick. The shared, unmeasured 500 µs envelope covers launch skew, IMU, feet, parsing, control, fault latching and remaining queueing across all three links. Take the maximum lane time plus this envelope once.

| 拓扑 / Layout | h µs | 正常 / Normal µs | 最迟单丢包 / Last loss µs | 5 ms |
|---|---:|---:|---:|---|
| 15 | 0 | 6130 | 6920 | Reject |
| 10 + 5 | 50 | 4780 | 5520 | Reject |
| 10 + 5 | 200 | 6280 | 6870 | Reject |
| 5 + 5 + 5 | 200 | 3430 | 4020 | Model only |
| 5 + 5 + 5 | 500 | 4930 | 5220 | Reject |

每路正常 480＋5×(290＋h)，最晚丢包 480＋4×(290＋h)＋80＋1000。计入共享预留后 h 上界 445 µs，此时零裕量，不能作为实测目标。200 µs 假设下最差尚余 980 µs。上拍反馈供下一拍决策，单路顺序读首尾完成时间相差 1960 µs，按轴保留时间戳。姿态反馈以实际采样时刻记录。全写可能已送达，故障只能禁止新运动更新。锁存后即使通信恢复也要静止、人工确认、新会话及启动隔离检查。单线短路、旧目标保持、独立失能及实际停机时间另验。

Each link costs 480 + 5 × (290 + h) normally or 480 + 4 × (290 + h) + 80 + 1000 on the last loss. With the guard, h = 445 µs exhausts the deadline. At 200 µs overhead the worst margin is 980 µs. Use the previous tick for decisions. Timestamp each axis because first and last feedback differ by 1960 µs. Timestamp attitude at acquisition. A prior write may already have reached the servo. Inhibit new motion updates, latch across valid replies and require stationary manual rearm, boot isolation and a new session. Test electrical shorts, held targets, independent disable and physical stopping separately.

## 抓包验收 / Capture review

1. 在获得授权的无驱动环境下，用共同触发记录各路 TX、RX、方向、任务开始和完成、IMU、足底及锁存沿。保存原始帧和解码文件，核对 48 字节组写、ID、无回显、校验和与状态。每周期一份空表副本，时间从共同周期起点计，单位 µs，终点覆盖最终控制决策。 / With approval and actuators disabled, capture raw TX/RX, direction, task boundaries, IMU, feet and inhibit edges on one clock. Check the 48-byte group write, IDs, echo, checksum and status. Use one CSV per cycle with µs from shared start through the decision.
2. 重负荷下覆盖三路并发、20 ms 重合拍、启动、复位、逐轴断帧及晚回。比较最大值及测量误差，任何过期、混帧或周期越界均拒绝。核实故障锁存沿早于下一写入，不把测试例数当作最坏时限证明。 / Stress concurrency, upper ticks, boot, reset, each dropped reply and late frames. Review maxima with uncertainty. Reject stale, mixed or late cycles. Verify the inhibit edge precedes the next write. Captures alone cannot prove a hard bound.
3. `python bus.py capture-synthetic.csv` 只审核单拍反馈时序和帧结构。写入有效位、传感器新鲜度及实际故障沿须另核原始记录。[状态机](interlock.py)仅在内存中验证，不含固件。25 ms 模型延迟须用独立编码器复核。 / This command checks one decoded tick. Audit write validity, sensor freshness and physical fault edges independently. The [state model](interlock.py) runs in memory. Re-identify the 25 ms model delay with an external encoder.

[离线判例 / Synthetic checks](bus-tests.csv) · [合成帧 / Synthetic frames](capture-synthetic.csv)
