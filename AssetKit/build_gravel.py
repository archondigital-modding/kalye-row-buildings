"""Gravel for the parking lots: a seamless picture of 4 x 4 m, colour and normals, drawn stone by stone. Goes into the mod, not into the atlas.
    python build_gravel.py"""
import os, numpy as np
from PIL import Image, ImageFilter
from scipy.spatial import cKDTree
N = 1024; HERE = os.path.dirname(os.path.abspath(__file__)); rng = np.random.default_rng(8)
y, x = np.mgrid[0:N, 0:N]; at = np.stack([x.ravel(), y.ravel()], 1).astype(float) + .5
def soft(cells):   # seamless clouds
    a = rng.random((cells, cells)); a = np.pad(a, 2, mode="wrap"); k = N // cells; im = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize(((cells + 4) * k,) * 2, Image.BICUBIC), float) / 255; c = 2 * k; im = im[c:c + N, c:c + N]
    return im
height = np.full((N, N), .12) + .1 * soft(64) + .08 * soft(256); colour = np.array((96, 88, 76)) * (.7 + .4 * soft(32) + .25 * soft(256))[..., None]
tone = np.array([(150, 146, 138), (128, 126, 122), (170, 164, 152), (112, 108, 102), (142, 130, 114), (158, 152, 140), (98, 96, 94)], float)
for count, size, lift in ((9000, 5.2, .35), (5200, 7.5, .6), (900, 11.5, .85)):   # small ones first, the big ones lie on top
    p = rng.random((count, 2)) * N; d, i = cKDTree(p, boxsize=N).query(at, k=2); r = size * rng.uniform(.6, 1.15, count); e = rng.uniform(0, np.pi, count); f = rng.uniform(.65, 1, count); n = i[:, 0]
    v = (at - p[n] + N / 2) % N - N / 2; a = v[:, 0] * np.cos(e[n]) + v[:, 1] * np.sin(e[n]); b = -v[:, 0] * np.sin(e[n]) + v[:, 1] * np.cos(e[n]); q = np.maximum(np.hypot(a, b / f[n]) / r[n], np.where(d[:, 1] - d[:, 0] < 1.2, 1., 0.)); on = (q < 1).reshape(N, N)
    dome = lift * np.sqrt(np.clip(1 - q ** 2.4, 0, 1)).reshape(N, N) + (.12 * rng.random(count))[n].reshape(N, N) + (a * rng.uniform(-.02, .02, count)[n]).reshape(N, N); c = (tone[rng.integers(0, len(tone), count)] * rng.uniform(.8, 1.12, (count, 1)))[n].reshape(N, N, 3) * (.72 + .36 * dome / lift)[..., None]
    height = np.where(on, np.maximum(height, .1 + dome), height); colour = np.where(on[..., None], c, colour * (.86 if lift > .5 else 1))
colour *= (.98 + .3 * soft(8))[..., None]; gx, gy = np.roll(height, -1, 1) - np.roll(height, 1, 1), np.roll(height, -1, 0) - np.roll(height, 1, 0); nm = np.stack([-gx * 1.6, gy * 1.6, np.ones_like(gx)], -1); nm /= np.linalg.norm(nm, axis=-1, keepdims=True)
Image.fromarray(colour.clip(0, 255).astype(np.uint8)).save(f"{HERE}/../Mod/Data/gravel_colour.jpg", quality=86); Image.fromarray((nm * 127.5 + 127.5).astype(np.uint8)).save(f"{HERE}/../Mod/Data/gravel_normal.jpg", quality=88, subsampling=0)
