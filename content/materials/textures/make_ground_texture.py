"""Draws ground_tiles.png beside this file: python make_ground_texture.py (needs NumPy and Pillow).

The ground of the locomotion scene: 64 by 64 tiles in two close shades with thin joints, so that one sees how fast the Fox
moves over it and whether its feet stay where they land. The same run gives the same image.
"""

from pathlib import Path

import numpy as np
from PIL import Image

TILES = 64
TILE_PIXELS = 32

shades = np.random.default_rng(1).uniform(-6.0, 6.0, (TILES, TILES))
shades += np.where(np.indices((TILES, TILES)).sum(axis=0) % 2 == 0, 9.0, -9.0)
pixels = np.kron(shades, np.ones((TILE_PIXELS, TILE_PIXELS)))[..., None] + np.array([150.0, 142.0, 126.0])
joint = np.arange(TILES * TILE_PIXELS) % TILE_PIXELS == 0
pixels[joint, :] = pixels[:, joint] = (98.0, 92.0, 82.0)
Image.fromarray(np.round(pixels).astype(np.uint8), "RGB").save(Path(__file__).resolve().parent / "ground_tiles.png", optimize=True)
