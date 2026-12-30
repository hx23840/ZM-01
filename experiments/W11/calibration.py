"""200 Hz fixture data, raw minus reference in SI. Import only recorded numbers."""

import numpy as np
import csv, json, sys

HEADER = ["gx", "gy", "gz", "left_N", "right_N"] + [f"axis_{i}_rad" for i in range(15)]


def fit(samples):
    x = np.asarray(samples, dtype=float)
    if x.ndim != 2 or x.shape[1] != 20 or x.shape[0] < 400 or not np.isfinite(x).all():
        raise ValueError("Need >=400 finite residual samples for all 20 channels")
    # Static jig. Reject a moving sensor or inconsistent alignment.
    if np.max(np.std(x[:, :3], axis=0)) > 0.05 or np.max(np.abs(x[:, 5:])) > 0.05:
        raise ValueError("Check motion, units and fixture alignment")
    means = x.mean(axis=0)
    return dict(count=len(x), zero=means.tolist(), std=x.std(axis=0, ddof=1).tolist())


def read(path):
    with open(path, encoding="utf-8-sig") as f:
        r = csv.reader(f)
        if next(r) != HEADER:
            raise ValueError("Unexpected CSV columns")
        a = np.asarray(list(r), dtype=float)
        if len(a) < 2400:
            raise ValueError("Need 2000 identification and >=400 validation samples")
        return dict(calibration=fit(a[:2000]), validation=fit(a[2000:]))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("python calibration.py stationary.csv")
    print(json.dumps(read(sys.argv[1]), indent=2, allow_nan=False))
