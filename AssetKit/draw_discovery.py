"""The neon of the Discovery club: python draw_discovery.py -> neon/KLYNeon_*.png, neon/neon.json. A sheet of its own, 2048 x 1024, because the atlas is full.
The letters themselves are solid: trace_logo.py.
Pink and red only. Fonts under the OFL, everything drawn here except the entrance, which is our own club picture in other colours."""
import base64, colorsys, json, os
import numpy as np
from PIL import Image, ImageFilter
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); import sys; sys.path.insert(0, HERE + "/brands")
from draw_neon import tube, T
PINK, RED, BG = "#ff2f9e", "#ff2036", "#12060c"; FAM = {"yellowtail": "Yellowtail", "lilita-one": "Lilita One"}
R = {"door": (4, 4, 1400, 722), "glass": (1412, 4, 300, 400), "ktv": (1720, 4, 150, 400), "wash": (1878, 4, 90, 400), "pink": (1976, 6, 30, 396), "red": (2014, 6, 30, 396), "post1": (1412, 412, 268, 400), "post2": (1688, 412, 268, 400), "bulbs": (0, 796, 1400, 44), "facepink": (1968, 416, 34, 120), "facered": (2008, 416, 34, 120), "sidepink": (1968, 546, 34, 120), "sidered": (2008, 546, 34, 120), "facevery": (1968, 676, 34, 100), "sidevery": (2008, 676, 34, 100), "fblue": (1968, 800, 34, 60), "fwhite": (2008, 800, 34, 60), "fnavy": (1968, 870, 34, 60), "fside": (2008, 870, 34, 60)}   # x, y, w, h
rr = lambda x, y, w, h, r: f'<path d="M{x + r} {y} H{x + w - r} Q{x + w} {y} {x + w} {y + r} V{y + h - r} Q{x + w} {y + h} {x + w - r} {y + h} H{x + r} Q{x} {y + h} {x} {y + h - r} V{y + r} Q{x} {y} {x + r} {y} Z"/>'
flame = lambda x, y, k: f'<path d="M{x} {y} C{x - 46 * k} {y - 6 * k} {x - 50 * k} {y - 58 * k} {x - 20 * k} {y - 88 * k} C{x - 18 * k} {y - 66 * k} {x - 4 * k} {y - 62 * k} {x} {y - 76 * k} C{x + 6 * k} {y - 100 * k} {x - 4 * k} {y - 118 * k} {x - 8 * k} {y - 136 * k} C{x + 34 * k} {y - 112 * k} {x + 56 * k} {y - 66 * k} {x + 44 * k} {y - 32 * k} C{x + 38 * k} {y - 10 * k} {x + 22 * k} {y} {x} {y} Z"/>'
def ball(x, y, r):
    s = f'<path d="M{x - r} {y} A{r} {r} 0 1 1 {x + r} {y} A{r} {r} 0 1 1 {x - r} {y}"/>'; g = "".join(f"M{x - w} {y + d} Q{x} {y + d + b} {x + w} {y + d}" for d, w, b in ((-.5 * r, .86 * r, .22 * r), (0, r, .3 * r), (.5 * r, .86 * r, .22 * r))) + "".join(f"M{x} {y - r} Q{x + e * r} {y} {x} {y + r}" for e in (-1.05, 0, 1.05)); return s, f'<path d="{g}"/>'
b0, b1 = ball(1024, 0, 1); rays = lambda x, y, a, b: '<path d="' + " ".join(f"M{x + a * np.cos(t):.0f} {y + a * np.sin(t):.0f} L{x + b * np.cos(t):.0f} {y + b * np.sin(t):.0f}" for t in np.arange(0, 6.28, 6.2832 / 12)) + '"/>'
def poster(k):
    W = 268; s = tube(rr(12, 12, W - 24, 376, 22), RED if k else PINK, 5)
    if k == 0: a, b = ball(134, 118, 62); return s + tube(a, PINK, 5) + tube(b, PINK, 3) + tube(T("DISCO", "Lilita One", 62, 134, 262, ""), RED, 5) + tube(T("Sta. Mesa", "Yellowtail", 54, 134, 330, ""), PINK, 4)
    mic = '<path d="M168 70 A40 40 0 1 1 112 126 A40 40 0 1 1 168 70 M112 126 L168 70 M104 118 L64 214 L80 222 L160 134"/>'
    return s + tube(mic, PINK, 6) + tube(T("KTV", "Lilita One", 84, 134, 292, 'letter-spacing="4"'), RED, 6) + tube(T("20 rooms", "Yellowtail", 48, 134, 348, ""), PINK, 4)
