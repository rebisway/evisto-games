"""The guide: a cloth pennant in the wind, hung over the next objective."""
NAME = "guide"
WIDE, HIGH = 0.6, 0.5
HEIGHT = 3.0                    # of its top edge above the objective


def move(ui, world, goal, previous):
    """Hangs the pennant over `goal` when it differs from `previous`; none without a goal. Returns `goal`.

    The cloth is made anew: dragged from afar it would catch on the ground.
    """
    if goal == previous and (goal is None or ui.physics_points(world, NAME) is not None):
        return goal
    ui.physics_remove(world, NAME)
    if goal:
        x, y, z = goal
        ui.physics_cloth(world, NAME, WIDE, HIGH, (x, y + HEIGHT - HIGH / 2, z), pins="top", mass=0.2,
                         grid=(8, 6), stiffness=0.1)
    return goal
