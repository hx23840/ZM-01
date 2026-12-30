"""Regenerate every trial or one case by its name. Each case starts from the same free base."""
import argparse
from bench import batch, simulate, shove
import primary, comparisons, disturbances, limits


def cases():
    yield from primary.items()
    yield from comparisons.cases()
    yield from disturbances.cases()
    yield from limits.cases()
    for h, b in [(0, 12), (0, 16), (5, 12)]:
        for step in (2, 3):
            for load in (2, 3):
                yield shove(
                    "B",
                    load,
                    step=step,
                    policy={"raise_mm": h, "bias_mm": b},
                    name=f"posture_{b}_{h}_{step}_{load}",
                )
    for label in "FBLR":
        yield shove(
            label, 2, mode="ridge", height=2, centers=[135], bouts=[12], name="combined_" + label
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--case", action="append")
    args = parser.parse_args()
    table = {c["name"]: c for c in cases()}
    chosen = [table[n] for n in args.case] if args.case else list(table.values())
    chosen.sort(key=lambda c: -sum(c["bouts"]))
    if args.workers == 1 or len(chosen) == 1:
        for c in chosen:
            simulate(c)
    else:
        batch(chosen, args.workers)
