"""The bitmaps of the interface, drawn by tools/buttons.py."""
BUTTON, BUTTON_LIT = "assets/button.png", "assets/button_lit.png"
TILE, TILE_LIT = "assets/tile.png", "assets/tile_lit.png"
KEY = "assets/key.png"
BANNER, NOTEBOOK = "assets/banner.png", "assets/notebook.png"
ICONS = ("continue", "new", "help", "quit", "resume", "save", "load", "title", "back",
         "place", "next", "turn", "remove", "undo", "more", "less", "close", "brake",
         "settings", "effects", "music", "mouse", "invert")


def icon(ui, name, center, side):
    ui.sprite("assets/icons.png", center, width=side, height=side, part=(ICONS.index(name), 0, len(ICONS), 1))
