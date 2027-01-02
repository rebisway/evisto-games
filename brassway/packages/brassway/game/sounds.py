"""What is heard: the engine, the winch and the wagons from where they are, and what has just happened.
The files come from tools/make_sounds.py."""
import math

from ..render.engine import BOILER_AT
from ..render.winch import X as WINCH_X, Z as WINCH_Z
from ..sim.tipper import X as TIPPER_X

FOLDER = "assets/sounds/"
MUSIC_GAIN = 0.35               # the music stays behind the effects
REACH = 22.                     # metres beyond which a mechanism is not heard
BOILER = (BOILER_AT[0], BOILER_AT[2])
WINCH = (WINCH_X, WINCH_Z)
TIPPER = (TIPPER_X, 11.5)


def heard(player, at):
    """(loudness, pan) of a sound made at (x, z), pan -1 on the left."""
    dx, dz = at[0] - player.position[0], at[1] - player.position[2]
    away = math.hypot(dx, dz)
    pan = 0.8 * (dx * math.cos(player.yaw) - dz * math.sin(player.yaw)) / max(1.5, away)
    return max(0., 1. - away / REACH) ** 2, pan


class Sounds:
    def __init__(self):
        self.playing = set()        # loops of the effects
        self.music = False
        self.gain = 1.              # the volume setting
        self.before = None          # what the events are read from, on the last frame

    def update(self, ui, simulation, carting=False, muted=False, gain=1., music=1.):
        self.gain = gain
        self.play_music(ui, music)
        rail, player = simulation.rail, simulation.player
        lift, boiler = rail.lift, rail.lift.winch.boiler
        now = (boiler.coal, len(lift.winch.fitted), lift.locked, boiler.open, rail.freight.braked,
               simulation.campaign.index, rail.freight.tipper.busy)
        before, self.before = self.before, now
        if muted or not gain:
            for name in sorted(self.playing):
                ui.stop_sound(FOLDER + name + ".wav")
            self.playing.clear()
            return
        if before:
            if now[0] > before[0] + 0.5:
                self.once(ui, "shovel", player, BOILER)
            if now[1:5] != before[1:5]:
                self.once(ui, "clank", player, BOILER if now[3] != before[3] else WINCH)
            if now[6] and not before[6]:
                self.once(ui, "clank", player, TIPPER)
            if now[5] > before[5]:
                ui.sound(FOLDER + "bell.wav", volume=gain)
        turning = boiler.required and boiler.running and lift.winch.complete
        self.loop(ui, "chuff", turning, player, BOILER, 1. if lift.motion else 0.5)
        self.loop(ui, "fire", boiler.lit, player, BOILER)
        self.loop(ui, "hiss", boiler.blowing, player, BOILER)
        self.loop(ui, "gears", bool(lift.motion), player, WINCH)
        x, _, z = rail.to_world((0., 0., 0.))
        # The wagon rolls under its push, the cart under the walker's
        rolling = abs(rail.speed) > 0.05 or (carting and not rail.freight.braked)
        where = (x, z) if abs(rail.speed) > 0.05 else (player.position[0], player.position[2])
        self.loop(ui, "rolling", rolling, player, where)

    def play_music(self, ui, gain):
        """Goes on under the menus too."""
        if gain:
            ui.sound(FOLDER + "music.wav", volume=MUSIC_GAIN * gain, loop=True)
        elif self.music:
            ui.stop_sound(FOLDER + "music.wav")
        self.music = bool(gain)

    def once(self, ui, name, player, at):
        volume, pan = heard(player, at)
        if volume:
            ui.sound(FOLDER + name + ".wav", volume=volume * self.gain, pan=pan)

    def loop(self, ui, name, wanted, player, at, pitch=1.):
        volume, pan = heard(player, at)
        if wanted and volume:
            # Called again at each frame: the loop follows the listener
            ui.sound(FOLDER + name + ".wav", volume=volume * self.gain, loop=True, pan=pan, pitch=pitch)
            self.playing.add(name)
        elif name in self.playing:
            ui.stop_sound(FOLDER + name + ".wav")
            self.playing.discard(name)
