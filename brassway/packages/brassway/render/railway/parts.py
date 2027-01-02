"""Worked shapes of the moving parts, each around the middle of the place it stands for."""
from ..geometry import Builder


def _mesh(ui, b):
    return ui.mesh_upload(b.batches[0, "", ""])


def planks(ui, wide, high, deep, count):
    """A floor of separate boards running along z."""
    b = Builder()
    board = wide / count
    for i in range(count):
        x = -wide / 2 + board * i
        b.chamfered((x + 0.005, -high / 2, -deep / 2), (x + board - 0.005, high / 2, deep / 2), 0, "", 0.014)
    return _mesh(ui, b)


def block(ui, wide, high, deep, bevel=0.025):
    b = Builder()
    b.chamfered((-wide / 2, -high / 2, -deep / 2), (wide / 2, high / 2, deep / 2), 0, "", bevel)
    return _mesh(ui, b)


def wheelset(ui, gauge):
    """An axle and its two flanged wheels, dished, with their hubs."""
    b = Builder()
    b.rod((-gauge / 2 - 0.07, 0, 0), (gauge / 2 + 0.07, 0, 0), 0.028, 0, "", 12)
    for side in (-1, 1):
        # (along the axle, outwards from the flange side; radius)
        profile = ((0, 0.), (0, 0.2), (0.018, 0.2), (0.028, 0.17), (0.085, 0.165), (0.09, 0.14),
                   (0.06, 0.125), (0.06, 0.065), (0.115, 0.05), (0.13, 0.))
        b.lathe((side * (gauge / 2 - 0.055), 0, 0), (side, 0, 0), profile, 0, "", 24)
    return _mesh(ui, b)


def chassis(ui, length, wheelbase):
    """Side beams, cross bars, axle boxes under their leaf springs and rivets."""
    b = Builder()
    half = length / 2
    for x in (-0.28, 0.28):
        b.chamfered((x - 0.045, -0.06, -half), (x + 0.045, 0.07, half), 0, "", 0.018)
        for i in range(9):
            b.ball((x + (0.045 if x > 0 else -0.045), 0.015, -half + 0.08 + (length - 0.16) * i / 8), 0.014, 0, "", 6)
        for z in (-wheelbase / 2, wheelbase / 2):
            b.chamfered((x - 0.06, -0.12, z - 0.07), (x + 0.06, -0.03, z + 0.07), 0, "", 0.025)
            for leaf, reach in enumerate((0.19, 0.14, 0.09)):
                drop = -0.025 - 0.018 * leaf
                b.curve([(x, drop - 0.012, z - reach), (x, drop + 0.012, z), (x, drop - 0.012, z + reach)],
                        0.008, 0, "", 6)
    for z in (-half + 0.07, 0, half - 0.07):
        b.rod((-0.28, 0, z), (0.28, 0, z), 0.03, 0, "", 10)
    return _mesh(ui, b)


def end_beam(ui, wide):
    """The rounded beam closing an end, with its two buffers."""
    b = Builder()
    b.chamfered((-wide / 2, -0.07, -0.04), (wide / 2, 0.07, 0.04), 0, "", 0.032)
    for x in (-wide / 3, wide / 3):
        b.ball((x, 0, -0.012), 0.052, 0, "", 12)
        b.ball((x, 0, 0.012), 0.052, 0, "", 12)
    return _mesh(ui, b)


def step(ui, inward):
    """A grated tread on two curved hangers reaching `inward` (-1 or 1) to the chassis."""
    b = Builder()
    for i in range(5):
        x = -0.1 + 0.05 * i
        b.rod((x, 0, -0.3), (x, 0, 0.3), 0.012, 0, "", 8)
    for z in (-0.3, -0.1, 0.1, 0.3):
        b.rod((-0.11, -0.008, z), (0.11, -0.008, z), 0.016, 0, "", 8)
    for z in (-0.25, 0.25):
        b.curve([(-0.08 * inward, -0.01, z), (0.09 * inward, -0.005, z), (0.15 * inward, 0.11, z)], 0.016, 0, "", 8)
    return _mesh(ui, b)