SVG = {"post1": (268, 400, poster(0)), "post2": (268, 400, poster(1)), "ktv": (150, 400, tube(rr(10, 10, 130, 380, 26), PINK, 6) + "".join(tube(T(c, "Lilita One", 118, 75, 130 + 112 * i, ""), RED if i % 2 == 0 else PINK, 7) for i, c in enumerate("KTV")))}


def shots():
    css = "".join(f"@font-face{{font-family:'{n}';src:url(data:font/woff2;base64,{base64.b64encode(open(f'{HERE}/brands/fonts/{k}-latin-400-normal.woff2', 'rb').read()).decode()})}}" for k, n in FAM.items()); out = {}
    flt = '<defs><filter id="far" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur stdDeviation="16"/></filter><filter id="near" x="-20%" y="-40%" width="140%" height="180%"><feGaussianBlur stdDeviation="5"/></filter></defs>'
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport=dict(width=2048, height=3600)); pg.set_content(f"<style>{css}body{{margin:0}}svg{{display:block}}</style>" + "".join(f"<span style=\"font-family:'{n}'\">.</span>" for n in FAM.values()) + "".join(f'<svg id="{k}" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{flt}<rect width="{w}" height="{h}" fill="{BG}"/>{body}</svg>' for k, (w, h, body) in SVG.items())); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(600)
        for k in SVG: pg.locator("#" + k).screenshot(path=f"/tmp/_{k}.png"); out[k] = np.asarray(Image.open(f"/tmp/_{k}.png").convert("RGB")).astype(float)
        b.close()
    return out


