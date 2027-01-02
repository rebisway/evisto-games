"""Texts of the game, by language."""
from .en import TEXTS as EN
from .fr import TEXTS as FR

TEXTS = {"en": EN, "fr": FR}


def translator(language):
    texts = TEXTS["fr" if str(language).lower().startswith("fr") else "en"]
    return lambda key, *values: texts[key].format(*values)
