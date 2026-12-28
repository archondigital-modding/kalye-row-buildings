"""Paints signs over in place, so that the other hundred buildings keep their spots on the sheet: python repaint.py board_malabanan ten_malabanan"""
import sys, json, os, numpy as np
from PIL import Image
import build_atlas as B
HERE, N, P = os.path.dirname(os.path.abspath(__file__)), B.SIZE, 4   # 4: the last board went into a narrow gap
A = json.load(open(f"{HERE}/atlas/atlas.json")); im = {n: np.asarray(Image.open(f"{HERE}/atlas/KLYAtlas_{n}.png")).copy() for n in ("BaseColor", "Emissive")}
for n in sys.argv[1:]:
    q = A[n]; x, y, w, h = round(q["u0"] * N), round((1 - q["v1"]) * N), round((q["u1"] - q["u0"]) * N), round((q["v1"] - q["v0"]) * N); a = (np.asarray(Image.open(f"{HERE}/brands/signs/{n}.png").convert("RGB").resize((w, h), Image.LANCZOS), np.float32) * (.88 + .16 * B.fractal(w, h, 40))[..., None]).clip(0, 255)
    old = im["Emissive"][y:y + h, x:x + w].mean() / max(1, im["BaseColor"][y:y + h, x:x + w].mean()); e = lambda m: np.pad(m, ((P, P), (P, P), (0, 0)), mode="edge"); s = np.s_[y - P:y + h + P, x - P:x + w + P]; im["BaseColor"][s] = e(a); im["Emissive"][s] = e(a * old); print(n, w, h, f"glow {old:.2f}")
for n, v in im.items():
    Image.fromarray(v).save(f"{HERE}/atlas/KLYAtlas_{n}.png", optimize=True); Image.fromarray(v).resize((N // 2, N // 2), Image.BOX).save(f"{HERE}/../KLYAtlas-2048/KLYAtlas_{n}.png", optimize=True)
