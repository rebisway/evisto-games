"""Shapes of the permanent way, in the frame of a piece heading +z, heights above the ground."""
from ..geometry import Builder


def _mesh(ui, builder):
    return ui.mesh_upload(builder.batches[0, "", ""])


def rail(ui, length):
    """A flanged rail: wide foot, thin web and rounded head whose top is 0.09 above the ground."""
    b = Builder()
    half = length / 2
    for wide, low, high, bevel in ((0.12, 0.048, 0.06, 0.004), (0.028, 0.056, 0.076, 0.002),
                                   (0.062, 0.07, 0.09, 0.009)):
        b.chamfered((-wide / 2, low, -half), (wide / 2, high, half), 0, "", bevel)
    return _mesh(ui, b)


def sleeper(ui):
    """A squared timber with worn edges."""
    b = Builder()
    b.chamfered((-0.64, 0.002, -0.11), (0.64, 0.046, 0.11), 0, "", 0.018)
    return _mesh(ui, b)


def fastenings(ui, gauge):
    """The iron plates under both rails of a sleeper and the spikes that hold them."""
    b = Builder()
    for x in (-gauge / 2, gauge / 2):
        b.chamfered((x - 0.11, 0.044, -0.075), (x + 0.11, 0.054, 0.075), 0, "", 0.004)
        for dx in (-0.082, 0.082):
            for z in (-0.042, 0.042):
                b.cylinder((x + dx, 0.052, z), (0, 1, 0), 0.012, 0.018, 0, "", 8)
                b.ball((x + dx, 0.064, z), 0.012, 0, "", 6)
    return _mesh(ui, b)
