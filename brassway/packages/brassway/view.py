"""The district seen through the eyes of the walker. Reads the simulation and never changes it."""
from array import array

from .level import BOXES, COLORS
from .railview import RailView

FOV = 65                    # degrees, from bottom to top
SKY = "#B9CBD4"
SUN = (0.45, 0.8, -0.4)     # direction towards the sun
SHADOWS = 26.               # radius of the shadowed ball around the walker, in metres

# Soft fill light from the sky, so that faces turned away from the sun stay readable
SHADER = """
vec4 shade(vec3 position, vec3 normal, vec2 uv)
{
    vec3 n = normalize(normal);
    float sun = max(dot(n, param[0].xyz), 0.0) * sunlight();
    float sky = 0.62 + 0.12 * n.y + 0.07 * n.x - 0.05 * n.z;
    return vec4(param[1].rgb * (sky * vec3(0.95, 0.98, 1.05) + 0.45 * sun * vec3(1.08, 1.0, 0.86)), 1.0);
}
"""


class View:
    def __init__(self):
        self.draws = self.yard = None

    def build(self, ui):
        """One mesh per size, and one kept set of copies per size and colour."""
        meshes, groups = {}, {}
        for b in BOXES:
            groups.setdefault((b.size, b.kind), []).append(b.centre)
        self.draws = []
        for (size, kind), places in groups.items():
            if size not in meshes:
                meshes[size] = ui.mesh_shape("box", *size)
            copies = array("f")
            for x, y, z in places:
                copies.extend((x, y, z, 1, 0, 0, 0, 1))
            self.draws.append({"mesh": meshes[size], "color": COLORS[kind], "transforms": ui.copies_upload(copies)})

    def draw(self, ui, simulation, target, height):
        if self.draws is None:
            self.build(ui)
            self.yard = RailView(ui, simulation.rail.track)
        rail, alpha = simulation.rail, simulation.alpha
        eye = simulation.eye(alpha)
        # hover=True makes the view the area a click captures the mouse on
        ui.scene3d([*self.draws, *self.yard.draws(rail, target, alpha)], eye=eye, target=simulation.target(alpha), fov=FOV, near=0.08, far=200, height=height,
                   background=SKY, shader=SHADER, light=SUN, shadow=(eye[0], 0, eye[2], SHADOWS), samples=4, hover=True)
