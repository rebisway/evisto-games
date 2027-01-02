"""Texts of the game in English and in French."""
from importlib.resources import files
import json

from .land import here

TEXTS = json.loads(files("mendlands").joinpath("texts.json").read_text(encoding="utf-8"))


def translator(language):
    """Function which gives a text, its blanks filled. A land may have its own words: "name@land" goes before "name"."""
    texts, own = TEXTS["fr" if str(language).lower().startswith("fr") else "en"], "@" + here.name
    return lambda key, *values: (texts.get(key + own) or texts[key]).format(*values)
