from bench import batch, ridge, shove


def items():
    for j, x in enumerate([135, 115, 145, 125, 165, 105, 155, 110, 120, 130, 140, 150, 160]):
        yield ridge(x, save=x == 135)
        if j < 4:
            yield shove("FLBR"[j], 1, save=True)
    yield ridge(105, name="route", centers=[105, 295, 510, 690], bouts=[30, 6], save=True)
    yield dict(name="level", arm=8, bouts=[50, 6], save=True)


if __name__ == "__main__":
    batch(items())
