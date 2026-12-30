"""Bundle the recorded time series for offline review."""
from pathlib import Path
import json, csv

D = Path(__file__).resolve().parent
R = D / "results"


def generate():
    data = []
    for name in [
        "route",
        "autonomy",
        "mixed_L",
        "force_SwingL3",
        "force_SwingB3",
        "ridge_135",
        "level",
    ]:
        record = json.loads((R / (name + ".json")).read_text())
        with (R / (name + ".csv")).open() as f:
            rows = [
                [a[2], *[round(float(a[i]), 4) for i in [0, 1, 3, 7, 8, 9, 12, 13, 14, 15]]]
                for a in list(csv.reader(f))[1:]
            ]
        data.append(
            [
                name,
                record["settings"].get("centers", []),
                record["modes"],
                record.get("start_ms"),
                record.get("recovery_ms"),
                record["limit_ms"],
                record["pass"],
                rows,
            ]
        )
    (D / "index.html").write_text(
        (D / "replay.tpl").read_text().replace("@@DATA@@", json.dumps(data, separators=(",", ":")))
    )


if __name__ == "__main__":
    generate()
