"""The beginning of a game: one goal and one new gesture at a time, with the button to use lit. The player may leave it at any time."""
from dataclasses import dataclass
import math
from typing import Callable

MOVED = 8.              # metres the view must move for the first step
MARKED = 60             # kg of waste to be marked
BROUGHT = 20            # kg to see come back


def moved(game, opening):
    camera = game.camera
    here = camera.x, camera.z, camera.wanted
    opening.began = opening.began or here
    return math.dist(here, opening.began) > MOVED or bool(game.visit.view)


def marked(game, _):
    town = game.world.settlement
    return cleared(town) + sum(item.kg for item in town.items if item.marked and item.loose) >= MARKED


def cleared(town):
    return sum(item.kg for item in town.items[:town.scattered] if item.gone)


def placed(kind):
    return lambda game, _: any(place.kind == kind for place in game.world.settlement.yard.places)


def built(kind):
    return lambda game: any(place.kind == kind and place.built for place in game.world.settlement.yard.places)


def ordered(name):
    """Whether something is among the orders of a workshop, or was made."""
    def check(game, _):
        town = game.world.settlement
        return bool(town.records[name] or any(name in shop.orders for shop in town.yard.workshops))
    return check


@dataclass(frozen=True)
class Step:
    name: str               # "open_" + name in the texts
    done: Callable          # (game, opening)
    lights: tuple           # buttons which shine, on the bar and in the windows
    ready: Callable = None  # what must be there before: until then the player waits


STEPS = (Step("look", moved, ()),
         Step("collect", marked, ("collect",)),
         Step("speed", lambda game, _: cleared(game.world.settlement) >= BROUGHT, ("speed",)),
         Step("sorting", placed("sorting"), ("build", "hammer", "sorting")),
         Step("craft_shop", placed("craft_shop"), ("build", "hammer", "craft_shop")),
         Step("priorities", lambda game, _: game.chosen == ("priorities", 0), ("priorities",)),
         Step("filter", ordered("filter"), ("craft_shop", "filter"), built("craft_shop")),
         Step("garden", placed("garden"), ("build", "meals", "garden")),
         Step("bucket", ordered("bucket"), ("craft_shop", "bucket"), built("craft_shop")),
         Step("plant", lambda game, _: bool(game.world.settlement.spots or game.world.settlement.nature.trees), ("plant",)),
         Step("missions", lambda game, _: game.chosen == ("missions", 0), ("missions",)))


class Opening:
    def __init__(self, step=0):
        self.step = step
        self.began = None           # where the view was at first

    @property
    def current(self):
        return STEPS[self.step] if self.step < len(STEPS) else None

    def leave(self):
        self.step = len(STEPS)

    def watch(self, game):
        """Go to the next step which is still to do."""
        while (step := self.current) and step.done(game, self):
            self.step += 1

    def waits(self, game):
        """Whether the step waits for something which is being built."""
        step = self.current
        return bool(step and step.ready and not step.ready(game))

    def lights(self, game):
        """The names of the buttons to use now."""
        step = self.current
        if not step:
            return ()
        return ("speed",) if self.waits(game) else step.lights
