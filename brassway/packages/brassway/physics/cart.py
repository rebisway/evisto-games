"""The hand cart, a vehicle of the physics, and the crate it carries."""
import math

from ..sim.freight import BUFFER

CART, WHEELS, CRATE = "cart", "cartwheels", "cartcrate"
SENSOR = "buffer"
BODY = (0.7, 0.16, 1.1)
RADIUS = 0.16
AXLES = tuple((x, -0.08, z) for z in (0.38, -0.38) for x in (-0.42, 0.42))
SIDE = 0.5                      # of the crate
PACE, GAS = 1.0, 0.15           # m/s not exceeded, share of the torque
HIGH = 0.36                     # centre of the cart at rest


def _turned(yaw):
    return 0., math.sin(yaw / 2), 0., math.cos(yaw / 2)


def spawn(ui, world):
    ui.physics_spawn(world, CART, ("box", *BODY), [(0., -30., 0.)], mass=60)
    ui.physics_vehicle(world, WHEELS, CART, list(AXLES), radius=RADIUS, width=0.08, drive="all", steer=35,
                       torque=60)
    ui.physics_spawn(world, CRATE, ("box", SIDE, SIDE, SIDE), [(0., -32., 0.)], mass=20, friction=0.8)
    # A sensor over the buffer area tells whether the crate waits there
    x0, x1, z0, z1 = BUFFER
    ui.physics_spawn(world, SENSOR, ("box", x1 - x0, 0.6, z1 - z0), [((x0 + x1) / 2, 0.3, (z0 + z1) / 2)],
                     motion="sensor")


def _tie(ui, world, cart):
    at = cart["at"]
    ui.physics_joint(world, "sling", "fixed", (CART, 0), (CRATE, 0), at=at)


def place(ui, world, freight):
    """Puts cart and crate where the freight says."""
    x, z, yaw = freight.cart
    ui.physics_unjoin(world, "sling")
    ui.physics_set(world, CART, at=(x, HIGH, z), turn=_turned(yaw), velocity=(0, 0, 0), spin=(0, 0, 0))
    on_top = x, HIGH + (BODY[1] + SIDE) / 2 + 0.01, z
    ui.physics_set(world, CRATE, at=freight.crate or on_top, turn=_turned(yaw), velocity=(0, 0, 0), spin=(0, 0, 0))
    freight.moved = False
    freight.joint = False


def follow(ui, world, freight, gas=0., turn=0.):
    """One frame: drives the cart, keeps the strap as the freight says and remembers where both are."""
    if freight.moved:
        place(ui, world, freight)
        return
    cart, crate = ui.physics_body(world, CART), ui.physics_body(world, CRATE)
    if not cart or not crate or "turn" not in cart:
        return
    if freight.tied and not freight.joint:
        _tie(ui, world, cart)
        freight.joint = True
    elif not freight.tied and freight.joint:
        ui.physics_unjoin(world, "sling")
        freight.joint = False
    x, y, z = cart["at"]
    qx, qy, qz, qw = cart["turn"]
    yaw = math.atan2(2 * (qx * qz + qw * qy), 1 - 2 * (qx * qx + qy * qy))      # of its z axis
    # Held brake when let go, a softer one to keep the walking pace
    fast = math.hypot(*cart["velocity"]) - PACE
    brake = 1. if freight.braked or not gas else min(1., max(0., fast * 2.))
    state = ui.physics_drive(world, WHEELS, gas=gas if fast < 0. and not freight.braked else 0., turn=turn,
                             brake=brake, handbrake=1. if freight.braked else 0.)
    freight.cart = x, z, yaw
    contacts = ui.physics_contacts(world, SENSOR)
    freight.sensed = None if contacts is None else any(CRATE in str((c["a"], c["b"])) and c["state"] != "ended"
                                                      for c in contacts)
    freight.crate = None if freight.tied else tuple(crate["at"])
    return state
