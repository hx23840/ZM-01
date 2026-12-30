"""Recheck records and optional deterministic reruns without changing their contents."""

import json, csv, argparse
from w11_scenarios import cases as regular
from realgyro import replay_cases, Stationary, extract, DIGEST


def cases():
    yield from regular()
    yield from replay_cases()
    from alignment import corrected

    yield from corrected()


from platform_test import OUT, evaluate


def read(c):
    return json.loads((OUT / (c["name"] + ".json")).read_text())


def verify(c, r):
    assert r["settings"] == c and abs(r["kg"] - 2.7686502735609593) < 1e-8
    assert len(r["landings"]) + int(r["fault"] == "No touchdown") == len(r["steps"])
    assert r["valid"] == sum(a["ok"] for a in r["steps"])
    assert r["clean"] == (r["ok"] and not r["limit_ms"])
    assert r["slip_mm"] == max([a["slip_mm"] for a in r["steps"]] + [0])
    assert abs(r["yaw_deg"]) <= r["peak_yaw_deg"]
    if r["ok"]:
        assert all(
            s["ok"] and s["drift_mm"] <= 1 and s["min_N"] >= 1 for s in r["stops"]
        )
        assert [s["steps"] for s in r["stops"]] == c["bouts"]
        assert r["valid"] == sum(c["bouts"]) == len(r["steps"])
        assert (
            r["x_mm"] >= 20 * r["valid"]
            and r["stood"]
            and not (r["collision"] or r["fault"] or r["invalid"])
        )
        assert r["tilt_deg"] <= 10 and r["slip_mm"] <= 3
        for i, a in enumerate(r["steps"]):
            assert (
                a["air_ms"] >= 100 and a["advance_mm"] >= 10 and a["leg"] == "LR"[i % 2]
            )
    ok = r["clean"]
    if "past_mm" in r:
        expected = (
            (
                {"approach", "exit"}
                | {"panel" + str(i) for i in range(len(c["profile"]) - 1)}
            )
            if "profile" in c
            else {"ridge" + (str(i) if i else "") for i in range(len(c["centers"]))}
        )
        assert r["ridge_contact"] == (expected == set(r["contacts"]))
        ok = ok and r["ridge_contact"] and r["past_mm"] > 0
    if "pulse" in c:
        _, k, _, fx, fy, ms = c["pulse"]
        ok = (
            ok
            and r["force_ms"] == ms
            and r["recovery_ms"] is not None
            and 100 <= r["recovery_ms"] <= 2500
            and r["valid"] >= k + 3
        )
    assert ok == r["walk_ok"]
    if c.get("lane"):
        ok = (
            ok
            and abs(r["y_mm"]) <= 10
            and abs(r["yaw_deg"]) <= 1
            and r["peak_yaw_deg"] <= 5
            and r["max_mid_mm"] <= 15
        )
    assert ok == r["pass"]
    if c.get("trace"):
        with (OUT / (c["name"] + ".csv")).open() as f:
            rows = list(csv.DictReader(f))
        assert all(int(row["ms"]) == (i + 1) * 20 for i, row in enumerate(rows))
        if "pulse" in c:
            pushes = [a for a in rows if float(a["fx_N"]) or float(a["fy_N"])]
            assert len(pushes) == r["force_ms"] // 20 and all(
                float(a["fx_N"]) == fx and float(a["fy_N"]) == fy for a in pushes
            )
    if "errors" in c:
        dev = r["deviations"]
        assert dev["calibrated"] == c.get("calibrated", True)
        if c["errors"] != "sensor":
            assert dev["delays"] == [23, 27]
            for field in ("torque_ratio", "speed_ratio", "kp_ratio", "kd_ratio"):
                assert len(dev[field]) == 15 and all(
                    0.95 <= v <= 1.05 for v in dev[field]
                )
        else:
            assert dev["delays"] == [25, 25]
    if c["group"] in ("boundary", "stress", "cap", "slow"):
        _, step, when, _, fy, _ = c["pulse"]
        outward = (step == 2 and fy > 0) or (step == 3 and fy < 0)
        triggered = r.get("catches", [])
        expected = c["group"] != "slow" and when in (150, 390) and outward
        assert len(triggered) == int(expected)
        if triggered:
            ms, leg, phase = triggered[0]
            assert leg == step % 2 and r["start_ms"] < ms < r["start_ms"] + 200
            assert when < phase < when + 205
    if "source_start" in c:
        dev = r["deviations"]
        assert dev["digest"] == DIGEST and dev["source_start"] == c["source_start"]
        assert dev["source_samples"] > 1
    return r


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--repeat", action="append", default=[])
    p.add_argument("--source")
    a = p.parse_args()
    items = list(cases())
    table = {c["name"]: c for c in items}
    assert len(table) == len(items)
    for c in items:
        try:
            verify(c, read(c))
        except AssertionError:
            print("Failed:", c["name"])
            raise
    for name in a.repeat:
        c = table[name]
        stream = None
        if "source_start" in c:
            if not a.source:
                p.error("Recorded repeats need --source")
            stream = Stationary(extract(a.source), c["source_start"])
        assert read(c) == evaluate(c, False, stream), name
    print("Consistent", len(items), "repeated", len(a.repeat))
