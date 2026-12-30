"""Draws the firing range's effect textures beside this file: python make_effect_textures.py (needs numpy and Pillow).

The same run gives the same images. Every image is transparent at its border: a decal's sampler repeats, and a sprite's
edge would show. The rgb of a transparent pixel keeps the color around it, so no dark fringe appears when it is filtered.
"""

from pathlib import Path

import numpy as np
from PIL import Image

FOLDER = Path(__file__).resolve().parent


def save(name, rgb, alpha):
    pixels = np.dstack([np.broadcast_to(rgb, alpha.shape + (3,)), alpha])
    Image.fromarray(np.round(np.clip(pixels, 0.0, 1.0) * 255.0).astype(np.uint8), "RGBA").save(FOLDER / name, optimize=True)


def grid(width, height):
    """x to the right and y up, from -1 to 1 at the image's edges."""
    x = (np.arange(width) + 0.5) / width * 2.0 - 1.0
    y = 1.0 - (np.arange(height) + 0.5) / height * 2.0
    return np.meshgrid(x, y)


def smoothstep(low, high, value):
    t = np.clip((value - low) / (high - low), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def mix(a, b, t):
    return np.asarray(a) + (np.asarray(b) - np.asarray(a)) * t[..., None]


def noise(random, size, cells, octaves=4):
    """Smooth noise from 0 to 1 that averages about 0.5."""
    total = np.zeros((size, size))
    weight = 0.0
    for octave in range(octaves):
        count = cells * 2**octave
        values = Image.fromarray((random.random((count, count)) * 255.0).astype(np.uint8), "L")
        layer = np.asarray(values.resize((size, size), Image.Resampling.BICUBIC), dtype=float) / 255.0
        total += layer * 0.5**octave
        weight += 0.5**octave
    return total / weight


def ring_noise(random, angle, waves):
    """A periodic wobble around a circle, from about -1 to 1."""
    total = np.zeros_like(angle)
    for wave in waves:
        total += np.sin(angle * wave + random.random() * 2.0 * np.pi) * (0.6 + 0.4 * random.random())
    return total / len(waves)


def muzzle_flash():
    random = np.random.default_rng(1)
    x, y = grid(256, 256)
    radius, angle = np.hypot(x, y), np.arctan2(y, x)
    # Five spikes of uneven length around a round core
    spikes = np.abs(np.cos(angle * 2.5 + 0.4)) ** 6 * (0.75 + 0.25 * ring_noise(random, angle, [1, 2, 3]))
    reach = 0.3 + 0.6 * spikes
    flame = np.clip(1.0 - radius / reach, 0.0, 1.0) ** 1.3
    core = np.exp(-((radius / 0.2) ** 2))
    alpha = np.clip(flame + core, 0.0, 1.0) * smoothstep(0.98, 0.7, radius)
    save("muzzle_flash.png", mix([1.0, 0.55, 0.2], [1.0, 0.95, 0.8], np.clip(core + 0.6 * flame, 0.0, 1.0)), alpha)


def spark():
    x, y = grid(64, 64)
    # A bright line along the image's height, which a stretched particle lays along its velocity
    alpha = np.exp(-((x / 0.22) ** 2)) * smoothstep(1.0, 0.2, np.abs(y)) * smoothstep(0.95, 0.6, np.abs(x))
    save("spark.png", mix([1.0, 0.6, 0.25], [1.0, 0.95, 0.8], alpha), alpha)


def smoke():
    size = 128
    frames = []
    for frame in range(4):
        random = np.random.default_rng(10 + frame)
        x, y = grid(size, size)
        lumps = noise(random, size, 4)
        radius = np.hypot(x, y) + (lumps - 0.5) * 0.7
        alpha = smoothstep(0.75, 0.05, radius) * (0.45 + 0.55 * noise(random, size, 6))
        alpha *= smoothstep(0.95, 0.75, np.hypot(x, y))
        shade = 0.75 + 0.25 * noise(random, size, 5)
        frames.append((shade, alpha))
    rows = [np.hstack([frames[0][part], frames[1][part]]) for part in (0, 1)]
    rows2 = [np.hstack([frames[2][part], frames[3][part]]) for part in (0, 1)]
    shade, alpha = (np.vstack([rows[part], rows2[part]]) for part in (0, 1))
    save("smoke.png", np.repeat(shade[..., None], 3, axis=2), alpha)


def tracer():
    x, y = grid(32, 256)
    # From nothing at the muzzle (the bottom) to a bright head at the hit (the top): its tail is close to the camera
    along = smoothstep(-0.95, 0.85, y) * smoothstep(1.0, 0.94, y)
    core = np.exp(-((x / 0.18) ** 2))
    alpha = np.clip(core + 0.35 * np.exp(-((x / 0.45) ** 2)), 0.0, 1.0) * along * smoothstep(0.98, 0.7, np.abs(x))
    save("tracer.png", mix([1.0, 0.55, 0.2], [1.0, 0.95, 0.75], core), alpha)


def bullet_hole():
    size = 256
    random = np.random.default_rng(3)
    x, y = grid(size, size)
    radius, angle = np.hypot(x, y), np.arctan2(y, x)
    wobble = ring_noise(random, angle, [2, 3, 5, 7, 11])
    grain = noise(random, size, 16)
    hole = 0.17 * (1.0 + 0.12 * wobble)
    chipped = 0.42 * (1.0 + 0.28 * ring_noise(random, angle, [3, 4, 6, 9, 13]))

    # The height of the surface: a deep hole, and around it a shallow crater where the wall chipped off
    crater = -0.10 * (1.0 - smoothstep(0.85, 1.0, radius / chipped)) * (0.7 + 0.6 * grain)
    height = crater - 0.35 * (1.0 - smoothstep(0.75, 1.15, radius / hole))
    down, right = np.gradient(height, 2.0 / size)
    normal = np.dstack([-right, down, np.ones_like(height)])  # The rows run down, the image's y up
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)

    soot = np.exp(-((radius / 0.55) ** 2)) * (0.5 + 0.5 * grain) * 0.55
    chip = 1.0 - smoothstep(0.92, 1.04, radius / chipped)
    alpha = np.maximum(chip, soot) * smoothstep(0.95, 0.7, radius)
    color = mix([0.05, 0.045, 0.04], [0.5, 0.48, 0.45], chip * (0.65 + 0.35 * grain))
    color = color * smoothstep(0.85, 1.25, radius / hole)[..., None] + 0.008
    save("bullet_hole.png", color, alpha)
    Image.fromarray(np.round((normal * 0.5 + 0.5) * 255.0).astype(np.uint8), "RGB").save(FOLDER / "bullet_hole_normal.png", optimize=True)


muzzle_flash()
spark()
smoke()
tracer()
bullet_hole()
