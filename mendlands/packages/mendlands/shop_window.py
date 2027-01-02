"""The window of the workshop: what can be made, what is being made, what is ready."""
from .toolbar import EDGE, GOOD, PALE, SHORT, TEXT
from .window import MARGIN, WIDE, Window
from .workshop import LONGEST, MADE_HERE, RECIPES

CARD, HIGH, PICTURE = 278., 79., 56.     # units of the plate of a thing to make, and of its picture
MADE = 52.                  # units of a picture in the rows below the cards


class ShopWindow(Window):
    title, key = "craft_shop", "H"

    def fill(self, tr, game, shop):
        yard = game.world.settlement.yard
        y = self.heading(tr("to_make"), 58, tr("shop_full" if len(shop.orders) >= LONGEST else "order_one"))
        for n, name in enumerate(MADE_HERE):
            self.card(tr, yard, shop, name, RECIPES[name], MARGIN + n % 2 * (WIDE - 2 * MARGIN - CARD), y + n // 2 * (HIGH + 7))
        y += -(-len(MADE_HERE) // 2) * (HIGH + 7)
        self.queue(tr, shop, self.heading(tr("in_hand"), y + 6))
        self.ready(tr, yard, self.heading(tr("made"), y + 6 + 32 + 62 + 18))

    def card(self, tr, yard, shop, name, recipe, x, y):
        """A thing with what it takes, in orange when the camp has not enough of it. A click orders one."""
        full = len(shop.orders) >= LONGEST
        over = self.over(x, y, CARD, HIGH)
        self.box(x, y, CARD, HIGH, "#3D4B53" if over and not full else "#2C363C", EDGE if over and not full else None)
        self.picture(name, x + 4, y + 22, PICTURE)
        waiting = shop.orders.count(name)
        self.text(tr(name) + (f"  ×{waiting}" if waiting else ""), x, y + 16, TEXT, 1.)
        for n, (kind, kg) in enumerate(recipe.inputs.items()):
            left, held = x + 88 + 62 * n, sum(place.held.get(kind, 0) for place in yard.places)
            self.picture(kind, left + 11, y + 25, 36)
            self.text(tr("kilograms", held, kg), left + 30, y + 69, GOOD if held >= kg else SHORT, .68, "center")
            if self.over(left, y + 24, 62, HIGH - 24):
                self.caption = tr("needs", tr(kind), kg, held), left + 30, y + HIGH + 4
        if over and self.clicked and not full:
            yard.order(shop, name)

    def queue(self, tr, shop, y):
        """The orders, the one at work first. A click takes one back."""
        if not shop.orders:
            self.text(tr("no_order"), 18, y + 22, PALE, .9)
        for n, name in enumerate(list(shop.orders)):
            making = name == shop.making and n == shop.orders.index(name)
            if self.button(name, tr("being_made" if making else "cancel_one", tr(name)), 18 + n * 70, y, 62, on=making) and not making:
                shop.cancel(name)
                break

    def ready(self, tr, yard, y):
        x = 18
        for name in MADE_HERE:
            recipe = RECIPES[name]
            count = yard.count(name) if recipe.tool else sum(place.held.get(name, 0) for place in yard.places)
            self.button(name, tr(name), x, y, MADE, badge=str(count) if recipe.tool else f"{count} kg", dim=not count)
            x += MADE + 11
