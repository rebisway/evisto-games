"""Ruins taken apart: nothing is lost, the ground is free afterwards, and saved games follow."""
from pathlib import Path
import json
import math
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands.camera import Camera
from mendlands.land import LANDS, enter, here
from mendlands.model import World
from mendlands.record import pack, unpack
from mendlands.ruin_view import MAKERS
from mendlands.salvage import KEPT, YIELD
from mendlands.shapes import lowest

ROLLS = next(n for n, ruin in enumerate(here.RUINS) if ruin.kind == "rolls")


def run(world, ticks):
    for _ in range(ticks):
        world.clock.tick += 1
        world.settlement.step(world.clock.minutes)


def metal(town):
    return (sum(item.kg for item in town.items if not item.gone and item.kind == "scrap_metal")
            + town.depot.held["scrap_metal"] + sum(agent.load.get("scrap_metal", 0) for agent in town.agents))


class SalvageTest(unittest.TestCase):
    def setUp(self):
        self.world = World()
        self.town = self.world.settlement
        self.camera = Camera(66, 98)
        self.camera.update(self.world.terrain, 1)

    def copy(self, saved):
        return unpack(json.loads(json.dumps(saved)), Camera(0, 0))

    def test_every_kind_is_decided(self):
        kinds = set()
        self.addCleanup(enter, LANDS[0])
        for land in LANDS:
            enter(land)
            kinds |= {ruin.kind for ruin in here.RUINS}
        enter(LANDS[0])
        self.assertEqual(kinds, set(YIELD) | set(KEPT))
        self.assertFalse(set(YIELD) & set(KEPT))
        self.assertEqual([YIELD.get(ruin.kind, 0) for ruin in here.RUINS], self.town.holding)

    def test_pieces_wait_for_the_order(self):
        """The brush only marks what lies on the ground."""
        ruin = here.RUINS[ROLLS]
        self.town.brush((ruin.x, ruin.z), (ruin.x, ruin.z), 12)
        self.assertFalse(self.town.ordered(ROLLS))
        self.assertEqual(1800, self.town.left)

    def test_order_taken_back(self):
        self.town.take_apart(ROLLS)
        run(self.world, 150)
        self.town.take_apart(ROLLS, False)
        self.assertFalse(any(agent.item and agent.item.ruin is not None for agent in self.town.agents))
        self.assertGreaterEqual(self.town.depot.coming, 0)

    def test_taken_apart(self):
        ruin, before = here.RUINS[ROLLS], metal(self.town)
        self.assertEqual(math.inf, self.town.paths.far((ruin.x, ruin.z)))
        self.town.take_apart(ROLLS)
        for _ in range(12):
            run(self.world, 120)
            self.assertEqual(before, metal(self.town))
            other = self.copy(pack(self.world, self.camera))
            self.assertEqual(self.town.holding, other.settlement.holding)
            self.assertEqual(self.town.depot.coming, other.settlement.depot.coming)
        run(other, 200)
        run(self.world, 200)
        self.assertEqual(pack(self.world, self.camera)["items"], pack(other, self.camera)["items"])
        self.assertEqual(0, self.town.holding[ROLLS])
        self.assertLess(self.town.paths.far((ruin.x, ruin.z)), math.inf)
        self.assertLess(other.settlement.paths.far((ruin.x, ruin.z)), math.inf)
        self.assertGreater(self.town.depot.held["scrap_metal"], 12)

    def test_full_depot_does_not_stop_the_work(self):
        self.town.depot.held["gravel"] = self.town.depot.capacity - 42
        self.town.take_apart(ROLLS)
        run(self.world, 1440)
        self.assertEqual(0, self.town.holding[ROLLS])

    def test_nothing_is_too_far(self):
        """In the morning, somebody can leave for any waste or ruin."""
        self.world.clock.tick += 1
        self.town.step(self.world.clock.minutes)
        for item in self.town.items:
            self.assertTrue(self.town.back_in_time(item, self.town.paths.far((item.x, item.z))), (item.x, item.z))

    def test_furthest_ruin(self):
        truck = next(n for n, ruin in enumerate(here.RUINS) if ruin.kind == "truck")
        self.town.take_apart(truck)
        run(self.world, 3 * 720)
        self.assertLess(self.town.holding[truck], self.town.whole[truck] - 40)

    def test_game_saved_before(self):
        """The ruins are whole in a game which did not know them."""
        saved = pack(self.world, self.camera)
        saved["items"] = [item[:8] for item in saved["items"] if item[8] is None]
        town = self.copy(saved).settlement
        self.assertEqual(self.town.holding, town.holding)
        self.assertEqual(list(range(len(town.items))), [item.id for item in town.items])

    def test_what_is_left_of_a_model(self):
        for kind in YIELD:
            shape = MAKERS[kind]()
            sizes = [len(lowest(shape, n / 6)) for n in range(1, 7)]
            self.assertEqual(sizes, sorted(sizes), kind)
            self.assertEqual(len(shape.vertices), sizes[-1], kind)


if __name__ == "__main__":
    unittest.main()
