"""Replay angular rate residuals from a pinned third-party stationary recording.

The input is intentionally not redistributed. Download the published CSV independently.
"""

import argparse, csv, hashlib, itertools
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from w11_scenarios import cases
from platform_test import evaluate

SOURCE = "https://raw.githubusercontent.com/RobuRishabh/Driver-for-VectorNav-VN-100-Inertial-Measurement-Unit-to-parse-VNYMR/d831d4921b1b0895096abfcfa5b985c0dca35ddd/imu_driver/data/imudata_stationary/imu.csv"
DIGEST = "d5803e58fb1e1ec65c2217d134575167484a918e50340640cf375e12213dcbab"


def extract(path):
    with open(path, encoding="utf-8-sig") as f:
        if f.readline().startswith("Time,"):
            f.seek(0)
            keys = ["Time"] + ["IMU.angular_velocity." + k for k in "xyz"]
            a = np.array(
                [
                    [float(row[k]) for k in keys]
                    for row in itertools.islice(csv.DictReader(f), 5000)
                ]
            )
        else:
            f.seek(0)
            a = np.loadtxt(f, delimiter=",", max_rows=5000)
    if hashlib.sha256(a.astype("<f8").tobytes()).hexdigest() != DIGEST:
        raise ValueError("Not the pinned VN-100 input")
    delta = np.diff(a[500:, 0])
    if min(delta) <= 0 or max(delta) > 0.05:
        raise ValueError("Timestamp gap")
    return a


class Stationary:
    motor = False

    def __init__(self, raw, start):
        self.zero = raw[500:900, 1:].mean(axis=0)
        self.t = raw[start:, 0] - raw[start, 0]
        self.residual = raw[start:, 1:] - self.zero
        self.start = start
        self.n = self.i = 0

    def apply(self, s):
        pass

    def delay(self, base):
        return base

    def feedback(self, load, gyro):
        t = self.n * 0.005
        if t > self.t[-1]:
            raise ValueError("Insufficient source span")
        while self.i + 1 < len(self.t) and self.t[self.i + 1] <= t:
            self.i += 1
        self.n += 1
        return load, gyro + self.residual[self.i]

    def stats(self):
        return dict(
            digest=DIGEST,
            source_start=self.start,
            source_samples=self.i + 1,
            rate_zero=self.zero.tolist(),
            sd_rad_s=self.residual[: self.i + 1].std(axis=0).tolist(),
        )


def replay_cases():
    starts = {
        "limit_2_L5": 900,
        "limit_3_R5": 1700,
        "limit_2_R5": 2500,
        "limit_3_L5": 3300,
        "holdout_0": 900,
        "holdout_2": 1600,
    }
    for c in cases():
        if c["name"] in starts:
            yield dict(
                c,
                group="recorded",
                name="vn_" + c["name"],
                source_start=starts[c["name"]],
                trace=True,
            )


def replay(pair):
    c, path = pair
    return evaluate(c, measured=Stationary(extract(path), c["source_start"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source")
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    with ProcessPoolExecutor(args.workers) as pool:
        list(pool.map(replay, [(c, args.source) for c in replay_cases()]))
