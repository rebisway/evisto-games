"""Scenario 1 from end to end, by the actions of the game, saved and resumed between two missions."""
from pathlib import Path
import sys
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "packages")]

from brassway.game.game import new_game
from brassway.sim import saving
from brassway.sim.freight import BUFFER
from brassway.sim.mission.gauge import NOTES, Survey

AWAY = (4., 0.9, -2.)           # where the walker is out of the way of the wagon and the gates


class Play:
    def __init__(self, test):
        self.test, self.game = test, new_game()
        self.game.player.place(AWAY)

    @property
    def rail(self):
        return self.game.rail

    @property
    def lift(self):
        return self.game.rail.lift

    def until(self, done, push=0, what="", seconds=60):
        for _ in range(seconds * 60):
            if done():
                return
            self.game.step(push=push)
        pose = self.rail.pose()[0]
        self.test.fail(f"{what}: mission {self.game.campaign.mission[0]}, notice {self.rail.notice!r}, "
                       f"wagon {self.rail.cargo} at z {pose[2]:.1f}, lift {self.lift.floor}/{self.lift.status}")

    def push(self, way, done, what):
        self.rail.braked = False
        self.until(done, way, what)
        self.rail.braked = True
        self.until(lambda: not self.rail.speed, what=what + " (stop)")

    def order(self, control):
        self.test.assertTrue(self.game.operate(control), f"{control}: {self.rail.notice} ({self.game.campaign.mission[0]})")

    def finish(self, mission):
        """Waits for the mission to be complete, then saves and resumes."""
        self.until(lambda: self.game.campaign.mission[0] != mission or self.game.campaign.finished, what=mission,
                   seconds=5)
        other = new_game()
        self.test.assertEqual("loaded", saving.resume(other, self.game.state()), mission)
        self.game = other


