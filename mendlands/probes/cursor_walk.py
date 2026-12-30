"""Probe: pointer on a relief with scene3d(hover=True), and walkers at several visible speeds.

Left click selects a cell, right click clears the selection. WASD, ZQSD or arrows move the camera,
the wheel zooms, 1 to 4 set the speed of the walkers.
"""
from array import array
import math
import time

SIDE, CELL = 64, 2.
SIZE = SIDE * CELL
FOV = 45.
WALK_SPEEDS = (4., 8., 12., 20.)
KEYS = ["left", "right", "up", "down", "w", "a", "s", "d", "z", "q", "1", "2", "3", "4"]
OUTPUTS = ("lab_ready", "lab_draw", "lab_copy", "lab_x", "lab_y", "lab_z", "lab_left", "lab_right", "lab_gap",
           "lab_selected", "lab_walk_speed", "lab_walked", "lab_clock", "lab_scene_ms")
for name in OUTPUTS:
    ui.register(name, "out", kind="number")


def ground(x, z):
    """A quarry: terraces rising to the north, a pit in the middle."""
    terrace = sum(5 / (1 + math.exp(-(z - edge) * .9)) for edge in (78, 94, 110))
    return terrace - 6 * math.exp(-((x - 64) ** 2 + (z - 46) ** 2) / 260)


heights = [ground(i % (SIDE + 1) * CELL, i // (SIDE + 1) * CELL) for i in range((SIDE + 1) ** 2)]


def height(x, z):
    x, z = min(max(x / CELL, 0), SIDE - .001), min(max(z / CELL, 0), SIDE - .001)
    i, j = int(x), int(z)
    u, v, row = x - i, z - j, SIDE + 1
    a, b = heights[j * row + i], heights[j * row + i + 1]
    c, d = heights[(j + 1) * row + i], heights[(j + 1) * row + i + 1]
    return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v


def relief(ui):
    vertices, indices, row = array("f"), array("I"), SIDE + 1
    for j in range(row):
        for i in range(row):
            x, z = i * CELL, j * CELL
            nx, nz = height(x - 1, z) - height(x + 1, z), height(x, z - 1) - height(x, z + 1)
            length = math.sqrt(nx * nx + 4 + nz * nz)
            vertices.extend((x, heights[j * row + i], z, nx / length, 2 / length, nz / length, i / SIDE, j / SIDE))
    for j in range(SIDE):
        for i in range(SIDE):
            a = j * row + i
            indices.extend((a, a + row, a + 1, a + 1, a + row, a + row + 1))
    return ui.mesh_upload(vertices, indices)


CRATES = array("f", (v for x, z in ((40, 60), (64, 66), (88, 60)) for v in (x, height(x, z) + 2, z, 1, 0, 0, 0, 1)))


class Camera:
    def __init__(self):
        self.x, self.z, self.distance = 64., 46., 90.

    @property
    def target(self):
        return self.x, 0., self.z

    @property
    def eye(self):
        return self.x, self.distance * .75, self.z - self.distance * .66


camera = Camera()
meshes = {}
hit = selected = None
walk_speed = WALK_SPEEDS[1]
walked = clock = 0.
out = {name: 0 for name in OUTPUTS}


def draw(ui):
    global hit, selected, walk_speed, walked, clock
    if not meshes:
        meshes.update(ground=relief(ui), cell=ui.mesh_shape("box", CELL, .3, CELL), crate=ui.mesh_shape("box", 4, 4, 4),
                      body=ui.mesh_shape("capsule", .45, 1.8), head=ui.mesh_shape("sphere", .4))
    ui.capture_keys(keys=KEYS)
    dt = ui.dt()
    camera.distance = min(160, max(25, camera.distance * .9 ** ui.wheel()))
    side = any(map(ui.key_down, ("right", "d"))) - any(map(ui.key_down, ("left", "a", "q")))
    ahead = any(map(ui.key_down, ("up", "w", "z"))) - any(map(ui.key_down, ("down", "s")))
    camera.x = min(SIZE, max(0, camera.x + side * dt * camera.distance * .7))
    camera.z = min(SIZE, max(0, camera.z + ahead * dt * camera.distance * .7))
    for key, value in enumerate(WALK_SPEEDS, 1):
        if ui.key(str(key)):
            walk_speed = value

    ui.text(f"Marche : {walk_speed:.0f} m/s, 100 m en {100 / walk_speed:.0f} s   Touches 1 à 4   Parcelle : {selected}")
    draws = [{"mesh": meshes["ground"], "color": "#8F9A78"},
             {"mesh": meshes["crate"], "transforms": CRATES, "color": "#A9743F"}]
    clock += dt
    walked += walk_speed * dt
    for lane in range(6):
        along = (walked + lane * 17) % 200
        x, z = 14 + (along if along < 100 else 200 - along), 18 + lane * 4
        y = height(x, z)
        draws.append({"mesh": meshes["body"], "at": (x, y + .9, z), "color": "#C8553D"})
        draws.append({"mesh": meshes["head"], "at": (x, y + 2.1, z), "color": "#F0D0B0"})
    # The marks follow the pointer: they must not be found under it.
    cell = hit and hit[0] == 0 and (int(hit[2] / CELL), int(hit[4] / CELL))
    for place, color in ((selected, "#EDB963"), (cell, "#B9DF8D")):
        if place:
            x, z = (place[0] + .5) * CELL, (place[1] + .5) * CELL
            draws.append({"mesh": meshes["cell"], "at": (x, height(x, z) + .1, z), "color": color, "pick": False})

    start = time.perf_counter()
    hit = ui.scene3d(draws, eye=camera.eye, target=camera.target, fov=FOV, height=440, background="#1B2830", hover=True)
    out["lab_scene_ms"] = (time.perf_counter() - start) * 1000
    if hit:
        draw_index, copy, x, y, z, left, right = hit
        if left and draw_index == 0:
            selected = int(x / CELL), int(z / CELL)
        if right:
            selected = None
        out.update(lab_draw=draw_index, lab_copy=copy, lab_x=x, lab_y=y, lab_z=z, lab_left=int(left), lab_right=int(right),
                   lab_gap=abs(y - height(x, z)) if draw_index == 0 else 0)
    else:
        out["lab_draw"] = -1
    out.update(lab_ready=1, lab_selected=int(selected is not None), lab_walk_speed=walk_speed, lab_walked=walked, lab_clock=clock)
    for name, value in out.items():
        ui.shared[name] = value
