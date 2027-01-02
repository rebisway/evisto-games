"""The airship factory on the east side, after the reference picture."""
from .airship import airship
from .arch import arch
from .chimney import chimney
from .crane import crane
from .doors import doors
from .facade import facade
from .gable import gable
from .gondola import gondola
from .hall import hall
from .windows import windows
from .workshop import workshop


def factory(b):
    for part in (facade, windows, arch, gable, doors, chimney, hall, crane, airship, gondola, workshop):
        part(b)