class ScenarioTest(unittest.TestCase):
    def test_from_the_survey_to_the_two_flows(self):
        p = Play(self)
        p.game.survey = Survey({name: 100 for name in NOTES[:3]} | {NOTES[3]: True})
        self.assertFalse(p.rail.throw())                    # the bolt of the lever
        for drum in range(3):
            for _ in range(2):
                p.rail.locks.turn("lever", drum)
        p.finish("01_01")
        # 01.02 both branches of the points
        p.rail.throw()
        p.push(1, lambda: p.rail.front.edge == "factory", "to the factory")
        p.push(-1, lambda: p.rail.pose()[0][2] < 6., "back to the start")
        p.rail.throw()
        p.push(1, lambda: p.rail.front.edge == "north", "north")
        for drum, count in enumerate((1, 2)):
            for _ in range(count):
                p.rail.locks.turn("stop", drum)
        p.finish("01_02")
        # 01.03 onto the platform and off again
        for _ in range(1):
            p.rail.locks.turn("joint", 0)
        for _ in range(2):
            p.rail.locks.turn("joint", 1)
        p.push(1, lambda: p.rail.aboard, "onto the platform")
        p.push(-1, lambda: p.rail.cargo == "low", "off the platform")
        p.finish("01_03")
        # 01.04 the winch, the steam, a first lift of the empty platform
        for _ in range(1):
            p.rail.locks.turn("winch", 0)
        for _ in range(1):
            p.rail.locks.turn("winch", 1)
        for _ in range(1):
            p.rail.locks.turn("winch", 2)
        winch = p.lift.winch
        while len(winch.fitted) < 3:
            winch.fit()
        winch.boiler.shovel()
        winch.boiler.open = True
        p.until(lambda: winch.boiler.running, what="pressure")
        p.order("lock")
        p.order("up")
        p.until(lambda: p.lift.height >= 1., what="raise")
        p.finish("01_04")
        # 01.05 the brake, a stop on the way, the high landing
        p.lift.winch.fit()
        p.lift.winch.boiler.shovel()
        if p.lift.motion:
            p.order("up")                   # stops
        p.until(lambda: "hold" in p.game.campaign.done, what="held between the landings", seconds=2)
        p.order("up")
        p.until(lambda: p.lift.floor == "high", what="to the top")
        p.order("lock")
        p.finish("01_05")
        # 01.06 the wagon chocked on the platform, then lifted
        p.lift.winch.boiler.shovel()
        p.order("call_low")
        p.until(lambda: p.lift.floor == "low" and not p.lift.motion, what="platform down")
        p.order("lock")
        p.push(1, lambda: p.rail.aboard, "aboard")
        p.rail.freight.chocked = True
        p.order("lock")
        p.order("up")
        p.finish("01_06")
        # 01.07 the nacelle from its stand to the top, with its rider
        p.lift.winch.boiler.shovel()
        p.until(lambda: p.lift.floor == "high" and not p.lift.motion, what="up with the wagon")
        p.order("call_low")
        p.until(lambda: p.lift.floor == "low" and not p.lift.motion, what="down with the wagon")
        p.order("lock")
        p.rail.freight.chocked = False
        p.push(-1, lambda: p.rail.pose()[0][2] < 5.5, "to the stand")
        self.assertEqual("", p.rail.freight.handle_nacelle(p.rail.pose()[0], p.rail.speed, p.rail.cargo))
        p.until(lambda: p.rail.freight.travel >= 1., what="loading")
        self.assertEqual("", p.rail.freight.strap())
        p.push(1, lambda: p.rail.aboard, "loaded aboard")
        p.rail.freight.chocked = True
        p.game.player.place((-1.1, 0.9, 30.))
        p.game.board()
        self.assertIsNotNone(p.game.ride, f"boarding: {p.rail.notice}")
        p.until(lambda: p.game.ride.seated, what="seated")
        p.lift.winch.boiler.shovel()
        self.assertTrue(p.game.request_lift(), p.rail.notice)      # locks
        if p.lift.locked and p.lift.floor == "low":
            self.assertTrue(p.game.request_lift(), p.rail.notice)  # goes up
        p.until(lambda: p.lift.floor == "high" and not p.lift.motion, what="riding up")
        self.assertTrue(p.game.request_lift(), p.rail.notice)      # locks at the top
        p.finish("01_07")
        # 01.08 the nacelle onto the hangar, the empty wagon back down
        p.game.leave()
        p.until(lambda: not p.game.ride, what="leaving the wagon")
        p.game.player.place(AWAY)
        p.rail.freight.chocked = False
        p.push(1, lambda: p.rail.cargo == "high", "off at the top")
        self.assertEqual("", p.rail.freight.strap())
        self.assertEqual("", p.rail.freight.handle_nacelle(p.rail.pose()[0], p.rail.speed, p.rail.cargo))
        p.lift.winch.boiler.shovel()
        p.push(-1, lambda: p.rail.aboard, "back aboard")
        p.rail.freight.chocked = True
        p.order("lock")
        p.order("down")
        p.until(lambda: p.lift.floor == "low" and not p.lift.motion, what="down again")
        p.order("lock")
        p.rail.freight.chocked = False
        p.push(-1, lambda: p.rail.cargo == "low", "off at the bottom")
        p.finish("01_08")
        # 01.09 the crate into the buffer area, the cart braked
        x0, x1, z0, z1 = BUFFER
        freight = p.rail.freight
        freight.tied, freight.crate, freight.braked = False, ((x0 + x1) / 2, 0.25, (z0 + z1) / 2), True
        p.finish("01_09")
        # 01.10 the empty wagon moves, then the load leaves again
        p.push(-1, lambda: p.game.campaign.done >= {"waiting", "empty"}, "the empty wagon leaves")
        freight = p.rail.freight
        freight.tied, freight.crate, freight.cart = True, None, (-3., 3., 0.)
        p.finish("01_10")
        self.assertTrue(p.game.campaign.finished)


if __name__ == "__main__":
    unittest.main()
