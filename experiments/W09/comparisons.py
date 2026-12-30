from bench import batch, ridge, shove


def cases():
    yield ridge(135, name="autonomy", centers=[135, 585], bouts=[28, 6], save=True)
    for x in [115, 135]:
        yield ridge(
            x, name=f"previous_{x}", baseline=True, gait=[900, 780, 36, 32, 14], roll_damping=0.05
        )
        yield ridge(x, name=f"fixed_{x}", policy={"switching": False})
        yield ridge(x, name=f"unbiased_{x}", policy={"bias_mm": 0})
    yield dict(name="quiet", arm=8, bouts=[6], save=True)
    for x in [107, 127, 147, 167]:
        yield ridge(x, name=f"unseen_{x}", width=12, bouts=[12])
    for key, v in [
        ("height", 1),
        ("height", 1.5),
        ("height", 2.5),
        ("height", 3),
        ("mu", 0.55),
        ("seed", 11),
        ("extra", 100),
    ]:
        yield ridge(135, name="sens_" + key + str(v), bouts=[12], **{key: v})


if __name__ == "__main__":
    batch(cases(), 2)
