"""Cross-check the stored records. Optionally rerun a selected case without overwriting results."""
import argparse, csv, json
from run import cases
from bench import simulate, OUT


def stored(name):
    return json.loads((OUT / (name + ".json")).read_text())


def expected(r):
    c = r["settings"]
    assert r["valid"] == sum(t["ok"] for t in r["steps"])
    assert r["clean"] == (r["ok"] and r["limit_ms"] == 0)
    if r["ok"]:
        assert r["valid"] == sum(c["bouts"]) == len(r["steps"]) and r["stood"]
        assert r["max_slip_mm"] <= 3 and r["tilt_deg"] <= 10 and not r["invalid"]
        assert not r["collision"] and not r["fault"]
        assert [t["steps"] for t in r["stops"]] == c["bouts"]
        assert all(t["ok"] and t["drift_mm"] <= 1 and t["min_N"] >= 1 for t in r["stops"])
        for i, t in enumerate(r["steps"]):
            assert t["leg"] == "LR"[i % 2] and t["advance_mm"] >= 10 and t["air_ms"] >= 100
    good = r["clean"]
    if c.get("centers"):
        assert r["ridge_contact"] == (len(r["first_contact_ms"]) == len(c["centers"]))
        good = good and r["ridge_contact"] and r["past_mm"] > 0
    if "pulse" in c:
        _, step, _, fx, fy, dur = c["pulse"]
        good = (
            good
            and r["force_ms"] == dur
            and r["recovery_ms"] is not None
            and 100 <= r["recovery_ms"] <= 2500
            and r["valid"] >= step + 3
        )
        if c.get("save") and r["start_ms"] is not None:
            with (OUT / (c["name"] + ".csv")).open() as f:
                pushed = [z for z in csv.DictReader(f) if float(z["fx_N"]) or float(z["fy_N"])]
            assert len(pushed) == dur // 20 and all(
                [float(z["fx_N"]), float(z["fy_N"])] == [fx, fy] for z in pushed
            )
    assert good == r["pass"], c
    short = False
    changes = {e["step"]: e for e in r["modes"]}
    assert len(changes) == len(r["modes"])
    for h in r["history"]:
        assert h["short"] == short and h["settle_ms"] <= 500
        if h["step"] in changes:
            e = changes[h["step"]]
            short = not short
            assert short == (e["to"] == "short")
            assert e["alert"] if short else e["quiet"] >= 3
    return good


def summary():
    if not __debug__:
        raise RuntimeError("Assertions required")
    catalog = list(cases())
    assert len(catalog) == len({c["name"] for c in catalog}) == 97
    table = {}
    for c in catalog:
        r = stored(c["name"])
        assert r["settings"] == c
        expected(r)
        table[c["name"]] = r
    keys = "valid x_mm lateral_mm max_slip_mm tilt_deg peak_Nm limit_ms ridge_contact past_mm start_ms force_ms recovery_ms clean pass fault".split()
    with (OUT / "summary.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "name",
                "centers_mm",
                "height_mm",
                "width_mm",
                "bouts",
                "pulse",
                "policy",
                "transitions",
            ]
            + keys
        )
        for k, r in sorted(table.items()):
            cfg = r["settings"]
            w.writerow(
                [
                    k,
                    cfg.get("centers", ""),
                    cfg.get("height", ""),
                    cfg.get("width", 10) if cfg.get("centers") else "",
                    cfg["bouts"],
                    cfg.get("pulse", ""),
                    cfg.get("policy", "W08" if cfg.get("baseline") else "W09"),
                    " ".join(str(e["step"]) + "-" + e["to"] for e in r["modes"]),
                ]
                + [r.get(t, "") for t in keys]
            )
    print(len(table), "records cross-checked")
    for tag in ["ridge_", "unseen_", "force_", "confirm_", "mixed_", "combined_"]:
        a = [r for k, r in table.items() if k.startswith(tag)]
        print(tag, sum(r["pass"] for r in a), "/", len(a))
    return table


def repeat(name):
    previous = stored(name)
    row = simulate(previous["settings"], write=False)
    assert (
        row["valid"] == previous["valid"]
        and row["pass"] == previous["pass"]
        and row["modes"] == previous["modes"]
    )
    assert (
        abs(row["x_mm"] - previous["x_mm"]) < 0.2
        and abs(row["peak_Nm"] - previous["peak_Nm"]) < 0.003
    )
    assert row.get("recovery_ms") == previous.get("recovery_ms")
    print("Repeat OK", name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--repeat", action="append", default=[])
    opt = parser.parse_args()
    summary()
    for name in opt.repeat:
        repeat(name)
