from bench import batch, ridge, shove


def cases():
    for j in "BFLR":
        yield shove(j, 2, save=True)
    for phase, delay, step in [("Shift", 430, 2), ("Swing", 260, 3)]:
        for force in [1, 2]:
            for label in "BFLR":
                yield shove(
                    label, force, phase, delay, step, name=f"confirm_{phase}_{step}_{label}{force}"
                )
    for k in [0.02, -0.02, 0.05]:
        yield shove("B", 3, policy={"pitch_gain": k}, name=f"gain_{k}")


if __name__ == "__main__":
    batch(cases(), 3)
