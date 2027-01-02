"""Stand-ins for Evisto: a walker without collisions, and the `ui` object."""
import json

from brassway.sim.clock import STEP


class Body:
    def __init__(self, position=(0., 0.9, 0.)):
        self.position, self.wagon, self.height = position, None, 0.

    def carry(self, pose, height):
        self.wagon, self.height = pose, height

    def step(self, velocity, dt):
        self.position = tuple(p + v * dt for p, v in zip(self.position, velocity))
        return self.position, True

    def place(self, position):
        self.position = tuple(position)


class Ui:
    def __init__(self, language):
        self.lang, self.shared, self.written, self.registered = language, {}, [], []
        self.pressed, self.held, self.moves, self.captured_keys = "", set(), None, []
        self.body, self.velocity, self.worlds = Body(), (0, 0, 0), set()
        self.versions, self.data = [], {}

    def save(self, name, value, keep=0):
        self.versions.append(json.dumps(value))
        return len(self.versions)

    def load(self, name):
        return json.loads(self.versions[-1]) if self.versions else None

    def register(self, name, *_, **__):
        self.registered.append(name)

    def capture_keys(self, enabled=True, keys=None):
        self.captured_keys = keys

    def key(self, name):
        return name == self.pressed

    def wheel(self):
        return 0.

    def key_down(self, name):
        return name in self.held

    def time(self):
        return 0.

    def dt(self):
        return STEP

    def text(self, text, color=None):
        self.written.append(text)

    def label(self, text, *_):
        self.written.append(text)

    def button(self, label):
        return False

    def capture_mouse(self, enabled=True, button="left"):
        return self.moves if enabled else None

    def physics_world(self, name, **_):
        made = name not in self.worlds
        self.worlds.add(name)
        return made

    def physics_walk(self, world, name, velocity=(0, 0, 0), jump=0):
        self.velocity = velocity
        return True

    def physics_step(self, world, dt):
        self.body.step(self.velocity, dt)

    def physics_body(self, world, group, index=0):
        return {"at": self.body.position}

    def physics_character(self, world, name, at, **_):
        self.body.place(at)

    def physics_set(self, world, group, index=0, at=None, **_):
        if group == "walker":
            self.body.place(at)

    def mesh_shape(self, *_):
        return 1

    def mesh_upload(self, vertices, indices=None):
        return 1

    def copies_upload(self, transforms):
        return 1

    def __getattr__(self, name):
        # Drawing calls whose result does not matter
        if name in ("same_line", "scene3d", "begin_canvas", "end_canvas", "polygon", "circle", "physics_spawn",
                    "physics_cloth", "physics_wind", "physics_joint",
                    "physics_vehicle", "physics_unjoin", "physics_drive", "physics_points", "physics_pin", "sound", "stop_sound", "physics_remove", "physics_contacts",
                    "physics_motor", "physics_reel", "mesh_shape", "mouse", "quit", "sprite", "gpu_buffer", "gpu_compute"):
            return lambda *_, **__: None
        raise AttributeError(name)
