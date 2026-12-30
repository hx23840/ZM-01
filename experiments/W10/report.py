"""Write a sortable evidence table and an offline, bilingual trace viewer."""

from verify import verify, read
from run import cases
from trials import OUT, ROOT
import csv, json


def display(r):
    c = r["settings"]
    fields = "walk_ok pass valid x_mm y_mm yaw_deg peak_yaw_deg max_mid_mm slip_mm tilt_deg limit_ms peak_Nm recovery_ms past_mm relief_mm fault".split()
    return dict(
        group=c["group"],
        name=c["name"],
        policy="W09" if c.get("old") else ("W10 control" if c.get("tune") else "W10"),
        lane=bool(c.get("lane")),
        bouts=c["bouts"],
        profile=c.get("profile"),
        start=c.get("start"),
        dx=c.get("dx"),
        centers=c.get("centers"),
        pulse=c.get("pulse"),
        **{k: r.get(k) for k in fields},
    )


if __name__ == "__main__":
    records = [verify(c, read(c)) for c in cases()]
    from mirror_pairs import pairs

    pairs(records)
    table = [display(r) for r in records]
    with (OUT / "summary.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(table[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(table)
    for key in dict.fromkeys(d["group"] for d in table):
        group = [d for d in table if d["group"] == key]
        print(
            key,
            sum(d["walk_ok"] for d in group),
            sum(d["pass"] for d in group),
            len(group),
        )
    with (ROOT / "viewer.tpl").open() as f:
        html = f.read()
    bundle = []
    for r, row in zip(records, table):
        pts = r["landings"]
        row.update(
            pts=pts,
            start_ms=r.get("start_ms"),
            modes=[[e["step"], e["to"]] for e in r["modes"]],
        )
        bundle.append(row)
    (ROOT / "index.html").write_text(
        html.replace("DATA_HERE", json.dumps(bundle, separators=(",", ":")))
    )
