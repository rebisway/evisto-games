"""Steam computed on the graphics card: puffs rise from the chimneys, swell and vanish. Vulkan only."""
from .geometry import STEAM, Builder

PUFFS = 96
BUFFER = "brassway.steam"
# Mouths of the chimneys: locomotive, factory, copper pipe of the lift
SOURCES = ((-3.85, 2.45, 16.55), (10.6, 11.6, 24.6), (-3.25, 8.5, 28.15))

_CODE = """
const vec3 SOURCE[3] = vec3[3](%s);
void compute(uint i)
{
    float id = float(i), life = 3.2 + mod(id, 5.0) * 0.25;
    float age = fract(param[0].x / life + id / %d.0 * 3.0) * life;
    float turn = id * 2.399;
    vec3 at = SOURCE[int(i) %% 3] + vec3(0.07 * age * age + 0.12 * age * sin(turn), 0.75 * age, 0.12 * age * cos(turn));
    float size = (0.2 + 0.3 * age) * (1.0 - smoothstep(0.65, 1.0, age / life));
    buffer0[2u * i] = vec4(at, size);
    buffer0[2u * i + 1u] = vec4(0.0, 0.0, 0.0, 1.0);
}
"""
def _code(sources):
    return _CODE % (", ".join("vec3(%.2f, %.2f, %.2f)" % s for s in sources), PUFFS)


class Steam:
    def __init__(self, ui, sources=SOURCES, buffer=BUFFER):
        self.code, self.buffer = _code(sources), buffer
        builder = Builder()
        builder.ball((0., 0., 0.), 0.2, STEAM, "", 8)
        self.draw = {"mesh": ui.mesh_upload(builder.batches[STEAM, "", ""]), "color": "#FFFFFF24",
                     "params": (STEAM, 0, 0, 0), "buffer": buffer, "blend": True, "shadow": False}

    def draws(self, ui):
        try:
            ui.gpu_buffer(self.buffer, PUFFS)
            ui.gpu_compute(self.code, [self.buffer], PUFFS)
        except (AttributeError, RuntimeError, ValueError):     # no compute: OpenGL
            return []
        return [self.draw]
