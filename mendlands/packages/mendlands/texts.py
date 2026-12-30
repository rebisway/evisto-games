"""Texts of the game in English and in French."""
from importlib.resources import files
import json

TEXTS = json.loads(files("mendlands").joinpath("texts.json").read_text(encoding="utf-8"))


def translator(language):
    texts = TEXTS["fr" if str(language).lower().startswith("fr") else "en"]
    return lambda key, *values: texts[key].format(*values)
