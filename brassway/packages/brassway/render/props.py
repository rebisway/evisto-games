"""Crates, barrels and pennants as the physics moves them."""
from ..physics.props import BARREL, CRATE, PENNANTS
from .geometry import CANVAS, IRON, PLANKS, Builder


class Props:
    def __init__(self, ui, world):
        self.draws = []
        half = CRATE / 2
        crate = Builder()
        crate.box((-half * 0.94,) * 3, (half * 0.94,) * 3, PLANKS, "#9C7446")
        for i in (-half, half):
            for j in (-half, half):
                for a, b in (((i, j, -half), (i, j, half)), ((-half, i, j), (half, i, j)), ((i, -half, j), (i, half, j))):
                    crate.beam(a, b, CRATE * 0.09, PLANKS, "#5E3F28")
        barrel = Builder()
        r, high = BARREL[0], BARREL[1] / 2
        barrel.lathe((0, -high, 0), (0, 1, 0), ((0, 0.), (0, r * 0.82), (high * 0.5, r), (high * 1.5, r),
                                              (high * 2, r * 0.82), (high * 2, 0.)), PLANKS, "#7A4E2C", 14)
        for y in (-0.38, -0.18, 0.18, 0.38):
            barrel.ring((0, y, 0), (0, 1, 0), r * (0.92 if abs(y) > 0.3 else 1.0), 0.035, IRON, "#27313A", 14)
        for group, builder in (("crates", crate), ("barrels", barrel)):
            for (material, color, _), vertices in builder.batches.items():
                self.draws.append({"mesh": ui.mesh_upload(vertices), "color": color, "params": (material, 0, 0, 0),
                                   "bodies": f"{world}/{group}"})
        self.draws += [{"soft": f"{world}/{name}", "color": color, "params": (CANVAS, 0, 0, 0)}
                       for name, _, color in PENNANTS]
