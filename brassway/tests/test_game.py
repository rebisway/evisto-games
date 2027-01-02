"""The script of the presentation, played with a stand-in for `ui`."""
from pathlib import Path
import json
import re
import sys
import unittest

ROOT = Path(__file__).parents[1]
sys.path[:0] = [str(ROOT / "packages"), str(ROOT / "tests")]

from brassway.texts import TEXTS
from fakes import Ui


class GameTest(unittest.TestCase):
    def play(self, language, menu=False):
        presentation = json.loads((ROOT / "presentation.json").read_text(encoding="utf-8"))
        ui = Ui(language)
        script = {"ui": ui}
        exec(presentation["slides"][0]["widgets"][0]["code"], script)
        if not menu:
            script["game"].menu.open("")
        script["draw"](ui)
        return ui, script["draw"]

    def test_languages(self):
        self.assertEqual(TEXTS["en"].keys(), TEXTS["fr"].keys())
        self.assertIn(TEXTS["en"]["click"], self.play("en-us")[0].written)
        self.assertIn(TEXTS["fr"]["click"], self.play("fr-fr")[0].written)

    def test_menu(self):
        ui, draw = self.play("", menu=True)
        self.assertEqual(("title", True), (ui.shared["test.game.menu"], ui.shared["test.game.sim.paused"]))
        ui.pressed = "enter"                # new game: nothing is saved yet
        draw(ui)
        ui.pressed = ""
        draw(ui)
        self.assertEqual(("", False), (ui.shared["test.game.menu"], ui.shared["test.game.sim.paused"]))
        ui.pressed = "p"
        draw(ui)
        ui.pressed = "down"
        draw(ui)
        ui.pressed = "enter"                # save from the pause menu
        draw(ui)
        self.assertEqual(("pause", "saved"), (ui.shared["test.game.menu"], ui.shared["test.game.save.status"]))
        ui.pressed = "escape"
        draw(ui)
        ui.pressed = ""
        draw(ui)
        self.assertEqual("", ui.shared["test.game.menu"])

    def test_channels_and_pause(self):
        ui, draw = self.play("")
        self.assertEqual(sorted(ui.registered), sorted([*ui.shared, "test.game.player.look", "test.game.player.place", "test.s1.winch.fit", "test.s1.steam.ready", "test.s1.freight.ready", "test.s1.aim", "test.s1.locks.open", "test.s1.push"]))
        ui.pressed = "p"
        draw(ui)
        ui.pressed, ui.held = "", {"z"}
        draw(ui)
        self.assertEqual((1, True, 0.), tuple(ui.shared[f"test.game.{n}"] for n in ("sim.ticks", "sim.paused", "player.z")))

    def test_both_layouts(self):
        for key, axis, sign in (("z", "z", 1), ("w", "z", 1), ("up", "z", 1), ("s", "z", -1),
                                ("q", "x", -1), ("a", "x", -1), ("d", "x", 1)):
            ui, draw = self.play("")
            ui.held = {key}
            for _ in range(60):
                draw(ui)
            self.assertAlmostEqual(3.2 * sign, ui.shared[f"test.game.player.{axis}"], 1, key)

    def test_placement_order(self):
        ui, draw = self.play("")
        ui.shared["test.game.player.place"] = "4.5 0.9 22 180 0"
        draw(ui)
        self.assertEqual((4.5, 22, 3.142), tuple(ui.shared[f"test.game.player.{n}"] for n in ("x", "z", "yaw")))
        self.assertEqual("", ui.shared["test.game.player.place"])

    def test_push_the_wagon(self):
        ui, draw = self.play("")
        ui.shared["test.game.player.place"] = "0 0.9 2.6 0 -30"
        draw(ui)
        ui.held = {"e"}
        draw(ui)
        self.assertEqual(("wagon", "brake_on"), (ui.shared["test.game.target"], ui.shared["test.game.notice"]))
        game = draw.__globals__["game"]
        game.simulation.rail.braked = False
        for _ in range(30):
            draw(ui)
        self.assertGreater(ui.shared["test.s1.wagon.z"], 4.9)

    def test_lever_acts_once_per_press(self):
        ui, draw = self.play("")
        ui.shared["test.s1.locks.open"] = "1"
        ui.shared["test.game.player.place"] = "-1.3 0.9 6.6 0 -30"
        draw(ui)
        self.assertEqual("lever", ui.shared["test.game.target"])
        ui.held = {"e"}
        for _ in range(5):
            draw(ui)
        self.assertEqual("branch", ui.shared["test.s1.switch.position"])
        ui.held = set()
        draw(ui)
        ui.held = {"e"}
        draw(ui)
        self.assertEqual("main", ui.shared["test.s1.switch.position"])

    def test_click_that_captures_does_not_act(self):
        ui, draw = self.play("")
        ui.shared["test.s1.locks.open"] = "1"
        ui.shared["test.game.player.place"] = "-1.3 0.9 6.6 0 -30"
        ui.moves = (0., 0., True, False)
        for _ in range(3):
            draw(ui)
        self.assertEqual("main", ui.shared["test.s1.switch.position"])
        for left in (False, True):
            ui.moves = (0., 0., left, False)
            draw(ui)
        draw(ui)
        self.assertEqual("branch", ui.shared["test.s1.switch.position"])

    def test_get_on_ride_and_get_off(self):
        ui, draw = self.play("")
        ui.shared["test.game.player.place"] = "-1.3 0.9 4.8 90 -66"
        draw(ui)
        self.assertEqual("step", ui.shared["test.game.target"])
        ui.held = {"e"}
        draw(ui)
        ui.held = set()
        for _ in range(60):
            draw(ui)
        self.assertEqual(("wagon", "seat"), (ui.shared["test.game.player.vehicle"], ui.shared["test.game.player.seat"]))
        game = draw.__globals__["game"]
        game.simulation.rail.braked = False
        game.simulation.player.yaw = 0.
        ui.held = {"z"}
        for _ in range(30):
            draw(ui)
        self.assertGreater(ui.shared["test.s1.wagon.z"], 4.9)
        game.simulation.rail.braked = True
        ui.held = set()
        for _ in range(30):         # the brake stops the wagon
            draw(ui)
        ui.held = {"e"}
        draw(ui)
        ui.held = set()
        for _ in range(60):
            draw(ui)
        self.assertEqual(("", ""), (ui.shared["test.game.player.vehicle"], ui.shared["test.game.player.seat"]))
        self.assertLess(ui.shared["test.game.camera.jump"], 0.1)

    def test_mouse_and_escape(self):
        ui, draw = self.play("")
        self.assertNotIn("escape", ui.captured_keys)
        ui.moves = (0.1, 0., False, False)
        draw(ui)
        draw(ui)
        self.assertIn("escape", ui.captured_keys)
        self.assertAlmostEqual(0.44, ui.shared["test.game.player.yaw"])


class ChannelTest(unittest.TestCase):
    def test_every_name_is_prefixed_and_written_once(self):
        source = (Path(__file__).resolve().parents[1] / "packages/brassway/game/channels.py").read_text(encoding="utf-8")
        table = source[source.index("CHANNELS = {"):source.index("def register")]
        names = re.findall(r'"(test\.[\w.]+)"', table)
        self.assertEqual(sorted(set(names)), sorted(names))
        self.assertEqual([], [n for n in names if not n.startswith(("test.game.", "test.s1."))])

if __name__ == "__main__":
    unittest.main()
