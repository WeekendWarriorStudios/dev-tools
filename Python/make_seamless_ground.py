"""Make tileable ground textures from the Sandstone Desert rock scans (plain Python: numpy, scipy, Pillow; not Unreal).

The pack has rock scans but no ground surfaces. A scan is an atlas: sharp islands of rock with blurred padding between
them, so it cannot simply be tiled. This finds the sharp parts and lays overlapping pieces of them over a tile that wraps
round, using the same pieces for every map so they stay aligned.

Usage: python make_seamless_ground.py <folder with the exported PNGs> [output folder]
The output is imported by build_voxel_ninja_surfaces.py.
"""

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import binary_opening, distance_transform_edt, gaussian_filter

SCANS = {
    # scan, typical colour (that of the pack's larger rocks), and how far a feature may differ in brightness (0-255)
    # before it is left out: a bold mark would show up again in every repeat of the tile
    "SandstoneBedrock": ("Aset_rock_sandstone_M_rjFuh_2K", (172, 114, 83), 26),   # weathered slab
    "SandstoneGround": ("Aset_rock_sandstone_L_rlbx3_2K", (184, 125, 93), 17),    # sandy rock face
    "SandstoneGravel": ("Aset_rock_sandstone_M_saxvy_2K", (170, 116, 85), 24),    # packed rubble
}
MAPS = {"Albedo": "Albedo", "Normal": "Normal_LOD0", "Roughness": "Roughness", "Displacement": "Displacement"}
REACH = 330      # largest piece, as a radius in pixels
FEATHER = 26     # width of the blend between pieces


def load(path):
    img = np.asarray(Image.open(path)).astype(np.float32)
    if img.max() > 255:
        img /= 257.0
    if img.ndim == 2:
        img = img[..., None]
    return img[..., :3] / 255.0


def sharp_part(albedo, wrap=False):
    """Where the scan has real detail: neither blurred padding nor empty black."""
    mode = "wrap" if wrap else "nearest"
    grey = albedo.mean(-1) * 255
    detail = np.sqrt(gaussian_filter((grey - gaussian_filter(grey, 1.5, mode=mode)) ** 2, 5, mode=mode))
    return binary_opening((detail > 1.1) & (gaussian_filter(grey, 6, mode=mode) > 45), iterations=4)


def make(source, output, key, scan, seed):
    stem, colour, boldness = scan
    maps = {name: load(source / f"{stem}_{suffix}.png") for name, suffix in MAPS.items()}
    maps["Normal"] = maps["Normal"] * 2 - 1
    size = maps["Albedo"].shape[0]
    rng = np.random.default_rng(seed)
    sharp = sharp_part(maps["Albedo"])
    # Even out broad colour drift first, so pieces from different places match.
    weight = gaussian_filter(sharp.astype(np.float32), 90) + 1e-4
    typical = np.array(colour) / 255.0
    for c in range(3):
        broad = gaussian_filter(maps["Albedo"][..., c] * sharp, 90) / weight
        maps["Albedo"][..., c] *= (typical[c] / np.maximum(broad, 0.05))
    grey = maps["Albedo"].mean(-1) * 255
    calm = np.abs(gaussian_filter(grey, 7) - np.median(grey[sharp])) < boldness
    inside = distance_transform_edt(np.pad(binary_opening(sharp & calm, iterations=3), 1))[1:-1, 1:-1]
    names = list(maps)
    split = np.cumsum([maps[n].shape[-1] for n in names])[:-1]
    stack = np.concatenate([maps[n] for n in names], -1)
    out = np.zeros_like(stack)
    covered = np.zeros((size, size), np.float32)
    wobble = gaussian_filter(rng.standard_normal((size, size)).astype(np.float32), 14, mode="wrap")
    wobble *= 22 / wobble.std()
    limit = inside.max()
    pieces = 0
    while covered.min() < 0.98 and pieces < 1500:
        # The middle of the largest gap, found at a quarter of the resolution.
        small = covered.reshape(size // 4, 4, size // 4, 4).min((1, 3)) < 0.98
        n = size // 4
        gaps = distance_transform_edt(np.tile(small, (3, 3)))[n:2 * n, n:2 * n] if not small.all() else np.ones((n, n))
        ty, tx = 4 * np.array(np.unravel_index(np.argmax(gaps + rng.random(gaps.shape)), gaps.shape))
        room = max(limit * rng.uniform(0.35, 0.9), 45)
        spots = np.argwhere(inside[::8, ::8] > room) * 8
        sy, sx = spots[rng.integers(len(spots))]
        reach = int(min(REACH, sy, sx, size - 1 - sy, size - 1 - sx))
        if reach < 55:
            continue
        window = np.s_[sy - reach:sy + reach, sx - reach:sx + reach]
        yy, xx = np.mgrid[-reach:reach, -reach:reach]
        edge = np.minimum(inside[window] - 10, reach - np.hypot(yy, xx) - 30 + wobble[window])
        mask = np.clip(edge / FEATHER, 0, 1)[..., None]
        mask = mask * mask * (3 - 2 * mask)
        rows, cols = np.ix_((ty + np.arange(-reach, reach)) % size, (tx + np.arange(-reach, reach)) % size)
        out[rows, cols] = out[rows, cols] * (1 - mask) + stack[window] * mask
        covered[rows, cols] = np.maximum(covered[rows, cols], mask[..., 0])
        pieces += 1
    if covered.min() < 0.5:
        raise RuntimeError(f"{key}: tile still has gaps after {pieces} pieces")
    maps = dict(zip(names, np.split(out / np.maximum(covered, 1e-3)[..., None], split, -1)))
    maps["Normal"] /= np.linalg.norm(maps["Normal"], axis=-1, keepdims=True) + 1e-6
    maps["Normal"] = maps["Normal"] * 0.5 + 0.5
    for name, m in maps.items():
        px = (np.clip(m, 0, 1) * 255 + 0.5).astype(np.uint8)
        grey = name in ("Roughness", "Displacement")
        Image.fromarray(px[..., 0] if grey else px).save(output / f"T_{key}_{name}.png")
    a = maps["Albedo"] * 255
    inner = (np.abs(np.diff(a, axis=1)).mean() + np.abs(np.diff(a, axis=0)).mean()) / 2
    return (f"{key}: {pieces} pieces, blurred {1 - sharp_part(maps['Albedo'], True).mean():.1%} (scan {1 - sharp.mean():.1%}), "
            f"seam x {np.abs(a[:, 0] - a[:, -1]).mean():.1f}, seam y {np.abs(a[0] - a[-1]).mean():.1f}, neighbouring pixels {inner:.1f}")


if __name__ == "__main__":
    src = Path(sys.argv[1])
    out_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parents[2] / "SourceArt/Environment/SeamlessGround"
    out_dir.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(len(SCANS)) as pool:
        for job in [pool.submit(make, src, out_dir, k, scan, 100 + i) for i, (k, scan) in enumerate(SCANS.items())]:
            print(job.result())
