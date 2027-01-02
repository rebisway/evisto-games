"""Things moved by the physics: crates and barrels to shove about, pennants in the wind."""
WIND = (1.4, 0., 0.9)
CRATE, BARREL = 0.7, (0.34, 0.95)
CRATES = ((10., 1.8), (10.9, 4.6), (9.2, 4.4), (-10.4, 2.2), (-9.4, 2.9))
BARRELS = ((9.5, 3.), (10.4, 3.3), (-10.5, 28.), (-9.8, 29.2), (-10.9, 1.))
PENNANTS = (("pennant_a", (-4.3, 3.3, 23.2), "#8E2F25"), ("pennant_b", (5.6, 5.2, 10.9), "#2F5F6E"),
            ("pennant_c", (5.6, 5.2, 23.4), "#2F5F6E"))


def spawn(ui, world):
    ui.physics_spawn(world, "crates", ("box", CRATE, CRATE, CRATE), [(x, CRATE / 2, z) for x, z in CRATES],
                     mass=18, friction=0.7)
    ui.physics_spawn(world, "barrels", ("cylinder", *BARREL), [(x, BARREL[1] / 2, z) for x, z in BARRELS],
                     mass=30, friction=0.6)
    for name, at, _ in PENNANTS:
        ui.physics_cloth(world, name, 0.7, 1.3, at, pins="top", turn=(0, 0.7071, 0, 0.7071), mass=0.4,
                         grid=(8, 12), stiffness=0.05)
    ui.physics_wind(world, WIND)
