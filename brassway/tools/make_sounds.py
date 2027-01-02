"""Synthesises the sounds of the game into assets/sounds/. Needs numpy: python tools/make_sounds.py"""
from pathlib import Path
import wave

import numpy as np

OUT = Path(__file__).resolve().parents[1] / "assets" / "sounds"
RATE = 22050
rng = np.random.default_rng(1887)


def times(seconds):
    return np.arange(int(RATE * seconds)) / RATE


def noise(seconds, low=0., high=RATE / 2):
    """Noise kept between two frequencies. Made in the spectrum, so that it loops without a seam."""
    n = int(RATE * seconds)
    spectrum = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / RATE)
    spectrum[(f < low) | (f > high)] = 0
    out = np.fft.irfft(spectrum, n)
    return out / np.abs(out).max()


def burst(sound, at, decay, attack=0.005):
    """`sound` shaped by an envelope which starts at `at` seconds, wrapping round its end."""
    t = (times(len(sound) / RATE) - at) % (len(sound) / RATE)
    return sound * np.minimum(1, t / attack) * np.exp(-t / decay)


def ring(seconds, notes, decay):
    t = times(seconds)
    return sum(a * np.sin(2 * np.pi * f * t) for f, a in notes) * np.exp(-t / decay) * np.minimum(1, t / 0.002)


def chuff():
    # Two exhaust beats a turn of the flywheel at its working speed
    return sum(burst(noise(1.05, 90, 1800), at, 0.11, 0.02) * gain for at, gain in ((0., 1.), (0.525, 0.75)))


def fire():
    crackle = sum(burst(noise(3., 1200, 6000), at, 0.008, 0.001) * rng.uniform(0.2, 0.8)
                  for at in rng.uniform(0, 3, 26))
    return noise(3., 40, 320) * 0.35 + crackle


def gears():
    return noise(1., 300, 2500) * 0.12 + sum(burst(noise(1., 1500, 5000), i / 14, 0.006, 0.001) for i in range(14))


def rolling():
    return noise(1.6, 30, 220) * 0.6 + sum(burst(noise(1.6, 400, 2200), at, 0.03) for at in (0.1, 0.24, 0.9, 1.04))


def shovel():
    scrape = burst(noise(0.9, 700, 4500), 0.02, 0.12, 0.05) * 0.7
    return (scrape + burst(noise(0.9, 60, 900), 0.34, 0.13)) * (times(0.9) < 0.85)


def clank():
    return ring(0.6, ((310, 1.), (741, 0.6), (1187, 0.45), (1963, 0.2)), 0.11)


def bell():
    one = ring(1.6, ((880, 1.), (1760, 0.4), (2637, 0.2)), 0.35)
    two = ring(1.6, ((1320, 1.), (2640, 0.35)), 0.45)
    return one + np.roll(two * (times(1.6) < 1.3), int(0.2 * RATE))


# A slow waltz on a music box: one chord a bar (root, third, fifth), and its melody, as semitones from A4
BAR, BEAT = 2.4, 0.8
CHORDS = ((-12, -9, -5), (-16, -12, -9), (-21, -17, -14), (-14, -10, -7),
          (-12, -9, -5), (-19, -16, -12), (-17, -13, -10), (-12, -9, -5))
MELODY = ((12, 7, 3), (8, None, 12), (15, 10, 7), (14, None, 10),
          (12, 15, 19), (17, 12, 8), (11, 14, 17), (12, None, None))


def music():
    """Loops without a seam: the notes ringing past the end come back at the start."""
    out = np.zeros(int(RATE * BAR * len(CHORDS)))

    def note(semitones, at, gain, decay):
        f = 440 * 2 ** (semitones / 12)
        tone = ring(3., ((f, 1.), (2 * f, 0.25), (3 * f, 0.08)), decay) * gain
        np.add.at(out, (np.arange(len(tone)) + int(at * RATE)) % len(out), tone)

    for bar, (chord, tune) in enumerate(zip(CHORDS, MELODY)):
        start = bar * BAR
        note(chord[0] - 12, start, 0.7, 1.2)
        for beat in (1, 2):
            for pitch in chord[1:]:
                note(pitch, start + beat * BEAT, 0.22, 0.5)
        for beat, pitch in enumerate(tune):
            if pitch is not None:
                note(pitch, start + beat * BEAT, 0.6, 0.8)
    return out


SOUNDS = {"music": (music, 0.6), "chuff": (chuff, 0.7), "fire": (fire, 0.5), "hiss": (lambda: noise(2., 2500, 9000), 0.45),
          "gears": (gears, 0.5), "rolling": (rolling, 0.6), "shovel": (shovel, 0.7), "clank": (clank, 0.6),
          "bell": (bell, 0.5)}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, (make, peak) in SOUNDS.items():
        sound = make()
        with wave.open(str(OUT / f"{name}.wav"), "wb") as file:
            file.setnchannels(1)
            file.setsampwidth(2)
            file.setframerate(RATE)
            file.writeframes((sound / np.abs(sound).max() * peak * 32767).astype("<i2").tobytes())
    print("sounds:", ", ".join(SOUNDS))


if __name__ == "__main__":
    main()
