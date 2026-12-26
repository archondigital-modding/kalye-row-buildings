"""Kalye kit, step 1: one shared 2048 atlas for every row building.

    python build_atlas.py            with the pictures in ads/ (third-party advertisements, see LICENSE.md)
    python build_atlas.py --half     the same sheet saved at 2048, a quarter of the memory
    python build_atlas.py --plain    made-up boards only, no real brands

Any sign can be replaced: put a picture called like the sign into ads/ (sign_fastfood.png, sign_convenience.png, ...), run this again.
Mask map channels as CS2 reads them: R metallic, G coat, B unused, A smoothness.
"""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); SIZE, PAD = 4096, 8; PLAIN = "--plain" in sys.argv
rng = np.random.default_rng(1571)

# name: (file, crop box in the 1024 px art, size in the atlas, real width in metres, smoothness)
CROPS = {
    "concrete": ("601ab0", (304, 263, 495, 350), (300, 139), 3.6, .15), 
    "sari2": ("f521a0", (296, 696, 603, 966), (236, 208), 3.0, .25),
    "door1": ("5219c2", (583, 607, 709, 899), (72, 170), .95, .15), "door3": ("d315ed", (344, 739, 454, 948), (85, 170), 1.0, .15), "door4": ("f521a0", (616, 734, 743, 938), (105, 170), 1.15, .2),
    "win1": ("07b554", (387, 432, 503, 536), (146, 130), 1.5, .35), "win3": ("601ab0", (357, 156, 471, 255), (150, 130), 1.5, .35), "win5": ("d315ed", (506, 734, 624, 840), (146, 130), 1.5, .35),
    "win6": ("3472e1", (268, 255, 413, 397), (133, 130), 1.4, .35), "win7": ("5219c2", (397, 607, 506, 722), (124, 130), 1.3, .35),
    "plants": ("d315ed", (339, 538, 680, 668), (256, 98), 2.6, .15),
}
PAINT = {"p_cream": (214, 202, 172), "p_white": (212, 210, 202), "p_pink": (206, 160, 148), "p_mint": (158, 190, 170), "p_blue": (140, 168, 190), "p_yellow": (218, 188, 116), "p_grey": (160, 160, 156), "p_brick": (168, 98, 78), "p_night": (58, 46, 72)}
FRESH = {"f_white": (232, 231, 224), "f_coral": (212, 124, 102), "f_sky": (118, 164, 194), "f_lime": (168, 188, 112), "f_lavender": (164, 152, 190), "f_sun": (232, 190, 96)}   # painted this year
IRON = {"iron_grey": ((158, 162, 164), .34), "iron_rust": ((138, 122, 110), .74), "iron_red": ((164, 84, 68), .3), "iron_green": ((92, 128, 112), .32),
        "iron_new": ((190, 197, 202), .04), "iron_blue": ((66, 100, 148), .16), "iron_maroon": ((118, 50, 46), .2), "iron_cream": ((192, 178, 146), .36), "iron_brown": ((112, 70, 48), .9), "iron_tar": ((104, 100, 96), .5)}
RIBBED = {"iron_blue", "iron_maroon", "iron_cream"}   # long-span sheets: flat pans between narrow ribs, not waves
FLAT = {"dark": ((26, 23, 21), 0, .1), "steel": ((120, 122, 122), .6, .4), "trim": ((196, 192, 182), 0, .2), 
        "red": ((178, 44, 38), 0, .35), "green": ((32, 108, 78), 0, .35), "blue": ((34, 74, 150), 0, .35), "yellow": ((232, 182, 44), 0, .35), "orange": ((222, 116, 40), 0, .35), "teal": ((14, 92, 96), 0, .35), "navy": ((24, 36, 98), 0, .35), "tank": ((66, 128, 176), .2, .5), "lamp": ((246, 242, 226), 0, .3), "soffit": ((158, 156, 148), 0, .2), "pave": ((150, 146, 138), 0, .15), "wire": ((22, 22, 22), 0, .3)}
ADS = {"ad_wide1": ((250, 113), 2.8, ("CASH IN",), (24, 92, 190), (255, 255, 255)), "ad_wide2": ((250, 113), 2.8, ("PADALA",), (30, 120, 96), (255, 255, 255)), "ad_wide3": ((250, 125), 2.8, ("BAYAD BILLS", "DITO NA"), (245, 245, 240), (28, 64, 150)),
       "ad_wide4": ((250, 113), 2.8, ("LOAD", "24 ORAS"), (246, 198, 40), (160, 24, 28)), "ad_wide6": ((250, 140), 3.0, ("BAYAD", "CENTER"), (18, 60, 48), (240, 250, 240)),
       "ad_cash": ((170, 121), 1.4, ("CASH IN /", "CASH OUT"), (250, 250, 250), (20, 60, 180)), "ad_load": ((170, 121), 1.4, ("LOAD NA", "DITO!"), (18, 34, 120), (255, 255, 255)), "ad_tall": ((97, 121), 1.1, ("ROOM", "FOR", "RENT"), (250, 250, 246), (30, 30, 30))}
