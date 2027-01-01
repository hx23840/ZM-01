# ZM-01 • Day 6 | How much space do the feet need?

[Final review](Day06D/README.en.md) · [中文结论](Day06D/README.md) · [124 cases](Day06D/matched.csv) · [1,860 joint-case minima](Day06D/all-axes.csv) · [Release files](https://github.com/hx23840/ZM-01/releases/tag/day6)

The Day 5 gait finished all 124 walking runs. Then I checked whether the shoes would have room for assembly error. In a separate flat-ground test, the closest simulated sole meshes were **0.996 mm** apart. Moving just the foot targets outward by 1.75 mm per side cleared the provisional gap screen, but **34 runs failed the walking checks**.

I kept the 66 mm hips, paired a 1.625 mm outward shift per foot with an equal increase in lateral body transfer, and revisited drift correction, lift and support-leg feedback. The final controller completed 1,372 steps across the same 124 simulations. The minimum sampled shoe clearance lower bound across the suite rose from **0.132 to 3.340 mm**. Those minima occur on different runs. The separate flat-ground mesh gap rose to **4.129 mm**.

The Day 5 right knee case (side push, 1237) improved from 4.61% to 18.75% simulated torque reserve. A different rearward push now sets the floor at **5.0615%**. My internal screen is 5%. Physical torque, timing and assembly tolerances remain unverified. G1 remains open.

[Watch the 44 s silent replay with English captions · 英文字幕仿真回放](Day06D/Walk.mp4)

![Flat-ground sole meshes and gap bounds](Day06D/Flat.png)

The foot views show the recorded angles at 31.130 s in the pelvis frame. The mesh distances shown are each run’s minima. The curves below show the corresponding lower bounds from the shoe envelopes. / 同帧画面为 31.130 秒的固定骨盆视角。两个鞋底网格距离为各自整段最低值，下方曲线为包络间隙下界。

## Evidence in order / 按阶段阅读

| Stage | English | 中文 | Data |
|---|---|---|---|
| Geometry & interfaces | [66 vs 80 mm](Day06/review.en.md) | [安装与走线](Day06/review.md) | [Fit](Day06/pelvis.csv) |
| Foot placement | [Six comparisons](Day06B/README.en.md) | [对照试验](Day06B/README.md) | [Failures](Day06B/failures.csv) |
| Tracking & push recovery | [Three misses](Day06C/README.en.md) | [横偏与抗扰](Day06C/README.md) | [Step four](Day06C/step4.csv) |
| Torque reserve | [Final controller](Day06D/README.en.md) | [最终复验](Day06D/README.md) | [Method](Day06D/METHOD.md) |
| Measurement plan | [Servo bench](Day06B/BENCH.md) | [独立总线](Day06B/BUS.md) | [Updated coverage](Day06D/coverage.csv) |

## Reproduce / 复现

Download **ZM-01-Day06D-124.zip** and **SHA256SUMS.txt** from the [Day 6 release](https://github.com/hx23840/ZM-01/releases/tag/day6). Extract into its own directory and follow [RUN](Day06D/RUN.md). The archive includes the dependencies list, code, results and motion data. Large waveforms, NPZ traces and intermediate outputs live in release assets. The earlier archives preserve each stage separately. Use the matching archive for each stage’s checksums.

    grep '  ZM-01-Day06D-124.zip$' SHA256SUMS.txt | shasum -a 256 -c -
    unzip ZM-01-Day06D-124.zip -d day6-replay
    cd day6-replay
    shasum -a 256 -c design/Day06D/SHA256SUMS

原步态能走完 124 组，但独立平地试验中两脚鞋底网格最近仅 0.996 mm。每脚目标单独外移 1.75 mm 后，34 组步行失败。保留 66 mm 髋距，让脚位与身体横移配合，再处理横偏、抬脚和承重关节反馈。最终 124 组共 1,372 步，整批采样间隙下界从 0.132 提到 3.340 mm，两次最小值来自不同工况。独立平地鞋底网格最小距离增至 4.129 mm。昨天侧推的右膝余量从 4.61% 提高到 18.75%，本轮最差换成后推，仅 5.0615%。仿真通过内部筛查，G1 仍开放。

从上方 Release 下载 6D 压缩包和校验文件，独立解压后按包内 RUN.md 复核。早期版本各自解压，勿混用校验清单。仓库保留可浏览的代码、记录和评审，大型波形及原始轨迹在发布包内。
