"""Fixed-step accumulator: frames of any length become whole simulation steps."""

STEP = 1 / 60           # seconds of one simulation step
MOST = 5                # steps per frame; time beyond is dropped so a slow frame cannot snowball


class FixedClock:
    def __init__(self, step=STEP, most=MOST):
        self.step, self.most = step, most
        self.left = 0.          # time not yet simulated

    def advance(self, elapsed):
        """Number of steps due after `elapsed` seconds."""
        self.left += max(elapsed, 0.)
        due = int(self.left / self.step + 1e-9)     # tolerance for float rounding
        if due > self.most:
            self.left = 0.
            return self.most
        self.left = max(self.left - due * self.step, 0.)
        return due
