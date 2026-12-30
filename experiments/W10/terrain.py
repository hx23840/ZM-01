"""Contiguous planar panels with signed elevations. Coordinates in mm."""

import math, xml.etree.ElementTree as ET
import mujoco as mj
from robot import config


def surface(c):
    root = ET.fromstring(config(False, mu=c.get("mu", 0.8))[0])
    world = root.find("worldbody")
    floor = world.find("geom[@name='floor']")
    floor.set("pos", "0 0 -.050")
    heights = c["profile"]
    assert heights[0] == heights[-1] == 0
    start, dx = c["start"], c["dx"]
    end = start + dx * (len(heights) - 1)

    def panel(tag, x1, x2, h1, h2):
        angle = -math.atan2(h2 - h1, x2 - x1)
        # Offset down the panel normal, preserving the specified top endpoints.
        x = (x1 + x2) / 2 - 10 * math.sin(angle)
        z = (h1 + h2) / 2 - 10 * math.cos(angle)
        ET.SubElement(
            world,
            "geom",
            name=tag,
            type="box",
            size=f"{math.hypot(x2 - x1, h2 - h1) / 2000} .25 .01",
            pos=f"{x / 1000} 0 {z / 1000}",
            euler=f"0 {math.degrees(angle)} 0",
            contype="2",
            conaffinity="1",
            group="0",
        )

    panel("approach", -500, start, 0, 0)
    for i, (a, b) in enumerate(zip(heights, heights[1:])):
        panel("panel" + str(i), start + dx * i, start + dx * (i + 1), a, b)
    panel("exit", end, 3000, 0, 0)
    return mj.MjModel.from_xml_string(ET.tostring(root, encoding="unicode"))
