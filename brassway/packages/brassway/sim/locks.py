"""The drum locks. The lever of the points gives way to the three sizes of the gauge, the block before the goods
lift to the road drawn on Sami's note: first the works, then the lift."""
from .mission.gauge import HEIGHT, PASSAGE, WIDTH

# lock -> values of each of its drums, then the code
DRUMS = {"lever": ((60, 70, 80, 90, 100), (180, 200, 220, 240), (300, 340, PASSAGE, 420)),
         "stop": (("wagon", "works", "lift"),) * 2}
CODES = {"lever": (WIDTH, HEIGHT, PASSAGE), "stop": ("works", "lift")}
STOP = 26.                      # z of the block on the freight line
# Posts which bear the drums (x, z), their height and the step between two drums; the drums face -z
POSTS = {"lever": (-2.45, 7.7), "stop": (-1.55, 25.6)}
TOP, PITCH = 1.15, 0.25
BOXES = {f"drum_{name}_{i}": ((x + PITCH * (i - (len(drums) - 1) / 2) - 0.11, TOP - 0.11, z - 0.11),
                              (x + PITCH * (i - (len(drums) - 1) / 2) + 0.11, TOP + 0.11, z + 0.11))
         for name, drums in DRUMS.items() for x, z in (POSTS[name],) for i in range(len(drums))}


class Locks:
    def __init__(self):
        self.required = False       # set for a new campaign
        self.places = {name: [0] * len(drums) for name, drums in DRUMS.items()}

    def value(self, name, drum):
        return DRUMS[name][drum][self.places[name][drum]]

    def open(self, name):
        return not self.required or all(self.value(name, i) == wanted for i, wanted in enumerate(CODES[name]))

    def turn(self, name, drum):
        """One notch. An open lock stays as it is."""
        if self.required and self.open(name):
            return False
        self.places[name][drum] = (self.places[name][drum] + 1) % len(DRUMS[name][drum])
        return True

    def state(self):
        return {"required": self.required, "places": {name: list(p) for name, p in self.places.items()}}

    @classmethod
    def restore(cls, state):
        locks = cls()
        if state:
            locks.required = bool(state["required"])
            for name, drums in DRUMS.items():
                places = [int(p) for p in state["places"][name]]
                if len(places) != len(drums) or any(not 0 <= p < len(d) for p, d in zip(places, drums)):
                    raise ValueError("drum out of range")
                locks.places[name] = places
        return locks
