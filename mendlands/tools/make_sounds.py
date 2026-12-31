"""Makes the sounds and the two pieces of music of assets/sounds, from nothing but arithmetic: python tools/make_sounds.py [name ...]"""
from array import array
import math
from pathlib import Path
from random import Random
import sys
import wave

RATE = 22050
FOLDER = Path(__file__).parents[1] / "assets/sounds"


def silence(seconds):
    return [0.] * int(RATE * seconds)


def noise(seconds, seed):
    rng = Random(seed)
    return [rng.uniform(-1, 1) for _ in range(int(RATE * seconds))]


def low(samples, cut):
    """Low-pass; `cut` in hertz, or a function of the time."""
    found, kept, steady = [], 0., None if callable(cut) else 1 - math.exp(-math.tau * cut / RATE)
    for n, v in enumerate(samples):
        part = steady if steady is not None or n % 32 else 1 - math.exp(-math.tau * cut(n / RATE) / RATE)
        if steady is None and not n % 32:
            held = part
        kept += (steady if steady is not None else held) * (v - kept)
        found.append(kept)
    return found


def high(samples, cut):
    return [a - b for a, b in zip(samples, low(samples, cut))]


def ring(samples, pitch, width):
    """Two-pole resonance around a pitch."""
    r = math.exp(-math.pi * width / RATE)
    a, b, gain = 2 * r * math.cos(math.tau * pitch / RATE), -r * r, 1 - r
    one = two = 0.
    found = []
    for v in samples:
        one, two = gain * v + a * one + b * two, one
        found.append(one)
    return found


def add(to, samples, at=0., gain=1., round_=False):
    """Mix samples in at a time; `round_` brings what goes past the end back to the beginning."""
    start, long = int(RATE * at), len(to)
    for n, v in enumerate(samples, start):
        if n >= long:
            if not round_:
                break
            n %= long
        to[n] += gain * v
    return to


def loop(samples, seconds):
    """A loop without a seam: the end melts into the beginning."""
    fade = len(samples) - int(RATE * seconds)
    body = samples[:len(samples) - fade]
    for n in range(fade):
        t = n / fade
        body[n] = samples[n] * math.sqrt(t) + samples[len(body) + n] * math.sqrt(1 - t)
    return body


def tone(pitch, seconds, shape, partials=((1, 1.),)):
    """`pitch` and `shape` (loudness) are functions of the part of the time which has gone by."""
    found, phase, count = [], 0., int(RATE * seconds)
    for n in range(count):
        t = n / count
        phase += math.tau * pitch(t) / RATE
        found.append(shape(t) * sum(part * math.sin(k * phase) for k, part in partials))
    return found


def fading(samples, seconds, attack=.002):
    """A blow which dies away: `seconds` to lose most of it."""
    return [v * min(1., n / (RATE * attack)) * math.exp(-4 * n / (RATE * seconds)) for n, v in enumerate(samples)]


# --- what goes on

def wind():
    long, over = 16., 3.
    base = noise(long + over, 1)

    def gust(t):
        return .5 + .3 * math.sin(math.tau * t / 8 + 1) + .2 * math.sin(math.tau * t / 16 * 5)
    body = low(low(base, lambda t: 130 + 520 * gust(t)), 900)
    whistle = ring(base, 540, 60)
    return loop([v * (.35 + .65 * gust(n / RATE)) * 3 + .55 * w * gust(n / RATE) ** 3 for n, (v, w) in enumerate(zip(body, whistle))], long)


def rain():
    long, rng = 8., Random(2)
    found = [.35 * v for v in loop(high(low(noise(long + 1, 3), 5200), 700), long)]
    for _ in range(1500):
        pitch = rng.uniform(900, 3600)
        add(found, fading(tone(lambda t, p=pitch: p * (1 + .3 * t), .03, lambda t: 1.), .012), rng.uniform(0, long), .05 * rng.random() ** 2, True)
    return found


def thunder():
    """A crack, then a roll which goes away."""
    found = [5 * v * min(1., n / 600) * math.exp(-1.1 * n / RATE) * (.6 + .4 * math.sin(math.tau * 1.7 * n / RATE)) for n, v in enumerate(low(noise(5., 80), 140))]
    return add(found, fading(high(noise(.5, 81), 300), .3), 0, .35)


def water():
    long, rng = 9., Random(4)
    found = [.13 * v for v in loop(ring(noise(long + 1, 5), 700, 900), long)]
    for _ in range(620):
        pitch, lasts = 340 * 2 ** rng.uniform(0, 2.3), rng.uniform(.03, .13)
        add(found, tone(lambda t, p=pitch: p * (1 + .55 * t * t), lasts, lambda t: math.sin(math.pi * t) * (1 - t)), rng.uniform(0, long), .20 * rng.random() ** 2, True)
    return found


