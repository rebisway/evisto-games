"""Probe: scene3d(hover=True) on turned and scaled meshes, on copies and on a cloth. A dot marks the point found."""
from array import array
import math

for name in ("hover_draw", "hover_copy", "hover_seen"):
    ui.register(name, "out", kind="number")

meshes = {}
hit = None
C, S = math.cos(.5), math.sin(.5)
COPIES = array("f", [-2.5, 0, 0, 1, 0, S, 0, C, 2.5, 0, 0, .6, S, 0, 0, C])


def draw(ui):
    global hit
    if not meshes:
        meshes.update(box=ui.mesh_shape("box", 1, 2, 3), dot=ui.mesh_shape("sphere", .08))
        ui.physics_world("hover", gravity=(0, 0, 0))
        ui.physics_cloth("hover", "flag", 2.5, 1.5, (4, 3.2, 0), pins="left")
    draws = [{"mesh": meshes["box"], "at": (-4, 3, 0), "turn": (.12, .07, .2), "scale": .8, "color": "#A9743F"},
             {"mesh": meshes["box"], "transforms": COPIES, "at": (0, -1, 0), "turn": (.05, .1, .08), "scale": 1.3, "color": "#4E7A9B"},
             {"soft": "hover/flag", "color": "#C83E4D"}]
    if hit:
        draws.append({"mesh": meshes["dot"], "at": hit[2:5], "color": "#FFFFFF", "pick": False})
    hit = ui.scene3d(draws, eye=(1, 3, -13), target=(0, 1, 0), height=440, hover=True)
    ui.shared["hover_draw"], ui.shared["hover_copy"] = hit[:2] if hit else (-1, -1)
    ui.shared["hover_seen"] = 1
