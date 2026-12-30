"""Saved data of the scenarios, each kept as one compact text.

Evisto reads `ui.data` again at each frame and makes a channel of every value inside: with the thousands of numbers
of a game, this took far longer than drawing the world. One text is one value.
"""

import json

PARSED = {}                  # key -> last text read, and its value


def pack(value):
    return json.dumps(value, separators=(",", ":")) if isinstance(value, dict) and value else value


def unpack(key, value):
    """The value behind a text. The games saved before this format are already dictionaries."""
    if not isinstance(value, str) or not value.startswith("{"):
        return value
    known = PARSED.get(key)
    if known is None or known[0] != value:
        known = PARSED[key] = value, json.loads(value)
    return known[1]


def compact(data):
    """Put the games of an older version in the present format."""
    for key, value in list(data.items()):
        if key.startswith("wildlands2_") and isinstance(value, dict) and value:
            data[key] = pack(value)


class Stored:
    """`ui.data` for the game, which also tells the interface about each write."""

    def __init__(self, ui):
        self.ui = ui

    def get(self, key, default=None):
        return unpack(key, self.ui.raw.data.get(key, default))

    def __contains__(self, key):
        return key in self.ui.raw.data

    def __getitem__(self, key):
        return unpack(key, self.ui.raw.data[key])

    def __setitem__(self, key, value):
        self.ui.stored = True
        PARSED.pop(key, None)
        self.ui.raw.data[key] = pack(value)
