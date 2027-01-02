"""Draws the textures of the game into assets/. Needs numpy and Pillow: python tools/make_textures.py"""
from pathlib import Path

import numpy as np
from PIL import Image

from buttons import interface
from panorama import panorama
from surfaces import cobbles, courses, metal, planks, slates

OUT = Path(__file__).resolve().parents[1] / "assets"


def main():
    Image.fromarray(cobbles()).save(OUT / "cobbles.png")
    Image.fromarray(courses(1024, 24, 8, 0.007, (168, 88, 62), (176, 158, 134), 7)).save(OUT / "brick.png")
    # Four surfaces in one: cut stone and planks above, iron plates and slates below
    stone = courses(512, 5, 3, 0.012, (188, 168, 136), (112, 98, 80), 31, 0.25)
    atlas = np.vstack([np.hstack([stone, planks()]), np.hstack([metal(), slates()])])
    Image.fromarray(atlas).save(OUT / "surfaces.png")
    panorama().save(OUT / "panorama.png")
    interface(OUT)


if __name__ == "__main__":
    main()
