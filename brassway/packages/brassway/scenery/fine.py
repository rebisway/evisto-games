"""Small parts of the scenery, only drawn from near by."""


def fine(part):
    """Marks a builder of small parts: they are only drawn from near by."""
    def build_part(b, *args, **kwargs):
        before, b.zone = b.zone, "fine"
        part(b, *args, **kwargs)
        b.zone = before
    return build_part
