"""Export every lateral mirror pair without selecting successful trials."""

from platform_test import OUT
import csv


def pairs(records):
    table = {
        tuple(r["settings"]["pulse"]): r
        for r in records
        if r["settings"]["group"] in ("pulse", "timing", "limit", "boundary", "extra")
    }
    rows = []
    for (phase, step, delay, fx, fy, duration), a in table.items():
        if step != 2 or fx:
            continue
        b = table[phase, 3, delay, 0, -fy, duration]
        both = a["pass"] and b["pass"]
        rows.append(
            [
                phase,
                delay,
                abs(fy),
                a["settings"]["name"],
                b["settings"]["name"],
                a["pass"],
                b["pass"],
                a["recovery_ms"],
                b["recovery_ms"],
                abs(a["recovery_ms"] - b["recovery_ms"]) if both else "",
                a["slip_mm"],
                b["slip_mm"],
            ]
        )
    with (OUT / "mirror.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            "phase delay_ms N left_case right_case pass_L pass_R recovery_L_ms recovery_R_ms gap_ms slip_L_mm slip_R_mm".split()
        )
        w.writerows(rows)
    return rows