# name: (text, small text, background, letters, font)
SIGNS = { "sign_hardware": ("TATLONG BITUIN HARDWARE", "SEMENTO • YERO • PINTURA • TUBO", (28, 76, 160), (255, 226, 60), "cond"),
    "sign_genmdse": ("NEW LUCKY GENERAL MERCHANDISE", "WHOLESALE & RETAIL", (246, 240, 216), (176, 28, 32), "cond"), "sign_barber": ("KUYA BOY BARBERSHOP", "GUPIT • AHIT • MASAHE", (244, 244, 240), (28, 50, 120), "cond"),
    "sign_ukay": ("UKAY-UKAY", "BAGONG BUKAS! ALL ITEMS ₱50", (252, 222, 50), (30, 30, 30), "fat"),
    "sign_palengke": ("TALIPAPA NG BAYAN", "ISDA • KARNE • GULAY", (34, 116, 74), (255, 250, 230), "cond"), "sign_botika": ("BOTIKA SAN ROQUE", "GAMOT • BITAMINA", (244, 250, 246), (20, 130, 80), "cond"), "sign_bakery": ("PANADERIA DE MANILA", "MAINIT NA PANDESAL", (250, 232, 196), (134, 66, 28), "script"),
    "sign_vulca": ("VULCANIZING", "24 HRS • WELDING", (250, 250, 246), (190, 26, 26), "fat")}
BRANDS = ["nena", "ratsilog", "meowsilog", "sisig", "katim", "bacon", "laba", "utang", "utangnaman", "adobo", "fastfood", "convenience", "masahe"]; SMALLER = ["anuto", "shoge", "newyork", "boys", "there", "happyland", "wakasan", "raon", "boyet", "makati", "ligaya", "andeng"]   # our own, from brands/draw_brands.py
GF = "/usr/share/fonts/truetype/google-fonts"


def FONT(size, kind="cond"):
    import glob
    want = {"cond": ["*nton-Regular*", "*swald*", "DejaVuSansCondensed-Bold.ttf"], "fat": ["*angers*", "*LilitaOne*", "*nton-Regular*", "DejaVuSans-Bold.ttf"], "round": ["*redoka*", "Poppins-Bold.ttf", "DejaVuSans-Bold.ttf"], "script": ["*obster-Regular*", "*acifico*", "DejaVuSerif-Bold.ttf"]}[kind]
    for w in want:
        for f in sorted(glob.glob(f"{GF}/**/{w}", recursive=True) + glob.glob(f"/usr/share/fonts/truetype/dejavu/{w}")): return ImageFont.truetype(f, size)
    return ImageFont.load_default(size)


