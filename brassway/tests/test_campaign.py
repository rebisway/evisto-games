"""Scenario 1: steps latch in order, missions follow each other and are saved."""
from pathlib import Path
import sys
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "packages")]

from brassway.sim import saving
from brassway.sim.mission.campaign import MISSIONS, Campaign
from brassway.sim.simulation import Simulation
from brassway.texts import en, fr


from brassway.sim.documents import PAPERS

class CampaignTest(unittest.TestCase):
    def test_steps_latch_in_order(self):
        simulation, campaign = Simulation(), Campaign(4)          # 01.05
        simulation.rail.lift.winch.fitted.pop()
        self.assertEqual("", campaign.update(simulation))
        self.assertEqual("brake", campaign.next.id)
        simulation.rail.lift.winch.fit()
        campaign.update(simulation)
        self.assertEqual("hold", campaign.next.id)
        lift = simulation.rail.lift
        lift.height, lift.locked = 2., False
        campaign.update(simulation)
        lift.height, lift.locked = 4., True
        lift.height = simulation.rail.lift.height
        self.assertEqual("level", campaign.next.id)

    def test_mission_completes(self):
        simulation, campaign = Simulation(), Campaign(8)          # 01.09
        freight = simulation.rail.freight
        freight.tied, freight.sensed, freight.braked = False, True, True
        self.assertEqual("01_09", campaign.update(simulation))
        self.assertEqual("01_10", campaign.mission[0])

    def test_saved_with_the_game(self):
        simulation = Simulation()
        simulation.campaign = Campaign(3, ["transmission"])
        other = Simulation()
        self.assertEqual("loaded", saving.resume(other, simulation.state()))
        self.assertEqual((3, {"transmission"}), (other.campaign.index, other.campaign.done))

    def test_every_mission_and_paper_has_its_texts(self):
        for texts in (fr.TEXTS, en.TEXTS):
            for name, _ in MISSIONS:
                self.assertIn(f"mission_{name}", texts)
            for name in PAPERS:
                self.assertIn(f"paper_{name}_title", texts)


if __name__ == "__main__":
    unittest.main()
