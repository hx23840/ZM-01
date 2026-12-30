"""Use a separate, completed flat-floor calibration lap as a track trim.
The test course is never used to derive the correction.
"""

import json, argparse
from concurrent.futures import ProcessPoolExecutor
from w11_scenarios import cases
from platform_test import OUT, evaluate


def corrected():
    for c in cases():
        if c["group"] != "terrain_noise":
            continue
        name = f"align_{c['rep']}_1"
        ref = json.loads((OUT / (name + ".json")).read_text())
        assert ref["pass"] and ref["settings"]["group"] == "trim"
        assert ref["settings"]["rep"] == c["rep"] and "profile" not in ref["settings"]
        mm = round(ref["y_mm"])
        yield dict(
            c,
            name="trimmed_" + c["name"],
            group="aligned",
            alignment=name,
            balance=dict(drift=mm / ref["valid"]),
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--workers", type=int, default=3)
    a = p.parse_args()
    with ProcessPoolExecutor(a.workers) as pool:
        list(pool.map(evaluate, corrected()))