def noise(w, h, cell):
    small = rng.random((h // cell + 2, w // cell + 2)).astype(np.float32)
    return np.asarray(Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
def fractal(w, h, cell): return noise(w, h, cell) * .55 + noise(w, h, max(2, cell // 3)) * .3 + noise(w, h, max(2, cell // 9)) * .15


def picture(name, size):
    if PLAIN: return None
    for ext in ("png", "jpg", "jpeg"):
        if os.path.exists(f"{HERE}/ads/{name}.{ext}"): return np.asarray(Image.open(f"{HERE}/ads/{name}.{ext}").convert("RGB").resize(size, Image.LANCZOS), np.float32)


def fitted(d, box, text, kind, fill):
    x0, y0, x1, y1 = box; s = int((y1 - y0) * 1.1)
    while s > 6 and (FONT(s, kind).getlength(text) > x1 - x0 or sum(abs(v) for v in FONT(s, kind).getbbox(text)[1::2]) > (y1 - y0) * 1.5): s = int(s * .94)
    d.text(((x0 + x1) / 2, (y0 + y1) / 2), text, font=FONT(s, kind), fill=fill, anchor="mm")


def board(size, lines, bg, fg):
    w, h = size[0] * 3, size[1] * 3; im = Image.new("RGB", (w, h), bg); d = ImageDraw.Draw(im); n = len(lines)
    for i, t in enumerate(lines): fitted(d, (w * .06, h * (.08 + .84 * i / n), w * .94, h * (.08 + .84 * (i + 1) / n)), t, "cond", fg)
    d.rectangle((6, 6, w - 7, h - 7), outline=fg, width=6); return np.asarray(im.resize(size, Image.LANCZOS), np.float32)


def sign(name, size=(560, 102)):
    own = picture(name, size)
    if own is not None: return own
    text, small, bg, fg, kind = SIGNS[name]; w, h = size[0] * 3, size[1] * 3; im = Image.new("RGB", (w, h), bg); d = ImageDraw.Draw(im)
    fitted(d, (w * .04, h * .06, w * .96, h * .68), text, kind, fg); fitted(d, (w * .06, h * .7, w * .94, h * .92), small, "cond", fg)
    a = np.asarray(im.resize(size, Image.LANCZOS), np.float32)
    return np.clip(a * (.84 + .24 * fractal(*size, 26))[..., None], 0, 255)


def shutter(base, size=(310, 213)):
    w, h = size; y = np.arange(h); s = (.80 + .2 * np.sin(y / h * 28 * 2 * np.pi))[:, None].repeat(w, 1); n = fractal(w, h, 40); r = np.clip((n - .56) * 4, 0, .6)[..., None]
    a = np.array(base, np.float32) * (.86 + .24 * fractal(w, h, 60))[..., None] * s[..., None]; a = a * (1 - r) + np.array((122, 80, 58), np.float32) * r * s[..., None]
    a[:9] *= .55; a[-8:] *= .6; a[:, :5] *= .6; a[:, -5:] *= .6; ny = np.cos(y / h * 28 * 2 * np.pi)[:, None].repeat(w, 1) * .5
    return a, ny


def painted(base, size=(330, 276)):
    w, h = size; dark = sum(base) < 260; g = np.asarray(Image.open(f"{HERE}/source/601ab0.jpg").convert("RGB").crop((304, 263, 495, 350)).resize(size, Image.LANCZOS), np.float32); tone = g.mean(-1, keepdims=True) / g.mean()
    bare = np.clip((fractal(w, h, 44) - (.78 if dark else .66)) * 9, 0, .3 if dark else .7)[..., None]; streak = np.asarray(Image.fromarray((noise(w, 8, 5)[:8] * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
    a = np.array(base, np.float32) * (tone * .45 + .55) * (.92 + .16 * fractal(w, h, 80))[..., None]; a = a * (1 - bare) + g * bare
    return np.clip(a * (1 - .28 * np.clip((streak - .55) * 3, 0, 1) * fractal(w, h, 30))[..., None], 0, 255)


def fresh(base, size=(124, 104)):
    """New paint: hardly a mark, a little darker towards the foot of the wall, roller strokes if you look closely."""
    w, h = size; return np.clip(np.array(base, np.float32) * (.9 + .14 * fractal(w, h, 40) + .03 * noise(w, h, 3))[..., None] * np.linspace(1.02, .94, h)[:, None, None], 0, 255)


def corrugated(base, rust, w=276, h=138, waves=20, ribbed=False, tar=False):
    x = np.arange(w) / w * waves * 2 * np.pi; n = fractal(w, h, 30); streak = np.asarray(Image.fromarray((fractal(w, h, 14) * 255).astype(np.uint8)).resize((w, 12)).resize((w, h), Image.BICUBIC), np.float32) / 255
    k = np.clip((n * .6 + streak * .55 - (1 - rust)) * 3.2, 0, .85)[..., None]; col = np.array(base, np.float32) * (.86 + .28 * fractal(w, h, 60))[..., None]; rr = np.array((122, 80, 58), np.float32) * (.6 + .75 * fractal(w, h, 18))[..., None]
    wave, slope = np.sin(x), -np.cos(x)
    if ribbed: p = (np.arange(w) / w * 9) % 1; wave = np.where(p < .16, 1., np.where(p < .24, -.7, .35)); slope = np.where(p < .05, -1., np.where((p > .12) & (p < .18), 1., 0.))
    a = (col * (1 - k) + rr * k) * (.8 + .2 * wave)[None, :, None]
    if tar: t = np.clip((fractal(w, h, 34) - .7) * 16, 0, 1)[..., None]; a = a * (1 - t) + np.array((44, 42, 42), np.float32) * (.8 + .3 * fractal(w, h, 9))[..., None] * t
    for lap in range(0, h, 74 if not ribbed else h): a[lap:lap + 2] *= .6
    return np.clip(a, 0, 255), slope[None, :].repeat(h, 0) * .62, k[..., 0]


def tiles(base, size=(230, 207), n=(10, 9)):
    w, h = size; im = Image.new("RGB", size, (150, 146, 138)); d = ImageDraw.Draw(im); g = random.Random(sum(base)); cw, ch = w / n[0], h / n[1]
    for i in range(n[0]):
        for j in range(n[1]): f = g.uniform(.86, 1.08); d.rectangle((i * cw + 1, j * ch + 1, (i + 1) * cw - 2, (j + 1) * ch - 2), fill=tuple(min(255, int(c * f)) for c in base))
    return np.asarray(im, np.float32) * (.86 + .24 * fractal(w, h, 40))[..., None]


def window(kind):
    """Made for these fronts: a wide aluminium slider, old steel casements with small panes, and a grilled one."""
    size, bars = {"wslide": ((460, 260), 4), "wsteel": ((400, 260), 6), "wgrill": ((400, 260), 4)}[kind]; W, H = size[0] * 3 // 2, size[1] * 3 // 2; g = random.Random(kind); im = Image.new("RGB", (W, H), (196, 194, 186)); d = ImageDraw.Draw(im); m = 12
    for k in range(bars):
        x0, x1 = m + (W - 2 * m) * k / bars, m + (W - 2 * m) * (k + 1) / bars; c = g.choice([(44, 54, 60), (60, 72, 78), (34, 40, 46), (120, 112, 98)]); d.rectangle((x0 + 5, m, x1 - 5, H - m), fill=c)
        d.polygon([(x0 + 5, H * .7), (x0 + 5, H * .4), (x1 - 5, H * .1), (x1 - 5, H * .4)], fill=tuple(min(255, v + 26) for v in c))
        if kind == "wsteel":
            for j in range(1, 4): d.rectangle((x0, H * j / 4 - 3, x1, H * j / 4 + 3), fill=(120, 116, 106))
    if kind == "wgrill":
        for k in range(1, 14): d.rectangle((W * k / 14 - 3, 0, W * k / 14 + 3, H), fill=(226, 224, 216))
        for j in (.3, .7): d.rectangle((0, H * j - 4, W, H * j + 4), fill=(226, 224, 216))
    if kind == "wslide": d.rectangle((m, H * .3 - 4, W - m, H * .3 + 4), fill=(196, 194, 186))
    return np.asarray(im.resize(size, Image.LANCZOS), np.float32) * (.88 + .2 * fractal(*size, 30))[..., None]


# Letters as pen strokes in a box one high: a scrawl, not a font.
PEN = {"J": (.6, [[(.1, .02), (.62, 0)], [(.42, 0), (.44, .7), (.3, .98), (.08, .9), (.02, .72)]]), "O": (.66, [[(.4, .04), (.12, .2), (.04, .6), (.2, .95), (.46, .9), (.6, .5), (.5, .12), (.3, .05)]]),
       "N": (.66, [[(.06, 1), (.08, .04), (.5, .96), (.56, 0)]]), "B": (.62, [[(.08, 1), (.1, .02), (.44, .06), (.48, .3), (.14, .46), (.52, .58), (.5, .88), (.06, .98)]]), "V": (.6, [[(.02, .04), (.26, .98), (.58, 0)]]), "I": (.26, [[(.12, .06), (.1, .98)]])}


def scrawl(text, ground, colour, seed, size=(300, 89), under=None):
    """An urban legend of Lucena City: somebody keeps writing this name on walls. Sprayed on a patch that was painted over before."""
    g = random.Random(seed); w, h = size[0] * 4, size[1] * 4; im = Image.fromarray(np.clip(ground, 0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS)
    def write(t, x0, x1, y0, y1, c, width, alpha):
        lay = Image.new("L", (w, h), 0); d = ImageDraw.Draw(lay); total = sum(PEN[q][0] + .12 if q != " " else .4 for q in t); k = (x1 - x0) / total; x = x0
        for q in t:
            if q == " ": x += .4 * k; continue
            up, tilt, big = g.uniform(-.07, .07), g.uniform(-.1, .1), g.uniform(.88, 1.1)
            for stroke in PEN[q][1]:
                p = [(x + (u * big + (1 - v) * tilt) * k, y0 + (y1 - y0) * (v * big + up)) for u, v in stroke]
                fine = [tuple(sum(b * q0[i] for b, q0 in zip(((-t0 + 2 * t0 ** 2 - t0 ** 3) / 2, (2 - 5 * t0 ** 2 + 3 * t0 ** 3) / 2, (t0 + 4 * t0 ** 2 - 3 * t0 ** 3) / 2, (-t0 ** 2 + t0 ** 3) / 2), (p[max(0, j - 1)], p[j], p[j + 1], p[min(len(p) - 1, j + 2)]))) for i in (0, 1)) for j in range(len(p) - 1) for t0 in [m / 60 for m in range(61)]]
                for u, v in fine: r = width * g.uniform(.94, 1.04); d.ellipse((u - r, v - r, u + r, v + r), fill=255)
                if g.random() < .3: u, v = p[-1]; d.line((u, v, u, v + g.uniform(20, 70)), fill=210, width=5)   # a run of paint
            x += (PEN[q][0] + .12) * k
        lay = lay.filter(ImageFilter.GaussianBlur(2.2)).point(lambda v: int(v * alpha)); im.paste(Image.new("RGB", (w, h), c), (0, 0), lay)
    if under: write(under, w * .3, w * .92, h * .3, h * .9, (226, 224, 216), 9, .5)
    write(text, w * .07, w * .93, h * .2, h * .78, colour, 11, .92); return np.asarray(im.resize(size, Image.LANCZOS), np.float32)


def cloth(k, n=40):
    """Swatches of washing; the garments themselves are cut in build_kit.py."""
    y, x = np.mgrid[0:n, 0:n]; a = np.zeros((n, n, 3), np.float32); C = lambda c, at: a.__setitem__(at, c)
    base, second, kind = CLOTH[k]; a[:] = base
    if kind == "stripe": C(second, (y // 5) % 2 == 0)
    elif kind == "check": C(second, ((x // 6) % 2 == 0) ^ ((y // 6) % 2 == 0))
    elif kind == "plaid": a[(x // 5) % 3 == 0] = a[(x // 5) % 3 == 0] * .5 + np.array(second) * .5; a[(y // 5) % 3 == 0] = a[(y // 5) % 3 == 0] * .5 + np.array(second) * .5
    elif kind == "flower": C(second, ((x % 13 - 6) ** 2 + ((y + (x // 13) * 6) % 13 - 6) ** 2) < 11)
    elif kind == "jersey": C(second, (x < 6) | (x > 33) | (y > 35)); C((240, 240, 236), (abs(x - 15) < 2) & (y > 9) & (y < 26) | (abs(x - 24) < 2) & (y > 9) & (y < 26))
    return a * (.84 + .16 * np.sin(x / n * 15 + 1.2 * np.sin(y / n * 4)))[..., None]
CLOTH = {"c_white": ((232, 230, 224), None, ""), "c_navy": ((44, 58, 96), None, ""), "c_denim": ((92, 120, 156), None, ""), "c_red": ((186, 48, 50), None, ""), "c_lime": ((176, 206, 70), None, ""), "c_black": ((44, 42, 44), None, ""), "c_khaki": ((178, 156, 112), None, ""), "c_pink": ((228, 150, 168), None, ""),
         "c_stripe": ((226, 226, 222), (60, 92, 150), "stripe"), "c_check": ((200, 74, 66), (232, 216, 200), "check"), "c_plaid": ((70, 104, 84), (226, 206, 120), "plaid"), "c_flower": ((92, 74, 142), (240, 190, 90), "flower"), "c_duster": ((236, 206, 196), (190, 70, 96), "flower"), "c_jersey": ((236, 176, 40), (80, 40, 120), "jersey"), "c_jersey2": ((186, 36, 40), (240, 240, 236), "jersey")}
PHOTO = {"fastfood": (820, 457), "convenience": (820, 423)}   # the rest: 520 x 268
SHOPS = ["fastfood", "convenience", "nena", "ratsilog", "meowsilog", "sisig", "katim", "bacon", "laba", "utang", "utangnaman", "adobo", "hardware", "ukay", "barber", "genmdse", "bar", "palengke", "botika", "vulca", "club1", "club2", "club3", "club4", "spa", "hotel", "sound", "music"]   # pictures in shops/, nobody in them


LIT = ["win1", "win3", "win5", "win6", "win7", "wslide", "wsteel", "wgrill"]
SIGN_GLOW = {"nena": .62, "vulca": .3, "hardware": .35, "genmdse": .35, "palengke": .4, "ukay": .4, "barber": .45, "bar": 1.0, "fastfood": 1.0, "convenience": 1.0}
WARM, COOL, AMBER = np.array((255, 196, 120), np.float32), np.array((214, 232, 255), np.float32), np.array((255, 160, 84), np.float32)


NEON = {}


def glow(name, a):
    """What shines at night, in colour and brightness: shops and signs bright, homes dim. It stays on while the building has power; daylight drowns it."""
    h, w = a.shape[:2]; lum = a.mean(-1, keepdims=True) / 255
    if name.endswith("_lit"):   # a room with the light on, behind curtains: dim, warm bulbs or a cool fluorescent tube
        n = name[:-4]; y, x = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(x / w, 1 - x / w), np.minimum(y / h, 1 - y / h)); inner = np.clip((e - .05) * 30, 0, 1)[..., None]
        room = np.where(lum < .6, 1, .08) if n.startswith("w") and not n.startswith("win") else .3 + .9 * lum
        k = LIT.index(n); side = x / w if k % 2 else 1 - x / w; drape = np.clip((side - (.45 + .1 * (k % 3))) * 14, 0, 1); fold = .8 + .2 * np.sin(x / w * (46 + 5 * k))   # a curtain half drawn, a lamp somewhere in the room
        lamp = np.exp(-(((x / w - (.3 if k % 2 else .7)) / .34) ** 2 + ((y / h - .3) / .5) ** 2)); room = room * ((1 - drape) * (.22 + 1.0 * lamp) + drape * fold * .5)[..., None]
        return inner * room * (.6 + .4 * (1 - y / h))[..., None] * {"win1": WARM, "win3": COOL, "win5": AMBER, "win6": WARM, "win7": COOL, "wslide": WARM, "wsteel": COOL, "wgrill": AMBER}[n] * .5
    if name in NEON: return NEON[name] * 1.0
    if name.startswith("shop_"): return a * .95
    if name.startswith("sari"): return a * .6
    if name.startswith("sign_"): return a * SIGN_GLOW.get(name[5:], .75)
    if name.startswith(("blade_", "poster_")): return a * .9
    if name.startswith(("ten_", "board_")): return a * (.5 if name[0] == "b" else .32)
    if name.startswith("ad_") : return a * .5
    if name == "lamp": return np.zeros_like(a) + (255, 244, 214)
    if name == "soffit": return np.zeros_like(a) + (84, 76, 58)
    if name == "pave": return (np.zeros_like(a) + (74, 66, 50)) * np.linspace(1, .15, h)[::1, None, None]
    return np.zeros_like(a)


BOARDS = tuple("board_" + n for n in ("generic", "pwede", "sameday", "typical", "malayo", "balikan", "ordinary", "gising", "manok", "average", "pasado", "computer", "doon", "unity"))


def main():
    parts = []
    def add(name, a, metres, smooth=.2, metal=0., nx=None, ny=None, bump=0.):
        z = np.zeros(a.shape[:2], np.float32)
        if bump: l = np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("L").filter(ImageFilter.GaussianBlur(1)), np.float32) / 255; gy, gx = np.gradient(l); nx, ny = -gx * bump, gy * bump
        parts.append((name, np.clip(a, 0, 255), z if nx is None else nx, z if ny is None else ny, z + metal, z + smooth, metres))
    for n, (f, box, size, metres, smooth) in CROPS.items():
        size = (size[0] * 2, size[1] * 2)
        im = Image.open(f"{HERE}/source/{f}.jpg").convert("RGB").crop(box).resize(size, Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.4, 60, 2)); add(n, np.asarray(im, np.float32), metres, smooth, bump=2.0)
    im = Image.open(f"{HERE}/source/3472e1.jpg").convert("RGB").crop((206, 794, 410, 868)).resize((270, 135), Image.LANCZOS); b = np.concatenate([np.concatenate([np.asarray(im, np.float32)] * 2, 1)] * 2, 0)   # hollow blocks at their real size
    add("block", b * (.84 + .26 * fractal(540, 270, 110))[..., None] * (.95, .93, .9), 4.2, .12, bump=2.0)
    for n, c in PAINT.items(): add(n, painted(c), 4.2, .18, bump=1.2)
    for n, c in FRESH.items(): add(n, fresh(c), 4.2, .32)
    for n, (c, r) in IRON.items(): a, nx, k = corrugated(c, r, ribbed=n in RIBBED, tar=n == "iron_tar"); add(n, a, 2.3, .42 - .3 * k, .7 * (1 - k), nx)
    for n, c in (("t_white", (206, 208, 200)), ("t_green", (92, 142, 122)), ("t_maroon", (134, 62, 56))): add(n, tiles(c), 2.4, .4, bump=1.0)
    for n, c in (("shut_grey", (170, 172, 170)), ("shut_blue", (74, 104, 150)), ("shut_green", (80, 124, 98))): a, ny = shutter(c); add(n, a, 4.2, .3, .3, ny=ny)
    for n in ("wslide", "wsteel", "wgrill"): a = window(n); add(n, a, {"wslide": 2.6, "wsteel": 2.3, "wgrill": 2.3}[n], .5, bump=1.0)
    for n in LIT: a = next(p for p in parts if p[0] == n); q = np.asarray(Image.fromarray(a[1].clip(0, 255).astype(np.uint8)).resize((int(a[1].shape[1] * .72), int(a[1].shape[0] * .72)), Image.LANCZOS), np.float32); add(n + "_lit", q, a[6], .4, bump=1.0)
    for n, size, m in (("blade_hotel", (170, 170), 1.1), ("blade_manok", (200, 200), 1.1), ("blade_mart", (200, 200), 1.1), ("poster_manok", (200, 280), 1.0), ("label_ice", (120, 120), .7)): add(n, np.asarray(Image.open(f"{HERE}/brands/signs/{n}.png").convert("RGB").resize(size, Image.LANCZOS), np.float32), m, .3)
    for n in SHOPS:
        own = next((f"{HERE}/shops/{n}.{x}" for x in ("png", "jpg") if os.path.exists(f"{HERE}/shops/{n}.{x}")), None) or sys.exit(f"missing: shops/{n}.jpg")
        add("shop_" + n, np.asarray(Image.open(own).convert("RGB").resize(PHOTO.get(n, (520, 268)), Image.LANCZOS), np.float32), 6.0, .3)
    for n in SIGNS: add(n, sign(n), 5.6, .3)
    wall = np.asarray(Image.open(f"{HERE}/source/601ab0.jpg").convert("RGB").crop((312, 270, 490, 323)).resize((300, 89), Image.LANCZOS), np.float32)
    add("tag1", np.asarray(Image.fromarray(scrawl("JON BON JOVI", wall, (24, 22, 24), 11).clip(0, 255).astype(np.uint8)).resize((460, 136), Image.BICUBIC), np.float32), 4.6, .15); add("tag2", np.asarray(Image.fromarray(scrawl("BON JOVI", painted((120, 178, 184), (300, 89)), (28, 24, 40), 12, under="BON").clip(0, 255).astype(np.uint8)).resize((460, 136), Image.BICUBIC), np.float32), 4.6, .15); add("tag3", np.asarray(Image.fromarray(scrawl("JON BON JOVI", painted(PAINT["p_grey"], (300, 89)), (178, 28, 30), 13).clip(0, 255).astype(np.uint8)).resize((460, 136), Image.BICUBIC), np.float32), 4.6, .15)
    # the same hand on a hollow block wall and on two shutters, to go under and between everybody else's tags
    add("tag_block", scrawl("JON BON JOVI", np.concatenate([b, b], 1)[:270, :910], (30, 40, 120), 14, (440, 130)), 4.6, .15)
    for n, base, c, k in (("shut_blue", "BON JOVI", (236, 234, 226), 15), ("shut_green", "JON BON JOVI", (22, 20, 24), 16)): g = next(p for p in parts if p[0] == n); add(n + "_jovi", scrawl(base, g[1], c, k, (310, 213)), 4.2, .3, .3, ny=g[3])
    for n, w, m in (("neon_hatinggabi", 1000, 14), ("neon_bahala", 1000, 13), ("neon_lantern", 700, 6.6), ("neon_huli", 860, 12), ("neon_obeer", 760, 7)):   # by day the tubes are off: dull glass on a dark board
        a = Image.open(f"{HERE}/brands/signs/{n}.png").convert("RGB"); a = np.asarray(a.resize((w, round(w * a.height / a.width)), Image.LANCZOS), np.float32); NEON[n] = a; add(n, a * .3 + a.mean(-1, keepdims=True) * .3 + 14, m, .4)
    for n in ("ten_malabanan", "ten_tatay", "ten_notaryo", "ten_japan", "ten_caregiver", "ten_nursing") + BOARDS:
        big = n.startswith("board"); size = (620, 112) if big else (330, 110); add(n, np.asarray(Image.open(f"{HERE}/brands/signs/{n}.png").convert("RGB").resize(size, Image.LANCZOS), np.float32) * (.88 + .16 * fractal(*size, 40))[..., None], 5.6 if big else 1.5, .3)
    for n in ("plate_malou", "plate_tasyo"): add(n, np.asarray(Image.open(f"{HERE}/brands/signs/{n}.png").convert("RGB").resize((330, 60), Image.LANCZOS), np.float32) * (.86 + .2 * fractal(330, 60, 30))[..., None], 3.0, .15)
    for n in BRANDS:
        a = np.asarray(Image.open(f"{HERE}/brands/signs/sign_{n}.png").convert("RGB").resize((700, 128), Image.LANCZOS), np.float32); add("sign_" + n, a * (.88 + .18 * fractal(700, 128, 80))[..., None], 6.6, .3)
    for n in SMALLER: a = np.asarray(Image.open(f"{HERE}/brands/signs/sign_{n}.png").convert("RGB").resize((600, 110), Image.LANCZOS), np.float32); add("sign_" + n, a * (.88 + .18 * fractal(600, 110, 80))[..., None], 6.6, .3)
    for n, (size, metres, lines, bg, fg) in ADS.items():
        size = (size[0] * 2, size[1] * 2)
        a = picture(n, size); add(n, board(size, lines, bg, fg) if a is None else a, metres, .3)
    for n, (c, metal, smooth) in FLAT.items(): add(n, np.array(c, np.float32) * (.84 + .32 * fractal(40, 40, 12))[..., None], .6, smooth, metal)
    for n in CLOTH: add(n, cloth(n), .8, .1)
    col = np.zeros((SIZE, SIZE, 3), np.float32) + 90; nor = np.zeros((SIZE, SIZE, 3), np.float32) + (0, 0, 1); mask = np.zeros((SIZE, SIZE, 4), np.float32); rects = {}
    import rectpack
    emi = np.zeros((SIZE, SIZE, 3), np.float32); parts.sort(key=lambda p: p[0]); best = None
    for algo, order in ((x, y) for x in (rectpack.MaxRectsBssf, rectpack.MaxRectsBaf, rectpack.MaxRectsBlsf, rectpack.MaxRectsBl, rectpack.SkylineMwfWm, rectpack.SkylineBlWm, rectpack.GuillotineBssfSas, rectpack.GuillotineBssfMaxas, rectpack.GuillotineBafSas) for y in (rectpack.SORT_AREA, rectpack.SORT_LSIDE, rectpack.SORT_SSIDE, rectpack.SORT_PERI, rectpack.SORT_DIFF, rectpack.SORT_RATIO)):
        pk = rectpack.newPacker(rotation=False, pack_algo=algo, sort_algo=order); [pk.add_rect(p[1].shape[1] + 2 * PAD, p[1].shape[0] + 2 * PAD, k) for k, p in enumerate(parts)]; pk.add_bin(SIZE, SIZE); pk.pack(); spots = {k: (x, y) for _, x, y, _, _, k in pk.rect_list()}
        if len(spots) == len(parts): best = spots; break
    if best is None: sys.exit(f"atlas is full: {sum((p[1].shape[0] + 2 * PAD) * (p[1].shape[1] + 2 * PAD) for p in parts) / SIZE ** 2:.0%} of the room asked for")
    for num, (name, a, nx, ny, metal, smooth, metres) in enumerate(parts):
        h, w = a.shape[:2]; W2, H2 = w + 2 * PAD, h + 2 * PAD; x, y = best[num]
        e = lambda m: np.pad(m, ((PAD, PAD), (PAD, PAD)) + ((0, 0),) * (m.ndim - 2), mode="edge"); sl = np.s_[y:y + H2, x:x + W2]; col[sl] = e(a); emi[sl] = e(glow(name, a).astype(np.float32))
        n = np.stack([e(nx), e(ny), np.ones((H2, W2), np.float32)], -1); nor[sl] = n / np.linalg.norm(n, axis=-1, keepdims=True); mask[sl] = np.stack([e(metal), np.zeros((H2, W2)), np.zeros((H2, W2)), e(smooth)], -1)
        rects[name] = dict(u0=(x + PAD) / SIZE, v0=1 - (y + PAD + h) / SIZE, u1=(x + PAD + w) / SIZE, v1=1 - (y + PAD) / SIZE, w=metres, h=metres * h / w)
    out = f"{HERE}/atlas"; os.makedirs(out, exist_ok=True)
    def save(a, name, mode=None):
        im = Image.fromarray(a.clip(0, 255).astype(np.uint8), mode); (im.resize((SIZE // 2,) * 2, Image.BOX) if "--half" in sys.argv else im).save(f"{out}/KLYAtlas_{name}.png", optimize=True)
    save(col, "BaseColor"); save(nor * 127.5 + 127.5, "Normal"); save(mask * 255, "MaskMap", "RGBA"); save(emi, "Emissive"); json.dump(rects, open(f"{out}/atlas.json", "w"), indent=1); print(len(rects), "parts,", f"{sum((p[1].shape[0] + 2 * PAD) * (p[1].shape[1] + 2 * PAD) for p in parts) / SIZE ** 2:.0%} full")


if __name__ == "__main__": main()
