"""Tank engine and goods wagons at rest beside the platform, on their own track."""
from .boiler import boiler
from .cab import cab
from .front import front
from .gear import gear
from .track import track
from .wagons import wagons


def locomotive(b):
    for part in (track, boiler, front, cab, gear, wagons):
        part(b)
