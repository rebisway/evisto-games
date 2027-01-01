"""Session of an expedition campaign: progress, player, screen and controls."""

import math
from textwrap import wrap

from .atlas import Journey
from .building import Build
from .controls import Controls
from .dust import Dust
from . import footing, kits, levers, passages, settings
from .signs import Board
from .fabrics import Fabrics
from .hoists import Hoists
from .flags import Flags
from .hints import Help
from .hotbar import SLOT_KEYS, Hotbar
from .hud import COMMANDS, draw_help, draw_strip
from .i18n import translate, tr
from .models import GOLD, Brush, Models
from .motion import Motion
from .secrets import shrine
from .rigs import Loads
from .sky import sky_draw
from .staging import Stage
from .tasks import Route, near
from .vehicles import Vehicles
from .voxels import CONSOLE, GREEN, Terrain
from .workshop import Card, Workshop, inventory

ORDERS = tuple(entry if entry[0] != "J" else ("J", "Journal") for entry in COMMANDS)
COMMAND_LIST = tuple((key, "Place a lamp" if action == "Place a torch" else action) for key, action in ORDERS)
AIR_TIME = 200.              # seconds outside the shelters on a full reserve
VIEW = 430.


class Story:
    """Progress of a campaign in its world."""

    data = {}                # read by the inventory screen

    def __init__(self, missions, extension, world, saved):
        self.missions, self.extension, self.world = missions, extension, world
        self.index, self.step = saved.get("mission", 0), saved.get("step", 0)
        self.inventory = dict(saved.get("inventory", {}))
        self.message = ""
        self.rover = saved.get("rover")            # x, y, z, yaw
        self.charge = saved.get("charge", 100.)
        self.driving = False
        self.drone = None
        for mission, states in zip(missions, saved.get("tasks", [])):
            for task, state in zip(mission.tasks, states):
                task.load(state)
        extension.load(saved.get("extension", extension.save()))
        self.furnish()
        for task in self.past():
            task.apply(self)
            if task is not self.current:
                task.leave(self)

    def furnish(self):
        """Control desks of the missions reached so far."""
        for mission in self.missions[:self.index+1]:
            for task in mission.tasks:
                for cell in task.consoles():
                    if tuple(cell) not in self.world.changes:
                        self.world.set(tuple(cell), CONSOLE)

    def save(self):
        return {"mission": self.index, "step": self.step, "inventory": dict(self.inventory),
                "rover": self.rover and list(self.rover), "charge": self.charge,
                "tasks": [[task.save() for task in mission.tasks] for mission in self.missions[:self.index+1]],
                "extension": self.extension.save()}

    @property
    def over(self):
        return self.index >= len(self.missions)

    @property
    def mission(self):
        return self.missions[min(self.index, len(self.missions)-1)]

    @property
    def current(self):
        return self.extension if self.over else self.mission.tasks[self.step]

    def task(self, mission, step):
        return self.missions[mission].tasks[step]

    def past(self):
        """Objectives reached so far, with the current one."""
        for mission in self.missions[:self.index]:
            yield from mission.tasks
        if self.over:
            yield self.extension
        else:
            yield from self.mission.tasks[:self.step+1]

    def add(self, item, count=1):
        self.inventory[item] = self.inventory.get(item, 0)+count

    def pay(self, costs):
        if any(self.inventory.get(item, 0) < count for item, count in costs.items()):
            self.message = "Missing materials."
            return False
        for item, count in costs.items():
            self.inventory[item] -= count
        return True

    def park(self, cell):
        self.rover = [cell[0]+.5, float(cell[1]), cell[2]+.5, 0.]

    def advance(self):
        """Move on while the current objective is reached. Return the mission just completed, or None."""
        while not self.over and self.current.done(self):
            task = self.current
            for item, count in task.gives.items():
                self.add(item, count)
            for item, count in task.takes.items():
                self.inventory[item] = max(0, self.inventory.get(item, 0)-count)
            if task.on_done:
                task.on_done(self)
            task.leave(self)
            self.message = ""
            self.step += 1
            if self.step == len(self.mission.tasks):
                self.index, self.step = self.index+1, 0
                self.furnish()
                self.current.apply(self)
                return self.index-1
            self.current.apply(self)
        return None


