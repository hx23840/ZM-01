"""W11 reproducible force, terrain and uncertainty matrices."""

from platform_test import evaluate, ROOT, shove
import sys, argparse

sys.path.insert(0, str(ROOT.parent / "W10"))
from run import cases as previous
from concurrent.futures import ProcessPoolExecutor
import calibration


def cases():
    for c in previous():
        if c["group"] in ("surface", "holdout", "lane", "ridge", "mixed", "combined"):
            yield dict(c, trace=c.get("lane", False) or c.get("trace", False))
        if c["group"] in ("timing", "pulse", "limit"):
            yield c
        if c["name"] in ["holdout_0", "holdout_2", "limit_2_L5", "limit_3_R5"]:
            yield dict(
                c,
                name="w10_" + c["name"],
                reference=True,
                group="reference",
                trace=True,
            )
    for phase, t in [("Shift", 430), ("Swing", 260)]:
        for step in (2, 3):
            for direction in "FB" if phase == "Swing" else "LRFB":
                yield shove(
                    direction,
                    5,
                    phase,
                    t,
                    step,
                    group="extra",
                    name=f"force_{phase}_{step}_{direction}",
                )
    for t in [150, 390, 550]:
        for k in (2, 3):
            for side in "LR":
                yield shove(
                    side,
                    5,
                    delay=t,
                    step=k,
                    group="boundary",
                    name=f"edge_{t}_{k}_{side}",
                    trace=True,
                )
    for t in (150, 390):
        for k, side in ((2, "L"), (3, "R")):
            yield shove(
                side,
                5,
                delay=t,
                step=k,
                group="slow",
                name=f"slow_{t}_{k}_{side}",
                balance=dict(catch=False),
                trace=True,
            )
            for rep in (11, 23, 47, 83, 101, 137, 201, 289, 307, 401, 503, 607):
                yield shove(
                    side,
                    5,
                    delay=t,
                    step=k,
                    group="stress",
                    name=f"stress_{t}_{k}_{side}_{rep}",
                    errors="joint",
                    rep=rep,
                )
    yield shove(
        "R",
        5,
        delay=150,
        step=3,
        group="cap",
        name="cap7_150_3_R_201",
        errors="joint",
        rep=201,
        balance=dict(catch_cap=7),
    )
    yield shove(
        "R",
        5,
        delay=150,
        step=3,
        group="cap",
        name="cap8_150_3_R_201",
        errors="joint",
        rep=201,
        balance=dict(catch_cap=8),
    )
    yield shove(
        "R",
        5,
        delay=150,
        step=3,
        group="cap",
        name="cap85_150_3_R_201",
        errors="joint",
        rep=201,
        balance=dict(catch_cap=8.5),
    )
    for mode in ("sensor", "motor", "joint"):
        for rep in (11, 23, 47, 83):
            for leg, side in [(2, "L"), (3, "R")]:
                for n in [3, 5]:
                    yield shove(
                        side,
                        n,
                        step=leg,
                        name=f"{mode}_{rep}_{side}{n}",
                        group=mode,
                        errors=mode,
                        rep=rep,
                    )
    for rep in (11, 23, 47, 83):
        for adjusted in (False, True):
            yield dict(
                name=f"align_{rep}_{int(adjusted)}",
                bouts=[12],
                group="trim" if adjusted else "raw",
                errors="joint",
                calibrated=adjusted,
                rep=rep,
                lane=True,
                trace=rep == 11,
            )
        for course in ("holdout_0", "holdout_2"):
            c = next(k for k in previous() if k["name"] == course)
            yield dict(
                c,
                name=f"combined_{rep}_{course}",
                group="terrain_noise",
                errors="joint",
                rep=rep,
                trace=False,
            )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--case", action="append")
    p.add_argument("--group", action="append")
    p.add_argument("--fixture")
    p.add_argument("--workers", type=int, default=4)
    args = p.parse_args()
    table = {c["name"]: c for c in cases()}
    selected = [table[n] for n in args.case] if args.case else list(table.values())
    if args.group:
        selected = [c for c in selected if c["group"] in args.group]
    if not selected:
        p.error("empty selection")
    selected.sort(key=lambda c: -sum(c["bouts"]))
    if args.fixture:
        if not args.case or any(c.get("errors") != "joint" for c in selected):
            p.error("Use --fixture with explicit joint-error cases")
        data = calibration.read(args.fixture)
        for c in selected:
            evaluate(c, False, data)
    elif args.workers == 1 or len(selected) == 1:
        for c in selected:
            evaluate(c)
    else:
        with ProcessPoolExecutor(args.workers) as pool:
            list(pool.map(evaluate, selected))
