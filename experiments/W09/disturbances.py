"""Predeclared force cases. The perturbation lives in the test harness, never in Walker."""
from bench import batch, ridge, shove


def cases():
    for n in [3, 5]:
        for label in "RBLF":
            yield shove(label, n, save=True)
    for label in "FBLR":
        yield shove(label, 3, "Shift", 430, save=True)
    for label in "FBLR":
        yield shove(label, 3, step=3, name="mirror_" + label)
    for label in "FBLR":
        yield shove(
            label,
            1,
            mode="ridge",
            height=2,
            centers=[135],
            bouts=[12],
            name="mixed_" + label,
            save=True,
        )


if __name__ == "__main__":
    batch(cases(), 3)
