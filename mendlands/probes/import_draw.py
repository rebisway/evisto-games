"""Probe Widget Script : à injecter uniquement dans une copie de test."""
from mendlands import PROBE_VALUE
from importlib.resources import files
import json

JSON_VALUE = json.loads(files("mendlands").joinpath("probe_data.json").read_text(encoding="utf-8"))["value"]

ui.register("mendlands_probe_import", "out", kind="number")
ui.register("mendlands_probe_draw", "out", kind="number")
ui.register("mendlands_probe_dt", "out", kind="number")
ui.register("mendlands_probe_json", "out", kind="number")


def draw(ui):
    ui.shared["mendlands_probe_import"] = PROBE_VALUE
    ui.shared["mendlands_probe_draw"] = 1
    ui.shared["mendlands_probe_dt"] = ui.dt()
    ui.shared["mendlands_probe_json"] = JSON_VALUE
    ui.text(f"MENDLANDS import : {PROBE_VALUE}")