def bench(ui):
    """A slatted seat on turned legs."""
    b = Builder()
    for i in range(4):
        z = -0.15 + 0.077 * i
        b.chamfered((-0.275, 0.01, z + 0.004), (0.275, 0.05, z + 0.07), 0, "", 0.014)
    for x in (-0.21, 0.21):
        for z in (-0.1, 0.1):
            b.lathe((x, -0.17, z), (0, 1, 0), ((0, 0.035), (0.03, 0.018), (0.09, 0.03), (0.15, 0.016), (0.18, 0.03)),
                    0, "", 10)
    return _mesh(ui, b)


def post(ui, high):
    """A turned column on a round foot."""
    b = Builder()
    b.lathe((0, -high / 2, 0), (0, 1, 0), ((0, 0.075), (0.03, 0.07), (0.05, 0.035), (high * 0.5, 0.026),
                                          (high - 0.07, 0.03), (high - 0.04, 0.05), (high, 0.035), (high, 0.)),
            0, "", 14)
    return _mesh(ui, b)


def grip(ui, long):
    """A bar across, with a knob at each end."""
    b = Builder()
    b.rod((-long / 2, 0, 0), (long / 2, 0, 0), 0.022, 0, "", 10)
    for x in (-long / 2, long / 2):
        b.ball((x, 0, 0), 0.042, 0, "", 12)
    b.ball((0, 0, 0), 0.045, 0, "", 12)
    return _mesh(ui, b)


def handle(ui):
    """A short crank in its round boss, pointing to +x."""
    b = Builder()
    b.cylinder((-0.07, 0, 0), (1, 0, 0), 0.05, 0.065, 0, "", 16)
    b.rod((-0.03, 0, 0), (0.07, 0, 0), 0.02, 0, "", 10)
    b.ball((0.085, 0, 0), 0.045, 0, "", 12)
    return _mesh(ui, b)


def call_head(ui):
    """A domed bell push on a moulded collar."""
    b = Builder()
    b.lathe((0, -0.125, 0), (0, 1, 0), ((0, 0.06), (0.03, 0.11), (0.07, 0.085), (0.15, 0.09), (0.18, 0.11),
                                       (0.21, 0.08), (0.24, 0.035), (0.25, 0.)), 0, "", 20)
    return _mesh(ui, b)


def rail_bar(ui, long, along_x):
    """A round handrail."""
    b = Builder()
    end = (long / 2, 0, 0) if along_x else (0, 0, long / 2)
    b.rod(tuple(-v for v in end), end, 0.034, 0, "", 12)
    return _mesh(ui, b)


def upright(ui, high):
    """A baluster with collars and a ball on top."""
    b = Builder()
    b.lathe((0, -high / 2, 0), (0, 1, 0), ((0, 0.055), (0.05, 0.028), (high * 0.46, 0.028), (high * 0.5, 0.042),
                                          (high * 0.54, 0.028), (high - 0.05, 0.028), (high - 0.03, 0.045)),
            0, "", 12)
    b.ball((0, high / 2, 0), 0.042, 0, "", 12)
    return _mesh(ui, b)


def lever_base(ui):
    """A stepped plate and the notched arc the lever travels along."""
    b = Builder()
    b.chamfered((-0.2, -0.09, -0.25), (0.2, -0.01, 0.25), 0, "", 0.03)
    b.chamfered((-0.13, -0.02, -0.16), (0.13, 0.06, 0.16), 0, "", 0.03)
    for z in (-0.07, 0.07):
        b.curve([(-0.24, 0.05, z), (-0.17, 0.19, z), (0, 0.26, z), (0.17, 0.19, z), (0.24, 0.05, z)], 0.017, 0, "", 8)
    b.rod((0, 0.05, -0.12), (0, 0.05, 0.12), 0.035, 0, "", 12)
    return _mesh(ui, b)


def lever_arm(ui):
    """A tapered shaft with its catch handle."""
    b = Builder()
    b.lathe((0, -0.475, 0), (0, 1, 0), ((0, 0.045), (0.7, 0.028), (0.74, 0.042), (0.78, 0.024), (0.95, 0.024)),
            0, "", 12)
    b.curve([(0, 0.2, 0.03), (0, 0.24, 0.085), (0, 0.4, 0.07)], 0.012, 0, "", 8)
    return _mesh(ui, b)
