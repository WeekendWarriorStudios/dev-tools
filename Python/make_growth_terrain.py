"""Heightmaps for the growth test terrain (plain Python: numpy, scipy, Pillow; not run in Unreal).

A 512 m square: rolling woodland for X < 0, sandstone desert for X > 0. Each ground surface gets its own heightmap: the
real terrain where that surface belongs, a little below it elsewhere. build_growth_test_map.py stacks them as voxel
stamps blended by maximum, so the highest one decides the surface and Voxel blends them where they meet.

Usage: python make_growth_terrain.py [output folder]
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

SIZE, METERS = 1024, 512.0
LOW, HIGH = -2000.0, 3000.0  # cm covered by the 16-bit range
SINK = 140.0                 # cm a surface drops below the terrain where it does not belong
RNG = np.random.default_rng(58)


def noise(wavelength_m, octaves=4, falloff=0.5):
    """Smooth fractal noise with mean 0 and deviation 1."""
    total = np.zeros((SIZE, SIZE))
    for octave in range(octaves):
        sigma = wavelength_m / 2 ** octave / (METERS / SIZE) / 4
        layer = gaussian_filter(RNG.standard_normal((SIZE, SIZE)), max(sigma, 0.7), mode="wrap")
        total += layer / layer.std() * falloff ** octave
    return total / total.std()


def step(low, high, x):
    t = np.clip((x - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


axis = (np.arange(SIZE) + 0.5) / SIZE * METERS - METERS / 2
X, Y = np.meshgrid(axis, axis)

# Woodland: rolling ground cut by a winding stream bed.
forest = 330 * noise(110, 3) + 26 * noise(14, 3)
stream = np.abs(X + 95 + 26 * np.sin(Y / 31) + 11 * np.sin(Y / 13 + 1))
bed = 1 - step(2.5, 17, stream)
forest = forest * (1 - 0.55 * bed) - 190 * bed

# Desert: flat ground, two levels of sandstone shelf, and a dry wash.
shelf = noise(75, 3)
desert = 60 * noise(60, 3) + 9 * noise(9, 3) + 330 * step(0.55, 1.0, shelf) + 280 * step(1.3, 1.75, shelf)
wash_distance = np.abs(Y - 30 - 30 * np.sin(X / 37) - 9 * np.sin(X / 12))
wash = (1 - step(3, 15, wash_distance)) * (1 - step(0.4, 0.8, shelf))
desert -= 110 * wash

side = step(-13, 13, X + 7 * noise(28, 2))
height = forest * (1 - side) + desert * side
gy, gx = np.gradient(gaussian_filter(height, 1.5), METERS / SIZE * 100)
slope = np.degrees(np.arctan(np.hypot(gx, gy)))
hollow = gaussian_filter(height, 24) - height  # cm below the surroundings

forest_weights = {
    "ForestLeafLitter": 0.62 + 0.0 * X,
    "ForestMoss": 0.45 + 0.24 * noise(26, 3) + 0.0022 * hollow - 0.25 * bed,
    "ForestDirt": 0.36 + 0.24 * noise(33, 3) - 0.0018 * hollow,
    "ForestStones": 1.35 * (1 - step(1.5, 7, stream + 1.5 * noise(7, 2))) + 0.9 * step(17, 27, slope),
}
desert_weights = {
    "SandstoneGround": 0.62 + 0.0 * X,
    "SandstoneGravel": 0.34 + 0.22 * noise(24, 3) + 0.75 * wash,
    "Sandstone": 1.3 * step(14, 25, slope) + 0.75 * step(0.95, 1.25, shelf) + 0.12 * noise(12, 2),
}
weights = {k: w - 3 * side for k, w in forest_weights.items()} | {k: w - 3 * (1 - side) for k, w in desert_weights.items()}
best = np.max(np.stack(list(weights.values())), axis=0)

out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / "SourceArt/Environment/GrowthTerrain"
out.mkdir(parents=True, exist_ok=True)
share = {}
for key, weight in weights.items():
    layer = height - SINK * np.clip((best - weight) / 0.5, 0, 1)
    raw = np.clip((layer - LOW) / (HIGH - LOW), 0, 1) * 65535
    raw.round().astype("<u2").tofile(out / f"T_Growth_{key}.r16")
    share[key] = round(float((weight >= best).mean()), 3)
info = {"size": SIZE, "scale_xy": METERS / SIZE * 100, "scale_z": HIGH - LOW, "offset_z": LOW, "surfaces": list(weights),
        "winner_share": share, "height_cm": [float(height.min()), float(height.max())],
        "slope_deg_50_95_max": [round(float(v), 1) for v in np.percentile(slope, [50, 95, 100])]}
(out / "growth_terrain.json").write_text(json.dumps(info, indent=2))
np.save(out / "height_check.npy", height[::16, ::16].astype(np.float32))
winner = np.argmax(np.stack(list(weights.values())), axis=0)
colours = np.array([[196, 120, 60], [110, 130, 40], [100, 80, 60], [150, 150, 140], [214, 140, 90], [170, 110, 80], [230, 90, 50]])
light = np.clip(0.75 - (gx + gy) * 0.9, 0.2, 1.3)[..., None]
Image.fromarray(np.clip(colours[winner] * light, 0, 255).astype(np.uint8)).save(out / "preview.png")
print(json.dumps(info))
