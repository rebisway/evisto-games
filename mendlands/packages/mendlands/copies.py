"""Copies of meshes kept on the graphics card: they are sent again only when they change."""


class Copies:
    def __init__(self):
        self.kept = {}          # handle and places, by name

    def put(self, ui, name, places):
        """Handle of these places, to be the "transforms" of a draw."""
        handle, known = self.kept.get(name, (None, None))
        if handle is None:
            handle = ui.copies_upload(places)
        elif known != places:
            ui.copies_update(handle, places)
        self.kept[name] = handle, places
        return handle

    def clear(self, ui):
        for handle, _ in self.kept.values():
            ui.copies_release(handle)
        self.kept.clear()