class Belt(Hotbar):
    """Tools of the explorer."""

    slots = (("7","axe","multi-tool","Multi-tool"), ("8","pick","scanner","Scanner"), ("9","torch","lamp","Lamp"))
    LAMPS = 12

    def stock(self, session):
        items, world = session.world.inventory, session.campaign
        return {"axe": ("multi-tool", items.get("multi-tool", 0)), "pick": ("scanner", items.get("scanner", 0)),
                "torch": ("lamp", max(0, self.LAMPS-len(world.torches)) if items.get("multi-tool") else 0)}

    def mesh(self, ui, item):
        return super().mesh(ui, "lamp" if item == "torches" else item)

    def plant(self, session):
        if self.selection != "torch" or not self.stock(session)["torch"][1]:
            self.notice = "Equip a lamp from slot 9."
            return False
        world, (x, y, z) = session.campaign, session.position
        target = (math.floor(x+1.35*math.sin(session.yaw)), math.floor(y), math.floor(z+1.35*math.cos(session.yaw)))
        a, b, c = target
        if target in world.torches or world.block(a, b, c) is not None or not world.solid(a, b-1, c):
            self.notice = "Aim at an empty tile with solid ground."
            return False
        world.torches.add(target)
        self.animate(session, "torch")
        self.notice = "Lamp placed."
        return True


class Guide(Help):
    """Help in three steps, read from the objectives."""

    def current(self, session):
        story = session.world
        key = (story.index, story.step)
        if key != self.key:
            self.key, self.level = key, 0
        self.placed = False
        if not self.level or story.over:
            return None
        task = story.current
        return self.page(session, task.goal, task.clue, task.solution,
                         lambda: session.route(task.target(story, session.position), session.position))


class Stores(Workshop):
    """Inventory and recipes of the expedition."""

    def sections(self, session):
        return ()

    def opening_section(self, session):
        return 0

    @staticmethod
    def recipes(story):
        """Known recipes: item -> task."""
        return {task.product: task for task in story.past() if getattr(task, "product", None)}

    def uses(self, item):
        return [product for product, task in self.known.items() if item in task.cost]

    def cards(self, session):
        story = session.world
        self.known = self.recipes(story)
        if self.mode == "recipes":
            # The latest recipes first.
            return [self.task_card(session, item, task) for item, task in reversed(self.known.items())]
        return [self.item_card(item, amount, session) for item, amount in inventory(story).items()]

    def task_card(self, session, item, task):
        story = session.world
        card = Card(item, task.count, tuple(task.cost.items()), current=task is story.current)
        station = getattr(task, "station", None) or getattr(task, "confirm", None)
        if not card.current:
            card.notice = "Available when its mission objective is active."
        elif any(story.inventory.get(name, 0) < amount for name, amount in card.costs):
            card.notice = "Missing materials."
        elif station is None or not near(session.position, station):
            card.notice = "Approach the indicated crafting station."
        else:
            card.action = "Craft", lambda ui: self.craft(ui, session, item, task.count)
        return card


class Gear:
    """Parts of a session which a campaign may replace."""

    controls, terrain, vehicles = Controls, Terrain, Vehicles
    session = None           # class of the session, when it is not an expedition on land


