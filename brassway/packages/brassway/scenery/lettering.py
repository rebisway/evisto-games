"""Serif capitals for the signs, drawn as thin bars."""

# Strokes in a cell of 4 by 6; a character without strokes is a space
_BOWL = [(1, 6), (3, 6), (4, 5), (4, 4), (3, 3), (1, 3)]
GLYPHS = {
    "A": [[(0, 0), (2, 6), (4, 0)], [(1, 2), (3, 2)]],
    "B": [[(1, 0), (1, 6)], _BOWL, [(3, 3), (4, 2), (4, 1), (3, 0), (1, 0)]],
    "C": [[(4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0), (3, 0), (4, 1)]],
    "D": [[(1, 0), (1, 6), (3, 6), (4, 5), (4, 1), (3, 0), (1, 0)]],
    "E": [[(4, 6), (1, 6), (1, 0), (4, 0)], [(1, 3), (3, 3)]],
    "F": [[(4, 6), (1, 6), (1, 0)], [(1, 3), (3, 3)]],
    "G": [[(4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0), (3, 0), (4, 1), (4, 3), (2, 3)]],
    "I": [[(2, 0), (2, 6)]],
    "L": [[(1, 6), (1, 0), (4, 0)]],
    "N": [[(0, 0), (0, 6), (4, 0), (4, 6)]],
    "Q": [[(1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5), (4, 1), (3, 0), (1, 0)], [(2, 2), (4, 0)]],
    "R": [[(1, 0), (1, 6)], _BOWL, [(2, 3), (4, 0)]],
    "S": [[(4, 5), (3, 6), (1, 6), (0, 5), (0, 4), (1, 3), (3, 3), (4, 2), (4, 1), (3, 0), (1, 0), (0, 1)]],
    "U": [[(0, 6), (0, 1), (1, 0), (3, 0), (4, 1), (4, 6)]],
    "V": [[(0, 6), (2, 0), (4, 6)]],
}


def write(builder, text, centre, along, height, material, color, thick=0.09):
    """`text` centred on `centre`, reading towards the unit vector `along`; `thick` is a share of the height."""
    step = height / 6
    advance = step * 5.4
    start = -(len(text) * advance - step * 1.4) / 2
    for i, char in enumerate(text):
        def place(p):
            u, v = start + i * advance + p[0] * step, (p[1] - 3) * step
            return centre[0] + along[0] * u, centre[1] + v, centre[2] + along[2] * u

        for stroke in GLYPHS.get(char, ()):
            builder.path([place(p) for p in stroke], height * thick, material, color)
            for x, y in (stroke[0], stroke[-1]):
                if y in (0, 6):                 # serifs
                    builder.beam(place((x - 0.6, y)), place((x + 0.6, y)), height * thick * 0.7, material, color)
