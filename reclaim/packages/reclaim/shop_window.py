"""The window of the workshop: what can be made, what is being made, what is ready."""
from .toolbar import EDGE, GOOD, ICONS, PALE, SHORT, TEXT, Panel
from .workshop import LONGEST, RECIPES

SHARE = .36                 # of the width of the scene
WIDE = 600.                 # units of the window
CARD, PICTURE = 112., 92.
MADE = 74.                  # units of a picture in the rows below the cards


class ShopWindow(Panel):
    def draw(self, ui, tr, yard, shop, ratio):
        """Its height is `ratio` times its width. False when the player closes it."""
        self.begin(ui, WIDE, WIDE * ratio, "#1B2226")
        self.text(tr("craft_shop"), 10, 26, TEXT, 1.3)
        closed = self.button("give_up", tr("leave_shop") + " (H)", WIDE - 50, 6, 42)
        y = self.heading(tr("to_make"), 58)
        for name, recipe in RECIPES.items():
            self.card(tr, yard, shop, name, recipe, y)
            y += CARD + 8
        self.queue(tr, shop, self.heading(tr("in_hand"), y + 6))
        self.ready(tr, yard, self.heading(tr("made"), y + 6 + 32 + MADE + 24))
        self.end()
        return not closed

    def heading(self, text, y):
        self.text(text, 10, y + 10, EDGE, .95)
        self.box(18, y + 24, WIDE - 36, 1, "#46545B")
        return y + 32

    def card(self, tr, yard, shop, name, recipe, y):
        """A thing with what it takes, in orange when the camp has not enough of it. A click orders one."""
        full = len(shop.orders) >= LONGEST
        over = self.over(18, y, WIDE - 36, CARD)
        self.box(18, y, WIDE - 36, CARD, "#3D4B53" if over and not full else "#2C363C", EDGE if over and not full else None)
        self.picture(name, 26, y + (CARD - PICTURE) / 2, PICTURE)
        waiting = shop.orders.count(name)
        self.text(tr(name) + (f"  ×{waiting}" if waiting else ""), 122, y + 20, TEXT, 1.05)
        self.text(tr("shop_full" if full else "order_one"), WIDE - 26, y + 20, PALE, .75, "left")
        x = 132
        for kind, kg in recipe.inputs.items():
            held = sum(place.held.get(kind, 0) for place in yard.places)
            if kind in ICONS:
                self.picture(kind, x, y + 34, 48)
            self.text(tr("kilograms", held, kg), x + 24, y + 95, GOOD if held >= kg else SHORT, .8, "center")
            if self.over(x, y + 34, 100, CARD - 34):
                self.caption = tr("needs", tr(kind), kg, held), x + 24, y + CARD + 4
            x += 126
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
        for name, recipe in RECIPES.items():
            count = yard.count(name) if recipe.tool else sum(place.held.get(name, 0) for place in yard.places)
            self.button(name, tr(name), x, y, MADE, badge=str(count) if recipe.tool else f"{count} kg", dim=not count)
            x += MADE + 12
