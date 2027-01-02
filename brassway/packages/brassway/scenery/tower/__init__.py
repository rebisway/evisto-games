"""Tower of the goods lift, after the reference picture."""
from .cabin import cabin
from .columns import columns
from .gallery import gallery
from .head import head
from .pipes import pipes


def lift_tower(b):
    for part in (columns, cabin, gallery, head, pipes):
        part(b)
