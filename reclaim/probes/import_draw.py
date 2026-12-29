"""Probe Widget Script : à injecter uniquement dans une copie de test."""
from reclaim import PROBE_VALUE
from importlib.resources import files
import json

JSON_VALUE = json.loads(files("reclaim").joinpath("probe_data.json").read_text(encoding="utf-8"))["value"]

ui.register("reclaim_probe_import", "out", kind="number")
ui.register("reclaim_probe_draw", "out", kind="number")
ui.register("reclaim_probe_dt", "out", kind="number")
ui.register("reclaim_probe_json", "out", kind="number")


def draw(ui):
    ui.shared["reclaim_probe_import"] = PROBE_VALUE
    ui.shared["reclaim_probe_draw"] = 1
    ui.shared["reclaim_probe_dt"] = ui.dt()
    ui.shared["reclaim_probe_json"] = JSON_VALUE
    ui.text(f"RECLAIM import : {PROBE_VALUE}")
