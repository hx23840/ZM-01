"""Named W10 regression and challenge cases. Run from any directory."""

from trials import run, ridge, shove
import argparse
from concurrent.futures import ProcessPoolExecutor

PROFILES = {
    "wave": [0, 1, 2, 1, 0, -1, -2, -1, 0, 1, 2, 1, 0],
    "varied": [0, -1, -2, 0, 1, 2, 1, 0, -2, -1, 1, 2, 0],
    "saw": [0, 2, 0, -2, 0, 2, 0, -2, 0, 2, 0, -2, 0],
}


def field(key, x, dx, **kw):
    return dict(
        dict(
            name=f"{key}_{x}_{dx}",
            group="surface",
            start=x,
            dx=dx,
            profile=PROFILES[key],
            bouts=[26, 6],
            lane=True,
        ),
        **kw,
    )


def cases():
    for x, dx in [(95, 40), (130, 35)]:
        yield field(
            "saw",
            x,
            dx,
            group="ablation",
            name=f"no_impact_{dx}",
            tune=dict(impact=0.0),
        )
    for tag, extra in [("w09_", dict(old=True)), ("", {})]:
        yield ridge(
            135,
            name=tag + "double",
            group="baseline" if tag else "lane",
            centers=[135, 585],
            bouts=[28, 6],
            lane=True,
            trace=True,
            **extra,
        )
        for step, side in [(2, "L"), (3, "R")]:
            if tag:
                yield shove(
                    side,
                    3,
                    step=step,
                    name=tag + side + "3",
                    group="baseline",
                    trace=True,
                    **extra,
                )
    yield dict(name="level", group="lane", bouts=[50, 6], lane=True, trace=True)
    yield ridge(
        105,
        name="four",
        group="lane",
        centers=[105, 295, 510, 690],
        bouts=[30, 6],
        lane=True,
        trace=True,
    )
    yield ridge(
        135,
        name="no_steering",
        group="ablation",
        centers=[135, 585],
        bouts=[28, 6],
        lane=True,
        tune=dict(heading=0, track=0),
    )
    for x in range(105, 166, 5):
        yield ridge(x, group="ridge")
    for key in PROFILES:
        for x, dx in [(95, 40), (120, 45), (130, 35)]:
            yield field(key, x, dx, trace=x == 120)
    yield field(
        "wave", 120, 45, name="w09_wave", old=True, group="baseline", trace=True
    )
    for j in range(3):
        vals = [
            [0, 1, 2, 0, -1, -2, -1, 1, 0, 2, 1, -1, 0],
            [0, -1, 1, 2, 1, -1, -2, 0, -1, 1, 2, 1, 0],
            [0, -2, -1, 1, 2, 0, -1, 1, 0, -2, -1, 1, 0],
        ][j]
        yield field(
            "wave",
            104 + j * 7,
            37 + j * 3,
            name=f"holdout_{j}",
            group="holdout",
            profile=vals,
            trace=True,
        )
    for phase, delay in [("Shift", 430), ("Swing", 260)]:
        for k in (2, 3):
            for direction in "LRFB":
                for n in (1, 2, 3):
                    yield shove(
                        direction,
                        n,
                        phase,
                        delay,
                        k,
                        group="pulse",
                        name=f"{phase}_{k}_{direction}{n}",
                        trace=n == 3 and direction in "LR",
                    )
    for d in [150, 200, 320, 390, 480, 550]:
        for k in [2, 3]:
            for side in "LR":
                yield shove(
                    side,
                    3,
                    delay=d,
                    step=k,
                    name=f"time_{d}_{k}_{side}",
                    group="timing",
                    trace=d == 150 and (k, side) in [(2, "L"), (3, "R")],
                )
    for n in (4, 5):
        for k in (2, 3):
            for side in "LR":
                yield shove(
                    side,
                    n,
                    step=k,
                    name=f"limit_{k}_{side}{n}",
                    group="limit",
                    trace=side == "R" and k == 3,
                )
    for n in (1, 2):
        for side in "LRFB":
            yield shove(
                side,
                n,
                mode="ridge",
                centers=[135],
                height=2,
                bouts=[12],
                name=f"mixed_{side}{n}",
                group="mixed",
            )
    for side in "LR":
        for k in (2, 3):
            yield shove(
                side,
                2,
                step=k,
                profile=PROFILES["wave"],
                start=120,
                dx=45,
                bouts=[26, 6],
                name=f"rolling_{k}_{side}",
                group="combined",
                trace=True,
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", action="append")
    parser.add_argument("--group", action="append")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    table = {c["name"]: c for c in cases()}
    chosen = [table[k] for k in args.case] if args.case else list(table.values())
    if args.group:
        chosen = [c for c in chosen if c["group"] in args.group]
    if not chosen:
        parser.error("Empty selection")
    chosen.sort(key=lambda c: -sum(c["bouts"]))
    if args.workers == 1 or len(chosen) == 1:
        for c in chosen:
            run(c)
    else:
        with ProcessPoolExecutor(args.workers) as pool:
            list(pool.map(run, chosen))
