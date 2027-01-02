"""Comfort settings, kept from one game to the next in `ui.data`."""
KEY = "brassway_settings"
# Name -> values offered, the first one by default
CHOICES = {"music": (60, 30, 0, 100), "effects": (100, 60, 30, 0), "mouse": ("normal", "fast", "slow"), "invert": (False, True)}
SENSITIVITY = {"slow": 0.6, "normal": 1., "fast": 1.6}


class Settings:
    def __init__(self):
        self.values = {name: offered[0] for name, offered in CHOICES.items()}

    def __getitem__(self, name):
        return self.values[name]

    def read(self, ui):
        """Takes back what was kept; anything unknown is left at its default."""
        kept = ui.data.get(KEY)
        if isinstance(kept, dict):
            for name, offered in CHOICES.items():
                if kept.get(name) in offered:
                    self.values[name] = kept[name]

    def cycle(self, ui, name):
        offered = CHOICES[name]
        self.values[name] = offered[(offered.index(self.values[name]) + 1) % len(offered)]
        ui.data[KEY] = dict(self.values)

    def label(self, tr, name):
        value = self.values[name]
        if name in ("music", "effects"):
            return tr("set_" + name, value)
        if name == "mouse":
            return tr("set_mouse", tr("speed_" + value))
        return tr("set_invert", tr("yes" if value else "no"))

    def look(self, across, down):
        """The mouse move of the view, as the settings want it."""
        share = SENSITIVITY[self.values["mouse"]]
        return across * share, down * share * (-1 if self.values["invert"] else 1)
