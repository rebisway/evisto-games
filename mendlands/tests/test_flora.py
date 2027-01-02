"""What is particular to each land: its plants, its meadow and its animals, and names which must not hide each other."""
from importlib import import_module
import inspect
import json
from pathlib import Path
import re
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands import animals_mesh, flora, nature_view, place_view, ruin_view
from mendlands.animals import SPECIES
from mendlands.land import LANDS, enter, here
from mendlands.places import PLANS
from mendlands.ruins import SOLID
from mendlands.shader_animals import LARGEST, MOST_BEND, parameters
from mendlands.texts import TEXTS
from mendlands.toolbar import ICONS

HERE = Path(__file__).parents[1]


class FloraTest(unittest.TestCase):
    def setUp(self):
        self.addCleanup(enter, LANDS[0])

    def test_each_land(self):
        """Every role has a model, a picture and a name of its own."""
        seen = set()
        for land in LANDS:
            enter(land)
            self.assertIn(here.CLIMATE, flora.CLIMATES)
            seen.add(here.CLIMATE)
            for role in flora.ROLES:
                self.assertIn(flora.species(role), nature_view.TREES)
                self.assertIn(flora.pictured(role), ICONS)
                if flora.species(role) != role:
                    self.assertTrue(all(f"{role}@{land}" in texts for texts in TEXTS.values()), (land, role))
            for role in SPECIES:
                if flora.animal(role) != role:
                    self.assertIn(flora.animal(role), animals_mesh.NUMBERS)
                    self.assertTrue(all(f"{role}@{land}" in texts for texts in TEXTS.values()), (land, role))
        self.assertEqual(len(LANDS), len(seen))

    def test_plants_are_as_large_as_their_shade(self):
        """A model fills about the room that its role takes."""
        from mendlands.plants import KINDS
        for climate in flora.CLIMATES.values():
            for role, name in climate.items():
                *_, (vertices, indices) = nature_view.TREES[name](0, 3)
                high, radius, _ = KINDS[role]
                self.assertLess(max(vertices[1::8]), 2.1 * high + 1.5, name)
                self.assertLess(max(map(abs, vertices[::8])), 2.2 * radius + .6, name)
                self.assertLess(max(indices), len(vertices) // 8)

    def test_animals(self):
        for name, number in animals_mesh.NUMBERS.items():
            points = []
            for level in range(3):
                *_, (vertices, indices) = animals_mesh.unpacked(name, level)
                self.assertLess(max(indices), len(vertices) // 8)
                points.append(len(vertices))
            self.assertGreater(points[0], points[1])
            self.assertGreater(points[1], points[2])
            x, long = vertices[0], sum(v * v for v in vertices[3:6]) ** .5
            self.assertAlmostEqual(x, (long - animals_mesh.MIDDLE) / animals_mesh.WIDE, 1)
        values = parameters("carp", LARGEST, 4, 6.2, 9., 9., -9., 9., 9., 9., 9.)
        self.assertTrue(all(value == int(value) and 0 <= value < 2 ** 24 for value in values))
        self.assertLess(values[3], 2 ** 23)
        self.assertGreater(MOST_BEND, 1.7)

    def test_no_model_hides_another(self):
        """Two modules which give the same name would take the place of each other, see place_view.MAKERS."""
        for view, kinds in ((place_view, PLANS), (ruin_view, SOLID)):
            source = inspect.getsource(view)
            modules = re.search(r"for \w+ in \(([\w, ]+)\) for (?:kind|name) in (?:PLANS|SOLID)", source)[1].split(", ")
            found = {}
            for module in modules:
                for kind in kinds:
                    if hasattr(import_module("mendlands." + module), kind):
                        found.setdefault(kind, []).append(module)
            self.assertEqual({}, {kind: where for kind, where in found.items() if len(where) > 1})

    def test_channels_of_the_probes(self):
        """The channels are shared by the whole presentation: those of a probe are named after it."""
        for path in (HERE / "probes").glob("*.json"):
            probe = json.loads(path.read_text(encoding="utf-8"))
            for check in probe.get("checks", ()):
                if path.stem in OLD:
                    continue
                self.assertTrue(check["channel"].startswith((f"probe_{path.stem}", "mendlands_")), (path.stem, check["channel"]))


# probes of the engine itself, from before these names
OLD = "compute_latency", "cursor_walk", "ecology_cost", "jolt_groups", "pick_canvas", "scene_cost", "scene_hover", "scene_update", "smooth_edges"

if __name__ == "__main__":
    unittest.main()