def fire():
    long, rng = 7., Random(6)
    found = [.5 * v for v in loop(low(noise(long + 1, 7), 210), long)]
    for _ in range(170):
        burst = fading(high(noise(rng.uniform(.004, .03), rng.random()), rng.uniform(700, 2600)), .012)
        add(found, burst, rng.uniform(0, long), .75 * rng.random() ** 3 + .03, True)
    return found


def insects():
    """Grasshoppers of a warm day."""
    long, rng, found = 10., Random(8), silence(10)
    for voice in range(5):
        t, pitch = rng.uniform(0, 1), rng.uniform(4300, 6800)
        while t < long:
            lasts = rng.uniform(.5, 1.4)
            hiss = ring(noise(lasts, rng.random()), pitch, 700)
            beat = rng.uniform(17, 27)
            hiss = [v * math.sin(math.pi * n / len(hiss)) * max(0., math.sin(math.tau * beat * n / RATE)) ** 2 for n, v in enumerate(hiss)]
            add(found, hiss, t, 1.4, True)
            t += lasts + rng.uniform(.5, 2.4)
    return found


def crickets():
    """The same at night: slow, clear, one answers the other."""
    long, rng, found = 10., Random(9), silence(10)
    for voice, (pitch, every) in enumerate(((4150, 1.), (4480, 1.25), (3890, 2.))):
        for k in range(round(long / every)):
            for pulse in range(3 + voice % 2):
                chirp = tone(lambda t, p=pitch: p * (1 - .02 * t), .026, lambda t: math.sin(math.pi * t) ** 2)
                add(found, chirp, k * every + .31 * voice + .042 * pulse, .34 - .08 * voice, True)
    return found


# --- voices

def call(notes, seconds):
    """A bird: (time, from this pitch, to this one, length, trembling)."""
    found = silence(seconds)
    for at, first, last, lasts, shake in notes:
        add(found, tone(lambda t, a=first, b=last, s=shake: a * (b / a) ** t * (1 + s * math.sin(math.tau * 28 * t)), lasts, lambda t: math.sin(math.pi * t) ** .8, ((1, 1.), (2, .12))), at)
    return echo(found, .10, .16)


def echo(samples, delay, gain):
    found = samples + silence(delay * 3)
    shift = int(RATE * delay)
    for n in range(shift, len(found)):
        found[n] += gain * found[n - shift]
    return found


def bird(number):
    return call((((0, 3300, 4300, .09, 0), (.13, 4200, 3500, .11, 0), (.30, 3300, 4400, .09, 0), (.43, 4300, 3400, .14, 0)),
                 ((0, 2700, 2650, .16, .01), (.20, 3400, 3300, .12, 0), (.36, 2900, 2500, .30, .02)),
                 tuple((.07 * n, 5200 - 90 * n, 4300 - 70 * n, .05, 0) for n in range(11)),
                 ((0, 2300, 3100, .12, 0), (.17, 3000, 3900, .10, .03), (.33, 3700, 2600, .26, .05), (.66, 3100, 3300, .14, 0)))[number - 1], 1.)


def frog(number):
    found, pitch = silence(.7), (430, 330)[number - 1]
    for k in range(2 + number % 2):
        croak = tone(lambda t: pitch * (1 + .12 * math.sin(math.pi * t)), .20, lambda t: math.sin(math.pi * t) ** .6 * (.45 + .55 * math.sin(math.tau * 9 * t) ** 2), ((1, .6), (2, 1.), (3, .7), (5, .35), (7, .15)))
        add(found, croak, .27 * k, .4)
    return found


def owl():
    found = silence(2.2)
    for at, lasts in ((0, .42), (.75, .13), (.95, .75)):
        add(found, tone(lambda t: 372 * (1 + .03 * math.sin(math.pi * t)) * (1 + .008 * math.sin(math.tau * 6 * t)), lasts, lambda t: math.sin(math.pi * t) ** .7, ((1, 1.), (2, .10), (3, .05))), at)
    return echo(found, .17, .22)


def splash():
    found = fading(low(noise(.6, 11), 2600), .22, .01)
    return add(found, tone(lambda t: 300 + 700 * t, .12, lambda t: math.sin(math.pi * t)), .06, .5)


# --- work

def shovel(number):
    """The blade goes in, then the earth slides."""
    found = silence(.7)
    add(found, fading(high(noise(.22, 20 + number), 900), .12), 0, .8)
    add(found, fading(ring(noise(.1, 22), 2300 + 300 * number, 200), .08), .02, 1.4)
    slide = [v * math.sin(math.pi * n / (.3 * RATE)) for n, v in enumerate(low(noise(.3, 24 + number), 1500))]
    return add(found, slide, .33, .9)


