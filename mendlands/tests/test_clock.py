import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "packages"))
from mendlands.clock import Clock, DAY_LENGTHS, MAX_TICKS_PER_FRAME


class ClockTest(unittest.TestCase):
    def test_equal_duration_with_different_frames(self):
        for day in DAY_LENGTHS:
            for rate in (30, 60, 144):
                with self.subTest(day=day, rate=rate):
                    clock = Clock(day_seconds=day)
                    for _ in range(day * rate):
                        clock.advance(1 / rate)
                    self.assertEqual((clock.tick, clock.minutes), (720, 1440))

    def test_day_length_changes_during_a_game(self):
        clock = Clock(day_seconds=120)
        for _ in range(60 * 60):
            clock.advance(1 / 60)
        clock.day_seconds = 600
        for _ in range(300 * 60):
            clock.advance(1 / 60)
        self.assertEqual(clock.minutes, 1440)

    def test_speeds_and_pause_preserve_fraction(self):
        for speed in (1, 2, 4, 8):
            with self.subTest(speed=speed):
                clock = Clock(speed=speed, day_seconds=120)
                clock.advance(1 / (12 * speed))
                clock.paused = True
                self.assertEqual(clock.advance(10), 0)
                clock.paused = False
                self.assertEqual(clock.advance(1 / (12 * speed)), 1)

    def test_frame_budget_retains_backlog(self):
        clock = Clock(speed=8, day_seconds=120)
        self.assertEqual(clock.advance(1), MAX_TICKS_PER_FRAME)
        while clock.advance(0):
            pass
        self.assertEqual(clock.tick, 48)
