"""Probe: scene3d and mesh with 1, 2, 4 and 8 samples per pixel, side by side; a wrong number is refused."""
from array import array

for name in ("smooth_seen", "smooth_refused"):
    ui.register(name, "out", kind="number")

meshes = {}
COPIES = array("f", [v for i in range(5) for v in (i * 1.1 - 2.2, 1.6, 0, .3, 0, .38, 0, .92)])


def draw(ui):
    if not meshes:
        meshes.update(box=ui.mesh_shape("box", 1, 2, 3), wire=ui.mesh_shape("cylinder", .02, 5))
        refused = 0
        for call in (lambda: ui.scene3d([], samples=3), lambda: ui.mesh("cube", samples=16), lambda: ui.scene3d([], samples=0)):
            try:
                call()
            except ValueError:
                refused += 1
        ui.shared["smooth_refused"] = refused
    draws = [{"mesh": meshes["box"], "turn": (.12, .07, .2), "color": "#E0B050"},
             {"mesh": meshes["wire"], "turn": (0, .03, .2), "at": (0, -1.6, 0), "color": "#FFFFFF"},
             {"mesh": meshes["box"], "transforms": COPIES, "color": "#4E9ACB"}]
    for i, samples in enumerate((1, 2, 4, 8)):
        if i:
            ui.same_line()
        ui.scene3d(draws, eye=(0, 1, -7), width=1 / (4 - i), height=220, samples=samples)
    for i, samples in enumerate((1, 2, 4, 8)):
        if i:
            ui.same_line()
        ui.mesh("torus", turn=.1, tilt=.65, width=1 / (4 - i), height=220, samples=samples)
    ui.shared["smooth_seen"] = 1
