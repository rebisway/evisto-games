"""How sharp the picture of the scene is: fewer pixels are worked out where the graphics card cannot keep up, all of them where it can."""

STEPS = 1., .85, .7             # pixels worked out along a side, against those shown
SMOOTH = 1 / 56                 # seconds of a frame, on average
WINDOW, SPIKES = 40, 3          # frames watched, and the longest of them which do not count
WAIT, LONGEST = 8, 128          # smooth windows before a sharper picture is tried, and the most when the tries fail
WON = .95                       # a smaller picture which does not bring the frames under this part of what they were is of no use
HELD = 15                       # windows without another change after that


class Resolution:
    def __init__(self):
        self.restart()

    def restart(self):
        self.step = 0
        self.times = []
        self.before = None          # mean of the frames before the picture became smaller
        self.easy = self.held = 0   # windows
        self.wait = WAIT
        self.tried = False          # the last change was a sharper picture

    @property
    def value(self):
        return STEPS[self.step]

    def watch(self, dt, least):
        """Count a frame of `dt` seconds; `least` is the smallest picture of the level."""
        self.times.append(dt)
        if STEPS[self.step] < least:
            self.step = max(n for n, step in enumerate(STEPS) if step >= least)
        if len(self.times) < WINDOW:
            return
        mean = sum(sorted(self.times)[:-SPIKES]) / (WINDOW - SPIKES)
        self.times.clear()
        self.held = max(0, self.held - 1)
        if mean <= SMOOTH:
            self.go_sharper()
        elif self.before and mean > WON * self.before:
            # the pixels are not what is slow
            self.step -= 1
            self.before, self.held = None, HELD
        elif not self.held and self.step + 1 < len(STEPS) and STEPS[self.step + 1] >= least:
            if self.tried:
                self.wait = min(LONGEST, 2 * self.wait)
            self.step += 1
            self.before, self.easy, self.tried = mean, 0, False
        else:
            self.before = None

    def go_sharper(self):
        """After a smooth window: a try from time to time, less and less often while they fail."""
        self.before = None
        self.easy += 1
        if self.tried and self.easy > 1:
            self.tried, self.wait = False, WAIT
        if self.step and self.easy >= self.wait:
            self.step, self.easy, self.tried = self.step - 1, 0, True
