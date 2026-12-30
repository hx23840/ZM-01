"""Build a static, data-linked overview for the repository."""
from pathlib import Path
from verify import stored, OUT


def impulse(phase, step, axis, force):
    if step == 3 and force == 3:
        return stored("mirror_" + axis)
    if step == 3 or (phase == "Shift" and force < 3):
        return stored(f"confirm_{phase}_{step}_{axis}{force}")
    return stored(f"force_{phase}{axis}{force}")


def plot():
    root = Path(__file__).resolve().parent
    dark = "#12373d"
    green = "#007565"
    orange = "#cc591c"
    light = "#fbf8f1"
    ink = "#17373d"
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 880" width="1200" height="880">'
    ]

    def box(x, y, w, h, color, r=0):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" rx="{r}"/>')

    def txt(x, y, s, size=22, color=ink, weight=500, anchor="start"):
        out.append(
            f'<text font-family="Arial,sans-serif" font-size="{size}" x="{x}" y="{y}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{s}</text>'
        )

    box(0, 0, 1200, 880, light)
    box(0, 0, 1200, 114, dark)
    txt(40, 37, "ZM-01    /    W09      •      MUJOCO", 19, "#f7ad72", 700)
    txt(40, 87, "Ridge crossings and push recovery", 39, "white", 700)
    txt(40, 162, "01    Single 2 mm ridge", 25, ink, 700)
    txt(1150, 162, "10 steps per position   /   ridge center in mm", 19, ink, 500, "end")
    for j, x in enumerate(range(105, 166, 5)):
        r = stored(f"ridge_{x}")
        tx = 39 + 86 * j
        box(tx, 187, 78, 58, green if r["pass"] else orange, 6)
        txt(tx + 39, 224, str(x), 23, "white", 700, "middle")
        txt(tx + 39, 275, "Pass" if r["pass"] else "Fail", 18, ink, 500, "middle")
    txt(40, 331, "02    Automatic gait switching", 25, ink, 700)
    r = stored("autonomy")
    txt(1150, 331, "Two ridges at 135 and 585 mm   /   28 + 6 steps", 19, ink, 500, "end")
    tx = lambda n: 40 + 1120 * (n / 34)
    ev = r["modes"]
    boundaries = [0] + [a["step"] for a in ev] + [34]
    for j, (a, b) in enumerate(zip(boundaries, boundaries[1:])):
        box(tx(a), 358, tx(b) - tx(a) - 2, 48, green if j % 2 == 0 else orange, 4)
        txt(
            (tx(a) + tx(b)) / 2,
            389,
            ("32" if j % 2 == 0 else "28") + (" mm" if b - a > 3 else ""),
            19,
            "white",
            700,
            "middle",
        )
    for a in boundaries:
        txt(tx(a), 435, str(a), 18, ink, 500, "middle")
    txt(
        40,
        467,
        "Completed steps. Green indicates normal stride. Orange indicates short stride.",
        18,
    )
    txt(40, 523, "03    Time to regain support after an 80 ms push", 25, ink, 700)
    txt(1150, 523, "Milliseconds after release", 19, ink, 500, "end")
    for j, axis in enumerate(["Forward", "Backward", "Left", "Right"]):
        txt(378 + j * 221, 568, axis, 20, ink, 600, "middle")
    for i, (ph, step, lab) in enumerate(
        [
            ("Shift", 2, "Weight transfer"),
            ("Swing", 2, "Left leg swinging"),
            ("Swing", 3, "Right leg swinging"),
        ]
    ):
        y = 582 + i * 57
        txt(40, y + 30, lab, 21)
        for j, axis in enumerate("FBLR"):
            for f in (1, 2, 3):
                a = impulse(ph, step, axis, f)
                x = 278 + j * 221 + (f - 1) * 68
                box(x, y, 64, 45, "#d4ece4" if a["pass"] else "#f7dac8", 5)
                label = a["recovery_ms"] if a["pass"] else ("Limit" if a["limit_ms"] else "Fail")
                txt(x + 32, y + 29, label, 18, green if a["pass"] else "#943e0c", 700, "middle")
    txt(
        40,
        785,
        "Each triplet reads 1 N, 2 N, 3 N from left to right. Green cells pass every check, including the final stop.",
        19,
    )
    txt(
        40,
        824,
        "Recovery requires 100 ms of dual support with tilt below 3° and both filtered angular rates below 0.15 rad/s.",
        19,
    )
    txt(
        40,
        856,
        "One simulated trial per cell. Physical force tolerance has not been measured.",
        18,
        "#4c686b",
    )
    (root / "overview.svg").write_text("".join(out) + "</svg>")


if __name__ == "__main__":
    plot()