def hammer(number):
    found = fading(ring(noise(.3, 30 + number), 190 + 40 * number, 90), .09)
    add(found, fading(ring(noise(.2, 31), 780 + 120 * number, 220), .05), 0, 1.)
    return add(found, fading(high(noise(.03, 32), 1800), .008), 0, .8)


def saw():
    found = silence(.9)
    for at, tone_ in ((0, 1500), (.42, 1900)):
        teeth = ring(noise(.36, at), tone_, 900)
        add(found, [v * math.sin(math.pi * n / len(teeth)) * (.5 + .5 * math.sin(math.tau * 75 * n / RATE)) for n, v in enumerate(teeth)], at, 2.2)
    return found


def clink(number):
    """A piece of scrap thrown in a bag."""
    found = fading(low(noise(.25, 40 + number), 1200), .09)
    for k, pitch in enumerate((1130, 1720, 2540)):
        add(found, fading(tone(lambda t, p=pitch * (1 + .11 * number): p, .3, lambda t: 1.), .10 - .02 * k), .012 * k, .28)
    return found


def pump():
    found = silence(1.1)
    add(found, [v * math.sin(math.pi * n / (.4 * RATE)) for n, v in enumerate(ring(noise(.4, 50), 420, 160))], 0, 2.)
    return add(found, fading(ring(noise(.5, 51), 900, 500), .3, .05), .5, 1.6)


def engine():
    """A diesel at work, in a loop."""
    long, found = 4., []
    turn = noise(4., 60)
    for n in range(int(RATE * long)):
        t = n / RATE
        beat = 13. * t % 1
        found.append(math.exp(-7 * beat) * math.sin(math.tau * 52 * t) + .5 * math.exp(-10 * beat) * math.sin(math.tau * 91 * t) + .22 * math.sin(math.tau * 26 * t) + .16 * turn[n] * math.exp(-5 * beat))
    return low(found, 900)


def rope():
    """Steel cable under load: it creaks."""
    found = silence(1.)
    for k in range(9):
        add(found, fading(ring(noise(.08, 70 + k), 520 + 60 * math.sin(2 * k), 60), .06), .08 * k + .02 * math.sin(3 * k) + .03, 1.6)
    return found


# --- signs and music

def pluck(pitch, seconds, bright=.35):
    """A soft plucked note, between a harp and a thumb piano."""
    count = int(RATE * seconds)
    parts = ((1, 1., 1.), (2, bright, 1.8), (3, bright * .5, 2.6), (4.02, bright * .22, 4.))
    return [min(1., n / 90) * sum(gain * math.exp(-3.2 * fall * n / count) * math.sin(math.tau * pitch * k * n / RATE) for k, gain, fall in parts) for n in range(count)]


def pad(pitches, seconds):
    """A chord held by slow strings."""
    count, found = int(RATE * seconds), silence(seconds)
    for voice, pitch in enumerate(pitches):
        for shift in (-.13, .11):
            wave_ = [math.sin(math.tau * (pitch * (1 + shift / 100)) * n / RATE + voice) + .22 * math.sin(math.tau * 2 * pitch * n / RATE) for n in range(count)]
            add(found, wave_, 0, .5)
    return [v * min(1., n / (.35 * count), (count - n) / (.35 * count)) for n, v in enumerate(found)]


def note_pitch(name):
    """Hertz of "A3", "C#4"..."""
    step = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}[name[0]] + name.count("#")
    return 440 * 2 ** ((step - 9) / 12 + int(name[-1]) - 4)


def sign(names, gap):
    found = silence(gap * len(names) + 1.8)
    for n, name in enumerate(names):
        add(found, pluck(note_pitch(name), 1.7), gap * n, .5)
    return echo(found, .19, .25)


def music(chords, melody, beat, seed):
    """`chords`: names of four notes, each for 8 beats. `melody`: (beat, note). A slow broken chord goes under it."""
    long = 8 * beat * len(chords)
    found, rng = silence(long + 4), Random(seed)
    for n, names in enumerate(chords):
        pitches = [note_pitch(name) for name in names.split()]
        add(found, pad(pitches[:3], 8 * beat + 1.6), 8 * beat * n, .13)
        for k, voice in enumerate((0, 2, 1, 3, 2, 1, 3, 2)):
            add(found, pluck(pitches[voice], 2.2, .2), beat * (8 * n + k) + rng.uniform(0, .025), .15 + .04 * (k == 0))
    for at, name in melody:
        add(found, pluck(note_pitch(name), 3., .45), beat * at + rng.uniform(0, .02), .36)
    return echo(found, .31, .28)


