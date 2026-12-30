"""Probe : sélection expérimentale dans un canvas distinct de la vue 3D."""
from mendlands.probe_pick import ground_cell

for name in ("mendlands_pick_count", "mendlands_pick_x", "mendlands_pick_z", "mendlands_pointer_seen", "mendlands_pointer_down"):
    ui.register(name, "out", kind="number")

ground = None
count = 0
cell = (0, 0)
pressed = False
seen = False
ever_down = False
eye = (0, 6, -9)
target = (0, 0, 0)


def draw(ui):
    global ground, count, cell, pressed, seen, ever_down
    if ground is None:
        ground = ui.mesh_shape("box", 6, .1, 6)
    ui.scene3d([{"mesh": ground, "color": "#527A4A"}], eye=eye, target=target, height=300)
    ui.begin_canvas((-1, 1), (-1, 1), height=.25, equal=False, mouse=True, background="#243845")
    pointer = ui.mouse()
    down = bool(pointer and pointer[2])
    seen = seen or pointer is not None
    ever_down = ever_down or down
    if down and not pressed:
        result = ground_cell(eye, target, pointer[0], pointer[1])
        if result is not None:
            cell = result
            count += 1
    pressed = down
    ui.label("Zone de test du rayon", (0, 0), "#FFFFFF", 1)
    ui.end_canvas()
    ui.shared["mendlands_pick_count"] = count
    ui.shared["mendlands_pick_x"] = cell[0]
    ui.shared["mendlands_pick_z"] = cell[1]
    ui.shared["mendlands_pointer_seen"] = int(seen)
    ui.shared["mendlands_pointer_down"] = int(ever_down)