class Expedition:
    """One campaign being played. `plot` gathers what belongs to the campaign."""

    fuel = True              # whether the vehicle runs on a battery

    def __init__(self, plot, saved):
        saved = saved or {}
        self.plot, self.save_key = plot, plot.save_key
        self.campaign = plot.world()
        self.campaign.torches = set(map(tuple, saved.get("torches", [])))
        self.world = Story(plot.missions(), plot.extension(), self.campaign, saved.get("story", {}))
        self.position = list(saved.get("position", plot.spawn))
        self.yaw = float(saved.get("yaw", plot.heading))
        self.air = saved.get("air", 100.)
        self.shelter = list(saved.get("shelter", self.position))
        self.climate = plot.climate(self.world)
        self.campaign.climate, self.campaign.grown = self.climate, self.climate
        self.controls = plot.controls(saved.get("pitch", -.02), saved.get("third_person", False))
        self.mesh, self.finale_meshes, self.scenery = plot.terrain(), Models(), plot.scenery()
        self.motion, self.vehicles, self.dust, self.flags = Motion(), plot.vehicles(), Dust(), Flags()
        self.fabrics, self.hoists, self.stage = Fabrics(), Hoists(), Stage()
        self.workshop, self.hotbar = Stores(), plot.belt(saved.get("quick_slot"))
        self.help = Guide()
        self.board = Board()
        self.show_help = self.overlook = self.journal = self.previous_y = self.pointed = False
        self.scene = None        # (mission, seconds) of a closing scene
        self.ending = math.inf   # length of the finale, which the scene of the ring follows
        self.awake = set()       # indices of the finished worlds, see passages.py
        self.leaving = None      # (index of a world, ring) once the player has crossed a ring
        self.holding, self.gate = 0., None      # gate through which the player came
        self.journey = Journey(self, saved.get("journey"))

    def snapshot(self):
        return {"story": self.world.save(), "position": list(self.position), "yaw": self.yaw,
                "pitch": self.controls.pitch, "third_person": self.controls.third_person,
                "quick_slot": self.hotbar.selection, "air": self.air, "shelter": list(self.shelter),
                "torches": [list(cell) for cell in sorted(self.campaign.torches)], "journey": self.journey.save()}

    def store(self, ui):
        ui.data[self.save_key] = self.snapshot()

    def release(self, ui):
        self.vehicles.stop(ui)
        self.flags.release(ui)
        self.fabrics.release(ui)
        self.hoists.release(ui)
        for owner in (self.mesh, self.finale_meshes, self.scenery, self.hotbar):
            owner.release(ui)

    def route(self, target, place):
        """Where to walk first to reach a target."""
        return target

    # Actions.
    def move(self, dx, dz):
        x, y, z = self.position
        height = self.campaign.walk(x+dx, y, z)
        if height is not None:
            x, y = x+dx, height
        height = self.campaign.walk(x, y, z+dz)
        if height is not None:
            z, y = z+dz, height
        self.position = [x, float(y), z]

    def swim(self, ui, dx, dz, dt):
        """Move in the water during a frame. Return False on foot."""
        return False

    def fly(self, dx, dy, dz):
        drone = self.world.drone
        x, z = drone[0]+dx, drone[2]+dz
        limit = self.campaign.size-3
        x, z = max(3., min(limit, x)), max(3., min(limit, z))
        floor = self.campaign.floor(math.floor(x), math.floor(z))+2.
        self.world.drone = [x, max(floor, min(floor+40., drone[1]+dy)), z]

    def drive(self, ui, dt):
        """Drive the rover with the physics. Return False without it."""
        view = self.yaw, self.controls.pitch
        side, forward = self.controls.read(ui, self, dt)
        if self.vehicles.rover(ui, self, side, forward, dt):
            return True
        self.yaw, self.controls.pitch = view
        return False

    def progressed(self):
        """Take the objectives reached into account."""
        ended = self.world.advance()
        if ended is not None:
            self.world.driving = False
            self.scene = (ended, 0.)

    def interact(self, choice=None):
        story, task = self.world, self.world.current
        story.message = ""
        secret = not story.driving and self.journey.take(self.position)
        if secret:
            story.message = secret
            self.hotbar.animate(self, "hand")
            return True
        if isinstance(task, Build):
            hit = self.controls.trace(self)[0]
            if hit and task.remove(story, hit):
                self.hotbar.animate(self, "axe")
                self.progressed()
                return True
        elif task.use(story, self.position):
            self.hotbar.animate(self, "axe")
            self.progressed()
            return True
        if story.driving:
            story.driving = False
            if self.vehicles.kind != "rover":            # else it keeps the place given by the physics
                story.rover = [*self.position, self.yaw]
            self.controls.lift = 0.
            return True
        if story.rover and not story.drone and math.dist(self.position, story.rover[:3]) < 3:
            story.driving, story.message = True, ""
            self.position = self.campaign.settle(story.rover[:3])
            return True
        return passages.use(self) or self.plot.touch(self)

    def use_item(self):
        """Right click: place a module, or the lamp in hand."""
        task = self.world.current
        if not isinstance(task, Build):
            return self.hotbar.plant(self)
        self.world.message = ""
        hit, before, _ = self.controls.trace(self)
        if not task.place(self.world, hit, before, self.yaw, self.position):
            return False
        self.hotbar.animate(self, "axe")
        self.progressed()
        return True

    def breathe(self, dt):
        """Air reserve: full near the sites already reached, never a loss of progress."""
        if self.plot.safe(self):
            self.air = min(100., self.air+25*dt)
            if self.world.drone is None:
                self.shelter = list(self.position)
            return False
        self.air -= 100*dt/AIR_TIME
        if self.air > 0:
            return False
        self.air, self.position = 100., list(self.shelter)
        if self.world.driving:
            self.world.rover = [*self.position, self.yaw]
        self.world.message = "Out of air: you wake up at the last shelter."
        return True

    def rigs(self):
        """Mechanisms reached so far, as (rig, whether it is the current objective)."""
        story = self.world
        return [(task.rig, task is story.current) for task in story.past() if isinstance(task, Loads)]

    # Screen.
    def light(self, eye=None, clouds=None):
        """Shader parameters: position of the player, climate and clouds."""
        clouds = self.plot.clouds(self.world, eye or self.position) if clouds is None else clouds
        return (*(eye or self.position), min(.995, max(0., self.climate))+clouds)

    def landscape(self, ui, center, params, brush, hurry=1.):
        """Terrain, plants, machines and signs around a point."""
        draws = self.mesh.sync(ui, self.campaign, center, params, hurry)
        draws.extend(self.scenery.draws(ui, self.campaign, self.finale_meshes, center, params))
        story = self.world
        for index, mission in enumerate(story.missions[:story.index+1]):
            if math.hypot(center[0]-mission.site[0], center[2]-mission.site[1]) > 170:
                continue
            for step, task in enumerate(mission.tasks):
                current = index == story.index and step == story.step
                if index < story.index or step <= story.step:
                    task.draw(story, brush, self.position, current and self.scene is None)
        if story.over:
            story.extension.draw(story, brush, self.position, False)
        self.plot.extras(brush, self)
        passages.draw(self, brush)
        if self.scene is None:
            self.board.update(self)
            draws.extend(self.board.draws(ui, self, lambda place: params))
        draws.extend(self.motion.draws(ui, self))
        self.hoists.close(ui)
        return draws

    def brush(self, ui, params, position=None):
        brush = Brush(ui, self.finale_meshes, self.hotbar, position or self.position, params, ui.time())
        brush.solid, brush.hoists = self.campaign.solid, self.hoists
        return brush

    def render(self, ui, draws, eye, focus, params, height, fov=67, dome=400.):
        draws.append(sky_draw(ui, self.finale_meshes, eye, radius=dome))
        # The distant relief is hidden where the detailed chunks are ready.
        params = (*params[:3], params[3]+10*max(0, self.mesh.reach))
        self.mark(draws, params, eye, focus)
        self.controls.scene(ui, draws, self.scene is None and not self.overlook, eye=eye, target=focus, fov=fov, near=.1, far=VIEW, height=height,
                            background=self.plot.background, shader=self.plot.shader)

    def mark(self, draws, params, eye, focus):
        """Give each draw what the shader needs to place it."""
        for draw in draws:
            # The shader reads the place of the player from the origin of each model.
            if "soft" in draw:
                continue
            at = draw.get("at")
            draw["params"] = (params[0]-at[0], params[1]-at[1], params[2]-at[2], params[3]) if at else params

    def draw(self, ui):
        """Draw one frame. Return the session, or None to show the menu."""
        active, story = ui.active(), self.world
        if active and ui.key("m"):
            self.store(ui)
            self.release(ui)
            return None
        dt = max(0., min(.05, ui.dt()))
        if self.scene is not None:
            self.play_scene(ui, active)
            return self
        if active and self.keys(ui):
            return self
        if self.journal:
            self.draw_journal(ui)
            return self
        if self.workshop.mode:
            self.workshop.draw(ui, self)
            return self
        playing = active and not self.overlook and not self.show_help
        if playing:
            self.update(ui, dt)
            if self.scene is not None:
                self.store(ui)
                return self
        goal = self.plot.climate(story)
        self.climate += max(-.05*dt, min(.05*dt, goal-self.climate))
        self.campaign.climate = self.climate
        if self.campaign.grown != goal:
            self.campaign.grown = goal
            self.campaign.dirty |= {key[:2] for key in self.mesh.handles}
        advice = self.help.current(self)
        task = story.current
        dial = task.dial(story, self.position) if story.drone is None else None
        building = isinstance(task, Build)
        height = 750 if story.message or advice else 810
        if self.show_help:
            draw_help(ui, height*.00062, COMMAND_LIST)
        else:
            self.view(ui, dt, height, advice)
            if dial and not self.overlook:
                self.draw_dial(ui, dial, playing, height)
            if building and not self.overlook and not story.driving and story.drone is None:
                self.draw_build(ui, task, playing, height)
        if draw_strip(ui, self, self.title(), self.status(), passages.hint(self) or self.hint(), active and not self.overlook):
            self.store(ui)
        if advice:
            ui.text(advice[0], "#f3d9a1")
        if story.message:
            ui.text(story.message)
        if self.scene is not None:
            self.store(ui)
        return self

    def keys(self, ui):
        """Keys which open the other screens. Return True when nothing else must be drawn."""
        if ui.key("r"):
            if self.world.index:
                self.overlook, self.scene = False, (self.world.index-1, 0.)
            return False
        if ui.key("j"):
            self.journal = not self.journal
        elif self.journal and ui.key("escape"):
            self.journal = False
        elif ui.key("i"):
            self.workshop.toggle("inventory", self)
        elif ui.key("k"):
            self.workshop.toggle("recipes", self)
        elif ui.key("o"):
            self.workshop.toggle("map", self)
        elif self.workshop.mode and ui.key("escape"):
            self.workshop.mode = None
        elif ui.key("l"):
            self.help.ask(self)
        elif ui.key("h"):
            self.show_help = not self.show_help
        elif ui.key("p"):
            self.overlook = not self.overlook
        else:
            for key, slot in (*SLOT_KEYS.items(), ("0", None)):
                if ui.key(key) and self.hotbar.equip(self, slot):
                    self.store(ui)
        return False

    def update(self, ui, dt):
        """Read the controls and advance the machines."""
        controls, story = self.controls, self.world
        press = controls.pressed(ui)
        if ui.key("b") or "right_thumb" in press:
            controls.third_person = not controls.third_person
        wheels = story.driving and story.drone is None
        if not wheels:
            # Blocks may have changed around the player since the last frame.
            self.position = self.campaign.settle(self.position)
        start = self.position[:]
        if not (wheels and self.drive(ui, dt)):
            dx, dz = controls.move(ui, self, dt, story.drone is not None)
            if story.drone is not None:
                rise = (ui.key_down("space") or ui.key("space"))-(ui.key_down("c") or ui.key("c"))
                if not (dt and self.vehicles.drone(ui, self, dx*2.2/dt, rise*5., dz*2.2/dt, dt)):
                    self.fly(dx*2.2, rise*5.*dt, dz*2.2)
            elif story.driving:                          # without the physics
                speed = 2.6 if story.charge > 0 else .8
                for _ in range(3):
                    self.move(dx*speed/3, dz*speed/3)
                story.rover = [*self.position, self.yaw]
            else:
                if not self.swim(ui, dx, dz, dt):
                    controls.jump(ui.key("space") or "a" in press, dt, footing.floor(self))
                    self.move(dx, dz)
                    footing.stop(self, start)
                if self.vehicles.kind:
                    self.vehicles.stop(ui)
            self.position = self.campaign.settle(self.position)
        if wheels:
            away = math.hypot(self.position[0]-start[0], self.position[2]-start[2])
            if isinstance(story.current, Route) and story.current.vehicle == "rover":
                story.charge = max(0., story.charge-away*.9)
            else:
                story.charge = 100.
        controls.animate(math.hypot(self.position[0]-start[0], self.position[2]-start[2]), dt)
        self.journey.walk(story.drone or self.position)
        changed = story.current.tick(story, self.position, dt)
        changed = self.breathe(dt) or changed
        y_pressed = bool(ui.gamepad("y"))
        wanted = (ui.key("e") or ui.key("f") or "right_trigger" in press or y_pressed and not self.previous_y)
        self.previous_y = y_pressed
        # A held right button or G key keeps on placing modules.
        self.holding = max(0., self.holding-dt)
        held = isinstance(story.current, Build) and (ui.key_down("g") or controls.captured and controls.buttons[1])
        if (ui.key("g") or "left_trigger" in press or held and not self.holding) and self.use_item():
            self.holding, changed = .28, True
        elif not held:
            self.holding = .28
        if wanted and self.interact():
            changed = True
        self.progressed()
        if changed or ui.data.get(self.save_key) is None:
            self.store(ui)

    def view(self, ui, dt, height, advice):
        """Draw the world from the eyes of the player, the drone or the overlook."""
        story, controls = self.world, self.controls
        x, y, z = self.position
        center = story.drone or self.position
        params = self.light(center)
        brush = self.brush(ui, params, center)
        third = controls.third_person
        controls.third_person = third or story.driving
        eye, focus, shown = controls.view(self)
        controls.third_person = third
        if self.overlook:
            eye, focus, shown = (x-24, y+27, z-24), (x+4, y, z+4), True
        elif story.drone is not None:
            ahead = controls.facing(self.yaw)
            eye = tuple(a-b*3.4+c for a, b, c in zip(story.drone, ahead, (0, 1.1, 0)))
            floor = self.campaign.floor(math.floor(eye[0]), math.floor(eye[2]))+1.6
            eye = (eye[0], max(eye[1], floor), eye[2])
            focus = tuple(a+b*8 for a, b in zip(story.drone, ahead))
            shown = True
        draws = self.landscape(ui, center, params, brush)
        if story.drone is not None:
            brush.models.heard.add(self.plot.flyer)
            draws.append(self.vehicles.show_drone(ui, self, brush.models.mesh(ui, self.plot.flyer), params))
        if story.rover:
            draws.extend(self.vehicles.show_rover(ui, self, params, story.driving))
        if story.drone is None:
            draws.extend(self.hotbar.scene(ui, self, eye, dt) if not story.driving else [])
        if shown and story.driving:
            brush.person(self.vehicles.seat(), 0., story.rover[3]+math.pi, helmet=self.plot.masked(story), seated=True)
        elif shown:
            if story.drone is None or self.plot.flyer == "drone":      # else the player sits in it
                draws.extend(controls.avatar(ui, self))
            if self.plot.masked(story):
                brush.add("helmet", (x, y+controls.lift, z), 1., ((self.yaw+math.pi)/math.tau, 0, 0))
        elif story.drone is None and not story.driving and not self.overlook:
            draws.extend(controls.legs(ui, self))
        if advice and advice[1]:
            a, b, c = advice[1]
            brush.shapes(("beam",), lambda: (((0, 0, 0), (.16, 18, .16), GOLD),), (a+.5, b+9, c+.5))
        if isinstance(story.current, Build) and not self.overlook and not story.driving:
            cells, right = story.current.preview(self)
            # The outline of a piece set in the ground shows just above it.
            cells = [(a, b+.1*(b < story.current.floor), c) for a, b, c in cells if b >= story.current.floor-1]
            if cells:
                draws.extend(kits.outline(ui, self.finale_meshes, cells, right))
        for a, b, c in self.journey.visible(center, 70.):
            brush.shapes(("secret",), lambda: shrine(False), (a+.5, b+.5, c+.5), 1.3, ui.time()*.12 % 1.)
        for a, c in self.journey.marks:
            if math.hypot(a-center[0], c-center[2]) > 4:
                brush.shapes(("marker",), lambda: (((0, 0, 0), (.16, 18, .16), GREEN),),
                             (a+.5, self.campaign.height(a, c)+9, c+.5))
        draws.extend(self.dust.draws(ui, self, params, dt))
        draws.extend(self.flags.draws(ui, self, center))
        draws.extend(self.fabrics.draws(ui, story, center))
        self.plot.air(brush, self)
        self.render(ui, draws+brush.draws, eye, focus, params, height)
        self.eye = eye, focus

    def play_scene(self, ui, active):
        mission, elapsed = self.scene
        if active and (ui.key("e") or ui.key("escape")):
            self.scene = None
            self.climate = self.plot.climate(self.world)
            return
        last = mission == len(self.world.missions)-1
        if last and elapsed >= self.ending:
            passages.epilogue(ui, self, elapsed-self.ending)
        else:
            self.ending = self.plot.play(ui, self, mission, elapsed)
        length = self.ending+passages.EPILOGUE*last
        elapsed += max(0., min(.25, ui.dt())) if active else 0.
        self.scene = (mission, elapsed) if elapsed < length else None
        if self.scene is None:
            self.climate = self.plot.climate(self.world)

    # Texts under the view.
    def title(self):
        return self.world.mission.title if not self.world.over else self.plot.title

    def status(self):
        story = self.world
        if story.over:
            return translate(story.current.goal)
        if settings.guidance(self) != settings.GUIDED:
            return f"{story.step+1}/{len(story.mission.tasks)}"
        return tr('{0}/{1}  {2}', story.step+1, len(story.mission.tasks), story.current.goal)

    def hint(self):
        story, task = self.world, self.world.current
        if self.overlook:
            return "Overlook  |  P returns to walking"
        parts = []
        if isinstance(task, Build):
            parts.append(translate("G  Place  |  F  Take back"))
            if not story.over:
                if settings.guidance(self) != settings.EXPLORATION:
                    parts.append(translate("N  Plan"))
            else:
                parts.append(translate("R  Replay the finale"))
        elif settings.guidance(self) != settings.GUIDED:
            if story.drone:
                parts.append(translate("Space up / C down"))
        elif task.guided:
            place = story.drone or self.position
            target = self.route(task.target(story, place), place)
            dx, dz = target[0]+.5-place[0], target[2]+.5-place[2]
            distance = math.hypot(dx, dz)
            angle = math.remainder(math.atan2(dx, dz)-self.yaw, math.tau)
            if task.advice and distance <= 6:
                parts.append(translate(task.advice))
            elif distance <= 2.4:
                parts.append(translate("Press E / Y" if task.dial(story, self.position) is None else
                                       "Use the keys around the machine"))
            elif abs(angle) < .35:
                parts.append(tr('Target ahead: {0:.0f} m', distance))
            else:
                parts.append(tr('Turn {0}: {1:.0f} m', 'right' if angle > 0 else 'left', distance))
            if story.drone:
                parts.append(translate("Space up / C down"))
        else:
            parts.append(translate("Press E / Y"))
        if story.driving and self.fuel:
            parts.append(tr('Range {0:.0f} %', story.charge))
            parts.append(translate("Space  Handbrake"))
        if self.air < 99:
            parts.append(tr('Air {0:.0f} %', self.air))
        return "  |  ".join(parts)

    def site(self):
        """The objective where the player builds, or None."""
        story = self.world
        return story.current if isinstance(story.current, Build) and story.drone is None and not story.driving else None

    def draw_dial(self, ui, dial, playing, height):
        """Controls of the machine in reach, around it."""
        (title, labels), task = dial, self.world.current
        lit = task.states if title == "Breakers" else (not task.dark, task.dark) if hasattr(task, "dark") else ()
        used = levers.draw(ui, levers.grip(task, self.position), *self.eye, height, title, labels, playing, lit, self.pointed)
        self.pointed = False
        if used is not None and task.turn(self.world, self.position, used):
            self.world.message = ""
            self.progressed()
            self.store(ui)

    def draw_build(self, ui, task, playing, height):
        """Pieces at hand and state of the rules."""
        chosen = kits.BAR.draw(ui, self, height, task, task.report(), None, playing)
        if chosen == "plan":
            if task.follow_plan(self.world, self.position):
                self.progressed()
                self.store(ui)
        elif chosen:
            task.piece = chosen

    def draw_journal(self, ui):
        """Log of the expedition, one page for each mission reached."""
        if ui.button("Close the journal"):
            self.journal = False
            return
        pages = self.plot.journal[:self.world.index+1]
        ui.begin_canvas((0,1000), (0,600), height=.5, equal=False, background="#0d1a22")
        ui.polygon(((40,30),(960,30),(960,570),(40,570)), fill="#12303a", color="#3f8f96", width=3)
        ui.label("Journal", (500,528), "#f3d9a1", 1.7)
        lines = [wrap(translate(page), width=100) for page in pages]
        leading = min(26., 455/(sum(map(len, lines))+.5*len(lines)))
        y = 485
        for index, page in enumerate(lines):
            for line in page:
                ui.label(line, (75,y), "#d5efe9" if index == len(lines)-1 else "#8fb5b4", 1., "right")
                y -= leading
            y -= leading*.5
        ui.end_canvas()