def main():
    base = np.zeros((1024, 2048, 3)); glow = np.zeros((1024, 2048, 3))
    def put(k, b, g): x, y, w, h = R[k]; base[y:y + h, x:x + w] = b; glow[y:y + h, x:x + w] = g
    for k, a in shots().items(): put(k, a * .62 + 4, a * np.clip((a.max(-1, keepdims=True) - 26) / 40, 0, 1))
    w, h = R["door"][2:]; a = np.asarray(Image.open(f"{HERE}/shops/club1.jpg").convert("RGB").resize((w, h), Image.LANCZOS)).astype(float) / 255   # purple to hot pink, gold to red
    H = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).convert("HSV")).astype(float) / 255; cold = (H[..., 0] > .6) & (H[..., 0] < .97); hue = np.where(cold, .915, .975); sat = np.clip(H[..., 1] * np.where(cold, 1.0, .8), 0, 1); v = np.clip(H[..., 2] * np.where(cold, 1.55, 1.05), 0, 1)
    door = np.asarray(Image.fromarray((np.stack([hue, sat, v], -1) * 255).astype(np.uint8), "HSV").convert("RGB")).astype(float)
    for k, x0 in (("post1", .087), ("post2", .762)):   # our posters in its two frames
        im = Image.open(f"/tmp/_{k}.png").convert("RGB"); X, Y, WW, HH = int(w * x0), int(h * .315), int(w * .157), int(h * .42); door[Y:Y + HH, X:X + WW] = np.asarray(im.resize((WW, HH), Image.LANCZOS))
    put("door", door * .72, door * .95)
    w, h = R["glass"][2:]; y, x = np.mgrid[0:h, 0:w]; rib = .72 + .28 * np.sin(x / 7.5) ** 2; g = (1 - y / h) * .55 + .35; c = np.array([255, 74, 168.]) * (1 - (y / h)[..., None] * .5) + np.array([255, 40, 66.]) * (y / h)[..., None] * .5; e = (rib * g)[..., None] * c; frame = (x < 8) | (x > w - 9) | (y < 8) | (y > h - 9) | (abs(x - w / 2) < 5) | (abs(y - 120) < 4); e[frame] = 0; b = e * .55 + np.array([70, 46, 58]) * .5; b[frame] = (232, 228, 226); put("glass", b, e * .9)
    w, h = R["wash"][2:]; y, x = np.mgrid[0:h, 0:w]; n = np.random.default_rng(5).normal(0, 1, (h, w)); n = np.asarray(Image.fromarray((n * 40 + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(float) * .35 - 45   # white plaster, lit from the bottom and a little from the top
    up = np.exp(-(1 - y / h) * 1.7) * (.55 + .45 * np.cos((x / w - .5) * 2.4)) + .32 * np.exp(-(y / h) * 3.2); put("wash", np.clip(np.array([238, 233, 230.]) + n[..., None], 0, 255), np.clip(up[..., None] * np.array([255, 196, 208.]) * .85, 0, 255))
    for k, c, g in (("facepink", (255, 84, 176), .95), ("facered", (255, 52, 70), .95), ("sidepink", (150, 30, 92), .22), ("sidered", (150, 22, 34), .22), ("facevery", (255, 62, 128), .95), ("sidevery", (150, 24, 62), .22), ("fblue", (46, 78, 190), .9), ("fwhite", (244, 246, 250), .7), ("fnavy", (30, 44, 120), .35), ("fside", (22, 34, 96), .12)): w, h = R[k][2:]; c = np.array(c, float) * np.ones((h, w, 1)); put(k, c * (.8 if g > .5 else 1), c * g)
    for k, c in (("pink", (255, 47, 158)), ("red", (255, 32, 54))):
        w, h = R[k][2:]; x = np.linspace(-1, 1, w)[None, :, None]; c = np.array(c, float); t = np.clip(c * (1 - .15 * abs(x)) + 215 * np.exp(-(x / .3) ** 2), 0, 255) * np.ones((h, 1, 1)); put(k, t * .8, t)
    w, h = R["bulbs"][2:]; y, x = np.mgrid[0:h, 0:w]; e = np.zeros((h, w, 3)); step = 32
    for i in range(w // step): c = np.array([(255, 110, 190), (255, 70, 84)][i % 2], float); d = np.hypot(x - (i + .5) * step, y - h / 2); e += np.exp(-(d / 13) ** 2)[..., None] * c * .7 + (d < 8)[..., None] * (c * .5 + 110)
    put("bulbs", np.clip(e * .5 + np.array([96, 12, 34]), 0, 255), np.clip(e + np.array([30, 2, 8]), 0, 255))
    os.makedirs(f"{HERE}/neon", exist_ok=True); im = lambda a: Image.fromarray(a.clip(0, 255).astype(np.uint8)); im(base).save(f"{HERE}/neon/KLYNeon_BaseColor.png"); im(glow).save(f"{HERE}/neon/KLYNeon_Emissive.png")
    Image.new("RGB", (512, 256), (128, 128, 255)).save(f"{HERE}/neon/KLYNeon_Normal.png"); Image.new("RGBA", (512, 256), (0, 0, 0, 76)).save(f"{HERE}/neon/KLYNeon_MaskMap.png")
    json.dump({k: dict(w=w, h=h, u0=(x + .75) / 2048, u1=(x + w - .75) / 2048, v0=1 - (y + h - .75) / 1024, v1=1 - (y + .75) / 1024) for k, (x, y, w, h) in R.items()}, open(f"{HERE}/neon/neon.json", "w"), indent=1)
    t = Image.new("RGB", (2048, 2048)); t.paste(im(glow), (0, 0)); t.paste(im(base), (0, 1024)); t.resize((1200, 1200)).save("/tmp/neon_prev.jpg", quality=88)


if __name__ == "__main__": main()