def morning():
    chords = "D3 A3 F#4 A4", "G3 B3 D4 B4", "B3 D4 F#4 A4", "A3 C#4 E4 A4", "G3 D4 B4 G4", "D3 A3 F#4 D4", "E3 B3 G4 B4", "A3 E4 C#4 A4", "D3 A3 F#4 A4", "G3 B3 D4 G4", "A3 E4 C#4 E4", "D3 A3 D4 F#4"
    melody = (4, "A4"), (6, "B4"), (8, "D5"), (12, "B4"), (15, "A4"), (16, "F#4"), (22, "E4"), (24, "A4"), (30, "C#5"), (32, "D5"), (36, "E5"), (38, "D5"), (40, "A4"), (47, "F#4"), (48, "G4"), (52, "B4"), (55, "D5"), (56, "C#5"), (60, "A4"), (64, "F#5"), (68, "E5"), (70, "D5"), (72, "B4"), (78, "A4"), (80, "E5"), (84, "C#5"), (88, "D5")
    return music(chords, melody, .56, 1)


def evening():
    chords = "A3 E4 C4 G4", "F3 C4 A4 E4", "D3 A3 F4 C4", "E3 B3 G4 D4", "A3 E4 C4 G4", "F3 C4 A4 G4", "G3 D4 B3 F4", "C3 G3 E4 B4", "F3 C4 A4 E4", "E3 B3 G4 E4", "A3 E4 C4 E4"
    melody = (3, "E5"), (6, "D5"), (8, "C5"), (13, "A4"), (16, "F4"), (20, "A4"), (24, "B4"), (30, "G4"), (32, "E5"), (37, "G5"), (40, "A5"), (45, "E5"), (48, "D5"), (54, "B4"), (56, "C5"), (62, "E5"), (64, "A4"), (70, "G4"), (72, "G4"), (76, "E4"), (80, "A4")
    return music(chords, melody, .66, 2)


def story():
    """Slow strings and a few low notes, for the first scene. It goes round: the end of the last chord is under the first one."""
    beat, chords = 1.05, ("A2 E3 C4", "F2 C3 A3", "D3 A3 F4", "E3 B3 G4", "A2 E3 C4", "C3 G3 E4", "F2 C3 A3", "E3 G#3 B3")
    long, tail = 8 * beat * len(chords), 3.
    found = silence(long + tail)
    for n, names in enumerate(chords):
        pitches = [note_pitch(name) for name in names.split()]
        add(found, pad(pitches, 8 * beat + tail), 8 * beat * n, .16)
        add(found, pluck(pitches[0] * 2, 4., .25), 8 * beat * n + .4, .20)
    for at, name in ((4, "E4"), (6, "C4"), (12, "A3"), (18, "F4"), (21, "E4"), (28, "B3"), (34, "A4"), (38, "G4"), (42, "E4"), (45, "D4"), (50, "C4"), (54, "A3"), (60, "B3")):
        add(found, pluck(note_pitch(name), 3.6, .3), beat * at, .26)
    found = echo(found, .42, .30)
    count = int(RATE * long)
    return [v + (found[count + n] if count + n < len(found) else 0.) for n, v in enumerate(found[:count])]


SOUNDS = {"wind": wind, "rain": rain, "water": water, "fire": fire, "insects": insects, "crickets": crickets, "engine": engine,
          **{f"bird_{n}": lambda n=n: bird(n) for n in range(1, 5)}, **{f"frog_{n}": lambda n=n: frog(n) for n in (1, 2)}, "owl": owl, "splash": splash, "thunder": thunder,
          **{f"shovel_{n}": lambda n=n: shovel(n) for n in (1, 2)}, **{f"hammer_{n}": lambda n=n: hammer(n) for n in (1, 2)}, "saw": saw,
          **{f"clink_{n}": lambda n=n: clink(n) for n in (1, 2)}, "pump": pump, "rope": rope,
          "moment": lambda: sign(("D5", "A5"), .16), "mission": lambda: sign(("D4", "A4", "D5", "F#5", "A5"), .15), "alert": lambda: sign(("A4", "E4"), .22),
          "morning": morning, "evening": evening, "story": story}
LOUD = {"wind": .55, "rain": .5, "water": .5, "fire": .5, "insects": .4, "crickets": .4}      # highest sample, .8 for the others


def main(names):
    FOLDER.mkdir(exist_ok=True)
    for name in names or SOUNDS:
        samples = SOUNDS[name]()
        gain = 32767 * LOUD.get(name, .8) / max(map(abs, samples))
        with wave.open(str(FOLDER / f"{name}.wav"), "wb") as file:
            file.setnchannels(1)
            file.setsampwidth(2)
            file.setframerate(RATE)
            file.writeframes(array("h", (int(gain * v) for v in samples)).tobytes())
        print(name, round(len(samples) / RATE, 1), "s")


main(sys.argv[1:])
