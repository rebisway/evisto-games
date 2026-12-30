"""Frame rate shown to the player."""
PERIOD = .5             # seconds between two values, for a number which can be read
SAVE_KEY = "mendlands_rate_choice"    # in ui.data, kept with the presentation


class FrameRate:
    def __init__(self):
        self.fps = self.worst = 0       # pictures per second; longest frame of the period, in milliseconds
        self.start = self.last = None
        self.frames = self.longest = 0

    def frame(self, now):
        """Count a frame which starts at `now`, in seconds."""
        if self.last is None:
            self.start = self.last = now
            return
        self.frames += 1
        self.longest = max(self.longest, now - self.last)
        self.last = now
        if now - self.start >= PERIOD:
            self.fps, self.worst = self.frames / (now - self.start), 1000 * self.longest
            self.start, self.frames, self.longest = now, 0, 0
