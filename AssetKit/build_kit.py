"""Kalye kit, step 2: Manila row buildings (shops below, homes above), low-poly on one shared atlas.

    pip install bpy numpy pillow
    python build_atlas.py && python build_kit.py ../Assets [--render FOLDER]

Fronts face -Y. Lots are in 8 m cells. Each asset: Name_WxD(.fbx, _LOD1.fbx, _LOD2.fbx), settings.json. docs/mounts.json lists where the game's OWN
props go (HVAC, antennas, solar panels, water tanks, fire escapes). Nothing of that kind is modelled here.
"""
import json, math, os, random, shutil, sys
import bpy

HERE = os.path.dirname(os.path.abspath(__file__)); A = json.load(open(f"{HERE}/atlas/atlas.json")); CELL, GROUND, FLOOR = 8.0, 3.9, 3.0
P = {}
def B(name, w, d, floors, paint, shops, **k): P[name] = dict(w=w, d=d, floors=floors, paint=paint, shops=shops, seed=1000 + 37 * len(P), **k)
# shops: (shop front, sign). passage: x of a 1.8 m walk-through as a share of the width (0 left, 1 right). lean: metres over a neighbouring alley cell.
B("KLYTindahan01", 1, 2, 3, "p_mint", [("shop_nena", "sign_nena")], top="iron", ads=["ad_cash", "ad_load"], balcony=[2])
B("KLYTindahan02", 1, 2, 3, "p_pink", [("sari2", "ad_wide3")], top="deck", ads=["ad_tall", "ad_load"], passage=1)
B("KLYSilog01", 1, 2, 3, "p_yellow", [("shop_ratsilog", "sign_ratsilog")], top="penthouse", ads=["ad_cash"])
B("KLYSilog02", 1, 2, 4, "p_blue", [("shop_meowsilog", "sign_meowsilog")], top="deck", ads=["ad_load"], balcony=[2, 3])
B("KLYSisig01", 2, 2, 3, "p_brick", [("shop_sisig", "sign_sisig"), ("shop_barber", "sign_barber")], top="deck", ads=["ad_wide2"], passage=.5)
B("KLYManok01", 2, 2, 3, "p_white", [("shop_fastfood", "sign_fastfood")], top="deck", band="teal", glass=True, fascia="teal", blade="blade_manok")
B("KLYMart01", 2, 2, 4, "p_cream", [("shop_convenience", "sign_convenience"), ("shop_adobo", "sign_adobo")], top="deck", band="navy", ads=["ad_wide6"], balcony=[2], blade="blade_mart")
B("KLYHardware01", 2, 3, 3, "p_grey", [("shop_hardware", "sign_hardware"), ("shut_blue", None)], top="warehouse", ads=["ad_wide4"], church="church_doon")
B("KLYBodega01", 3, 3, 3, "p_cream", [("shop_genmdse", "sign_genmdse"), ("shut_green", None), ("shop_vulca", "sign_vulca")], top="warehouse", ads=["ad_wide1"], church="church_unity")
B("KLYTalipapa01", 3, 2, 3, "p_mint", [("shop_palengke", "sign_palengke"), ("shop_palengke", None), ("shop_ukay", "sign_ukay")], top="penthouse", passage=.67, ads=["ad_wide3"])
B("KLYUkay01", 2, 2, 4, "p_pink", [("shop_ukay", "sign_ukay"), ("shop_bacon", "sign_bacon")], top="penthouse", balcony=[2, 3], ads=["ad_cash"])
B("KLYKTV01", 1, 2, 3, "p_brick", [("shop_bar", None)], top="iron", neon=("neon_lantern", 6.6, "pink"))
B("KLYPaupahan01", 2, 2, 5, "p_grey", [("shop_botika", "sign_botika"), ("shut_grey", "sign_bakery")], top="deck", balcony=[2, 3, 4], ads=["ad_tall"], passage=0)
B("KLYPaupahan02", 1, 2, 5, "p_cream", [("shop_laba", "sign_laba")], top="penthouse", balcony=[2, 4], ads=["ad_load"])
B("KLYVulca01", 1, 2, 3, "p_blue", [("shop_vulca", "sign_vulca")], top="iron", ads=["ad_cash"])
B("KLYDuloL01", 1, 2, 4, "p_yellow", [("shop_nena", "sign_nena")], top="penthouse", lean=(1.8, 0), ads=["ad_cash", "ad_wide1"])
B("KLYDuloR01", 1, 2, 3, "p_mint", [("shut_green", "ad_wide4")], top="deck", lean=(0, 1.8), ads=["ad_load", "ad_wide2"])
B("KLYPautang01", 2, 2, 3, "p_white", [("shop_utang", "sign_utang"), ("shop_utangnaman", "sign_utangnaman")], top="iron", band="green", ads=["ad_wide1", "ad_cash"])
B("KLYKanto01", 1, 2, 4, "p_cream", [("shop_katim", "sign_katim")], top="penthouse", balcony=[2, 3], ads=["ad_load"])
B("KLYDisko01", 3, 2, 3, "p_white", [("shut_blue", None), ("shop_club2", None), ("shut_grey", None)], top="iron", club=True, neon=("neon_hatinggabi", 15.5, "red"))
B("KLYDisko02", 2, 2, 3, "p_night", [("shop_club1", None), ("shop_club3", None)], top="deck", club=True, neon=("neon_bahala", 14.2, "amber"))
B("KLYKTV02", 2, 2, 3, "p_brick", [("shop_club3", None), ("shut_green", None)], top="penthouse", club=True, neon=("neon_huli", 13.4, "green"))
B("KLYKTV03", 1, 2, 4, "p_cream", [("shop_club4", None)], top="iron", neon=("neon_obeer", 7.2, "amber"))
B("KLYMasahe01", 1, 2, 3, "p_mint", [("shop_spa", "sign_masahe")], top="deck", balcony=[2], ads=["ad_load"])
BRAND = {"sign_masahe"} | {"sign_" + n for n in ("nena", "ratsilog", "meowsilog", "sisig", "katim", "bacon", "laba", "utang", "utangnaman", "adobo", "fastfood", "convenience")}
BIG = {k: {"shop_fastfood": 6.4, "shop_convenience": 6.6}.get(k, 5.9) for k in A if k.startswith("shop_")}   # photo fronts: about this wide
for _n, _s in P.items():   # no two in line: setback from the street, how far the back stops short of the lot, floor height, how crooked it stands
    _r = random.Random("organic" + _n); _s["set"] = round(_r.choice([0, .15, .35, .6, .9, 1.2]) + _r.uniform(0, .15), 2); _s["short"] = round(_r.uniform(1.5, 3.0), 2) if "passage" not in _s else round(_r.uniform(1.3, 2.2), 2)
    _s["tall"] = _r.uniform(.95, 1.07); _s["skew"] = _r.choice([-1, 1]) * _r.uniform(.12, .32); _s["bow"] = _r.uniform(-.12, .12); _s["bay"] = _r.random()


def organic(name, p):
    """Nothing in these streets is square: the front runs at a slight angle, bows a little, floors differ in height. The same for every LOD
    and for the mounts, so nothing comes apart. The sides stay on the lot line, wall to wall with any neighbour; the pavement stays put."""
    s = P[name]; x, y, z = p; W, D = s["w"] * CELL, s["d"] * CELL
    if z <= .061 and abs(y) > D / 2 - .01: return p
    t = max(-1, min(1, 2 * x / W)); f = .5 - y / D   # 1 at the front, 0 at the back
    y += (s["skew"] * t + s["bow"] * (1 - t * t)) * (f * 1.0 - (1 - f) * .7) + .03 * math.sin(z * .9 + s["seed"]) * (z > 4)
    return (x, max(-D / 2 - 1.2, y), z * (s["tall"] if z > 0 else 1) + (.05 * math.sin(x * .45 + s["seed"]) if z > 5 else 0))


WIN = ["win1", "win3", "win5", "win6", "win7", "wslide", "wsteel", "wgrill", "wslide", "wsteel"]


class Mesh:
    def __init__(self): self.v, self.f, self.uv = [], [], []
    def quad(self, a, b, c, d, uv): i = len(self.v); self.v += [a, b, c, d]; self.f.append((i, i + 1, i + 2, i + 3)); self.uv += uv   # counter-clockwise from outside
    def tri(self, a, b, c, uv): i = len(self.v); self.v += [a, b, c]; self.f.append((i, i + 1, i + 2)); self.uv += uv
    @property
    def tris(self): return sum(len(f) - 2 for f in self.f)


def rect(name, w=None, h=None, r=None):
    a = A[name]; u0, v0, u1, v1 = a["u0"], a["v0"], a["u1"], a["v1"]
    if w is not None:
        fw, fh = min(1, w / a["w"]), min(1, h / a["h"]); r = r or random.Random(1); u0 += r.random() * (1 - fw) * (a["u1"] - a["u0"]); v0 += r.random() * (1 - fh) * (a["v1"] - a["v0"]); u1, v1 = u0 + fw * (a["u1"] - a["u0"]), v0 + fh * (a["v1"] - a["v0"])
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


class Side:
    def __init__(self, a, b): self.o = a; self.len = math.dist(a, b); self.u = ((b[0] - a[0]) / self.len, (b[1] - a[1]) / self.len); self.n = (self.u[1], -self.u[0])
    def at(self, x, z, out=0.): return (self.o[0] + self.u[0] * x + self.n[0] * out, self.o[1] + self.u[1] * x + self.n[1] * out, z)
    def panel(self, m, x0, x1, z0, z1, uv, out=0., lean=0.): m.quad(self.at(x0, z0, out), self.at(x1, z0, out), self.at(x1, z1, out + lean), self.at(x0, z1, out + lean), uv)
    def box(self, m, x0, x1, z0, z1, depth, front, trim, under=False):
        self.panel(m, x0, x1, z0, z1, front, depth); a = self.at
        m.quad(a(x0, z0), a(x0, z0, depth), a(x0, z1, depth), a(x0, z1), trim); m.quad(a(x1, z0, depth), a(x1, z0), a(x1, z1), a(x1, z1, depth), trim); m.quad(a(x0, z1, depth), a(x1, z1, depth), a(x1, z1), a(x0, z1), trim)
        if under: m.quad(a(x0, z0), a(x1, z0), a(x1, z0, depth), a(x0, z0, depth), trim)


def block(m, x0, x1, y0, y1, z0, z1, uv, top=None, faces="frbl"):
    c = {"f": ((x0, y0), (x1, y0)), "r": ((x1, y0), (x1, y1)), "b": ((x1, y1), (x0, y1)), "l": ((x0, y1), (x0, y0))}
    for f in faces: s = Side(*c[f]); s.panel(m, 0, s.len, z0, z1, uv)
    if top: m.quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), top)


def both_sides(m, a, b, c, d, uv, gap=.012):
    """A thin sheet seen from both sides, with a hair of thickness so the two never fight."""
    u, v = [b[i] - a[i] for i in range(3)], [d[i] - a[i] for i in range(3)]; n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); k = gap / (math.sqrt(sum(q * q for q in n)) or 1); w = lambda p: tuple(p[i] - n[i] * k for i in range(3))
    m.quad(a, b, c, d, uv); m.quad(w(b), w(a), w(d), w(c), [uv[1], uv[0], uv[3], uv[2]])


def washing(m, at, x0, x1, z, r, both=False):
    """A line of washing, every piece its own: at(x, z) gives the point, x along the line. Pieces are cut from quads, no picture."""
    tops, plain = ["c_white", "c_navy", "c_red", "c_lime", "c_black", "c_pink", "c_stripe", "c_check", "c_plaid", "c_flower"], ["c_navy", "c_denim", "c_black", "c_khaki", "c_denim"]
    x = x0 + r.uniform(0, .25); sag = lambda q: z - .1 * math.sin(math.pi * (q - x0) / max(.1, x1 - x0))
    def piece(p, uv):
        q = [at(u, v) for u, v in p]; both_sides(m, *q, uv) if both else m.quad(*q, uv)
    a, b = at(x0, z), at(x1, z); m.quad(a, b, (b[0], b[1], b[2] + .025), (a[0], a[1], a[2] + .025), rect("wire"))
    while True:
        kind = r.choice(["shirt", "shirt", "sando", "jersey", "pants", "shorts", "towel", "duster", "uniform", "blanket", "brief"]); w = {"shirt": .5, "sando": .36, "jersey": .44, "pants": .38, "shorts": .4, "towel": r.uniform(.4, .65), "duster": .55, "uniform": .48, "blanket": r.uniform(1.0, 1.5), "brief": .26}[kind] * r.uniform(.8, 1.08)
        if x + w > x1 - .05: break
        t = sag(x + w / 2); c = x + w / 2; L = lambda l: t - l * r.uniform(.88, 1.1)
        if kind in ("shirt", "uniform"):
            uv = rect("c_white" if kind == "uniform" else r.choice(tops)); h = L(.66); piece([(c - w * .32, h), (c + w * .32, h), (c + w * .3, t), (c - w * .3, t)], uv); piece([(x, t - .24), (c - w * .3, t - .3), (c - w * .3, t), (x + w * .06, t - .06)], uv); piece([(c + w * .3, t - .3), (x + w, t - .24), (x + w * .94, t - .06), (c + w * .3, t)], uv)
        elif kind in ("sando", "jersey"): h = L(.68); piece([(x, h), (x + w, h), (x + w * .8, t), (x + w * .2, t)], rect("c_white" if kind == "sando" else r.choice(["c_jersey", "c_jersey2"])))
        elif kind in ("pants", "shorts"):
            uv = rect(r.choice(plain)); h = L(.95 if kind == "pants" else .45); piece([(x, h), (c - .02, h), (c, t), (x + .03, t)], uv); piece([(c + .02, h), (x + w, h), (x + w - .03, t), (c, t)], uv)
        elif kind == "duster": h = L(.98); piece([(x, h), (x + w, h), (c + w * .24, t), (c - w * .24, t)], rect(r.choice(["c_duster", "c_flower"])))
        elif kind == "brief": piece([(c - .04, t - .2), (c + .04, t - .2), (x + w, t), (x, t)], rect(r.choice(["c_white", "c_red", "c_navy"])))
        else: h = L(.75 if kind == "towel" else .9); piece([(x, h), (x + w, h + r.uniform(-.05, .05)), (x + w, t), (x, t)], rect(r.choice(["c_stripe", "c_check", "c_plaid", "c_pink", "c_lime", "c_duster"])))
        x += w + r.choice([.03, .06, .12, .4])


def flat(m, x0, x1, y0, y1, z, mat, r, up=True):
    """A floor, in pieces no larger than the texture."""
    nx, ny = max(1, round((x1 - x0) / 5)), max(1, round((y1 - y0) / 5))
    for i in range(nx):
        for j in range(ny):
            a, b, c, d = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx, y0 + (y1 - y0) * j / ny, y0 + (y1 - y0) * (j + 1) / ny; q = [(a, c, z), (b, c, z), (b, d, z), (a, d, z)]; m.quad(*(q if up else q[::-1]), rect(mat, b - a, d - c, r))


def cylinder(m, x, y, radius, z0, z1, uv, n=6):
    p = [(x + radius * math.cos(2 * math.pi * k / n), y + radius * math.sin(2 * math.pi * k / n)) for k in range(n)]
    for k in range(n): a, b = p[k], p[(k + 1) % n]; m.quad((*a, z0), (*b, z0), (*b, z1), (*a, z1), uv)
    for k in range(1, n - 1): m.tri((*p[0], z1), (*p[k], z1), (*p[k + 1], z1), uv[:3])


def evening(m, seed, share=.42):
    """Somebody is home behind some of the windows: those use the picture that glows, faintly, after dark."""
    lit = {tuple(rect(k)): rect(k + "_lit") for k in WIN}; i = 0
    for f in m.f:
        if len(f) == 4 and (uv := lit.get(tuple(m.uv[i:i + 4]))):
            c = [sum(m.v[k][q] for k in f) / 4 for q in range(3)]
            if random.Random(f"{seed}:{round(c[0] / 1.5)}:{round(c[2] / 1.5)}:{c[1] > 0}").random() < share: m.uv[i:i + 4] = uv
        i += len(f)


def building(name, lod, mounts=None):
    s = P[name]; m = Mesh(); rnd = lambda tag: random.Random(f"{s['seed']}:{tag}"); paint = s["paint"]; W, D = s["w"] * CELL, s["d"] * CELL; ll, lr = s.get("lean", (0, 0)); mount = (lambda kind, x, y, z, turn=0: mounts.append(dict(kind=kind, x=round(x, 2), y=round(y, 2), z=round(z, 2), turn=turn))) if mounts is not None else (lambda *a, **k: None)
    x0, x1, yf, yb = -W / 2 + .02 - ll, W / 2 - .02 + lr, -D / 2 + .15 + s["set"], D / 2 - .15 - s["short"]; over = 1.0; yg = yf + over; top = GROUND + FLOOR * (s["floors"] - 1); full = x1 - x0; two = lambda a, b, c, d, uv: both_sides(m, a, b, c, d, uv)
    # ── ground ──
    r = rnd("ground")
    if lod < 2: flat(m, x0, x1, -D / 2, D / 2, .06, "concrete", r); [Side(a, b).panel(m, 0, W, -.6, .06, rect("concrete", 3, .6, r)) for a, b in (((-W / 2, -D / 2), (W / 2, -D / 2)), ((W / 2, D / 2), (-W / 2, D / 2)))]
    spans, gap = [(x0, x1)], None
    if "passage" in s: g = x0 + .25 + s["passage"] * (full - .5 - 1.8); gap = (g, g + 1.8); spans = [q for q in ((x0, gap[0]), (gap[1], x1)) if q[1] - q[0] > .6]
    wide = [q for q in spans]; tot = sum(b - a for a, b in wide); shops = list(s["shops"]); bays = []
    if len(wide) == 1: a, b = wide[0]; bays = [(a + (b - a) * k / len(shops), a + (b - a) * (k + 1) / len(shops), sh) for k, sh in enumerate(shops)]
    else:
        n0 = min(len(shops) - 1, max(1, round(len(shops) * (wide[0][1] - wide[0][0]) / tot)))
        for (a, b), some in ((wide[0], shops[:n0]), (wide[1], shops[n0:])): bays += [(a + (b - a) * k / len(some), a + (b - a) * (k + 1) / len(some), sh) for k, sh in enumerate(some)]
    front = Side((x0, yg), (x1, yg))
    for k, (a, b, (shop, sign)) in enumerate(bays):
        r = rnd(f"bay{k}"); w = b - a; door = lod < 2 and k == len(bays) - 1 and w > 5.2; tile = r.choice(["t_white", "t_green", "t_maroon", paint, paint]); fx = a - x0; sw = w - .5 - (1.3 if door else 0)
        big = shop in BIG
        if big: door = False; sw = w - .5
        front.panel(m, fx, fx + w, -.4, GROUND, rect("p_white" if "fascia" in s else tile, w, GROUND, r)); n = 1 if shop.startswith("shop") or shop.startswith("sari") else max(1, round(sw / 3.8))
        if big:   # real frames, a middle pillar with the menu, everything lit from inside
            n = max(1, int(sw / BIG[shop])); pil = 1.3 if n > 1 else 0; pw = min(BIG[shop] * 1.08, (sw - pil * (n - 1)) / n); e0 = fx + (w - pw * n - pil * (n - 1)) / 2; hh = 3.3; tr = rect("steel")
            for q in range(n):
                e = e0 + q * (pw + pil); uv = rect(shop); uv = [uv[1], uv[0], uv[3], uv[2]] if q % 2 or (k and bays[k - 1][2][0] == shop) else uv; front.panel(m, e, e + pw, .1, hh, uv, .03)
                if lod < 2:
                    front.box(m, e - .1, e + pw + .1, hh - .04, hh + .12, .28, tr, tr, True); front.box(m, e - .12, e, .06, hh, .22, tr, tr); front.box(m, e + pw, e + pw + .12, .06, hh, .22, tr, tr); front.box(m, e, e + pw, .06, .14, .1, tr, tr)
                if q and lod < 2: front.box(m, e - pil + .12, e - .12, .06, hh + .12, .2, rect(s.get("fascia", "p_white")), rect(s.get("fascia", "p_white"))); front.panel(m, e - pil / 2 - .5, e - pil / 2 + .5, 1.0, 2.4, rect("poster_manok"), .24)
            if shop == "shop_convenience" and lod < 2:   # ice for sale, gas tanks in a row
                X, Y = a + .45, yg - .75; block(m, X, X + 1.0, Y, Y + .7, .06, 1.25, rect("trim"), rect("trim")); Side((X, Y), (X + 1, Y)).panel(m, .2, .8, .45, 1.05, rect("label_ice"), .01)
                if lod == 0:
                    for q in range(3): cylinder(m, b - 1.35 + .38 * q, yg - .35, .16, .06, .72, rect("tank"))
        for q in range(0 if big else n): e = fx + .25 + sw * q / n; front.panel(m, e + .05, e + sw / n - .05, .08, 3.0, rect(shop), .05)
        if door: front.panel(m, fx + w - 1.35, fx + w - .35, .08, 2.3, rect("door4"), .05)
        if sign:
            h = .95; sx0, sx1 = a - x0 + .2, b - x0 - .2
            if sign.startswith("ad_"): h = 1.15; sx1 = min(sx1, sx0 + h * A[sign]["w"] / A[sign]["h"] * 1.35)
            else: want = h * A[sign]["w"] / A[sign]["h"] * 1.3; mid = (sx0 + sx1) / 2; sx0, sx1 = max(sx0, mid - want / 2), min(sx1, mid + want / 2)
            if sign in BRAND: mid = (a + b) / 2 - x0; w2 = min(b - a - .3, 6.9); sx0, sx1, h = mid - w2 / 2, mid + w2 / 2, w2 / 5.5   # never stretched
            up = Side((x0, yf), (x1, yf)); trim = rect("dark")
            if big and s.get("fascia"): up.box(m, 0, full, GROUND - .42, GROUND - .1 + h, .14, rect(s["fascia"]), rect(s["fascia"]), True) if lod < 2 else up.panel(m, 0, full, GROUND - .42, GROUND - .1 + h, rect(s["fascia"]), .06)
            if lod < 2: up.box(m, sx0, sx1, GROUND - .3, GROUND - .3 + h, .42 if big else .18, rect(sign), rect(s.get("fascia", "navy")) if "blade" in s and sign != "sign_adobo" else trim, True)
            else: up.panel(m, sx0, sx1, GROUND - .3, GROUND - .3 + h, rect(sign), .12)
        night = not shop.startswith("shut")   # closed shops stay dark
        if night:
            mount("light_shop", (a + b) / 2, yf - .5, 3.4); sign and mount("light_facade", (a + b) / 2, yf - 1.1, GROUND + 1.6)
            if lod == 0 and sign:   # lamps on arms over the sign
                p = Side((x0, yf), (x1, yf)); zl = GROUND + (1.05 if sign in BRAND else .85)
                for e in ((a + b) / 2 - x0 - w * .22, (a + b) / 2 - x0 + w * .22): p.box(m, e - .02, e + .02, zl, zl + .04, .8, rect("steel"), rect("steel")); m.quad(p.at(e - .16, zl - .03, .85), p.at(e + .16, zl - .03, .85), p.at(e + .16, zl + .08, .62), p.at(e - .16, zl + .08, .62), rect("steel")); m.quad(p.at(e - .16, zl + .06, .62), p.at(e + .16, zl + .06, .62), p.at(e + .16, zl - .05, .85), p.at(e - .16, zl - .05, .85), rect("lamp"))
        if night and lod < 2:
            u, v = a + .3, b - .3; m.quad((u, yf + .1, GROUND - .02), (u, yg - .05, GROUND - .02), (v, yg - .05, GROUND - .02), (v, yf + .1, GROUND - .02), rect("soffit")); m.quad((u, yf + .3, .07), (v, yf + .3, .07), (v, yg - .03, .07), (u, yg - .03, .07), [rect("pave")[k] for k in (0, 1, 2, 3)])
            for q in range(max(1, round(w / 4))): c = a + w * (q + .5) / max(1, round(w / 4)); block(m, c - .6, c + .6, yf + .5, yf + .58, GROUND - .12, GROUND - .03, rect("lamp"), faces="frbl"); m.quad((c - .6, yf + .5, GROUND - .12), (c - .6, yf + .58, GROUND - .12), (c + .6, yf + .58, GROUND - .12), (c + .6, yf + .5, GROUND - .12), rect("lamp"))
        if lod == 0 and "fascia" not in s and "blade" not in s and r.random() < .3:   # awning over the pavement
            mat = r.choice(["iron_grey", "iron_red", "iron_green", "blue", "orange"]); p = Side((x0, yf), (x1, yf)); q = p.at(fx + .2, 2.75, .9), p.at(fx + w - .2, 2.75, .9), p.at(fx + w - .2, 3.35), p.at(fx + .2, 3.35); m.quad(*q, rect(mat, w, 1, r)); m.quad(*[(v[0], v[1], v[2] - .04) for v in (q[1], q[0], q[3], q[2])], rect(mat, w, 1, r))
    if lod < 2:
        for cx in sorted({round(v, 3) for a, b, _ in bays for v in (a, b)}):   # posts of the arcade
            c0 = min(max(cx - .17, x0), x1 - .34)
            block(m, c0, c0 + .34, yf + .02, yf + .36, -.4, GROUND, rect(paint, .34, 3, rnd("post")))
    flat(m, x0, x1, yf, yg, GROUND, "p_grey", rnd("soffit"), False)
    # ── upper walls ──
    r = rnd("sides"); rough = ["block", "concrete", "p_grey", "concrete"]
    for f, (a, b) in {"r": ((x1, yf), (x1, yb)), "l": ((x0, yb), (x0, yf))}.items():
        sd = Side(a, b); low = sd.len if f == "l" else 0; mat = r.choice(rough); n = max(1, round(sd.len / 4)) if lod == 0 else 2 if lod == 1 else 1
        for z in range(s["floors"]):
            z0, z1 = (0 if z == 0 else GROUND + FLOOR * (z - 1)), GROUND + FLOOR * z
            c, d = (over, sd.len) if f == "r" else (0, sd.len - over)
            if z: c, d = 0, sd.len
            for q in range(n): e, g = c + (d - c) * q / n, c + (d - c) * (q + 1) / n; sd.panel(m, e, g, z0 - (.4 if z == 0 else 0), z1, rect(mat if lod == 2 or r.random() < .75 else r.choice(rough), g - e, z1 - z0, r))
        lean = ll if f == "l" else lr
        if lean and lod < 2:   # the side an alley runs along: doors, windows, wiring, a wall ad
            t = rnd("alley" + f); k = 0
            for z in range(s["floors"]):
                for q in range(3):
                    e = 1.6 + q * 4.6 + t.uniform(-.4, .4); wn = t.choice(WIN[:5]); zz = (GROUND + FLOOR * (z - 1) if z else 0) + 1.0
                    if z == 0 and q == 1: continue   # the scrawl goes here
                    if z == 0: sd.panel(m, e, e + 1.0, .08, 2.2, rect(t.choice(["door1", "door3"])), .04)
                    else:
                        sd.panel(m, e, e + A[wn]["w"], zz, zz + A[wn]["h"], rect(wn), .04)
                        if lod == 0 and z and t.random() < .6: mount("aircon", *sd.at(e + .6, zz - .6, .1)[:2], zz - .6, 90 if f == "r" else -90)
            big = s["ads"][-1]; h = 2.2; sd.panel(m, 5.4, 5.4 + h * A[big]["w"] / A[big]["h"], GROUND + .5, GROUND + .5 + h, rect(big), .07)
    if gap and lod < 2:   # the walk-through, front to back
        g0, g1 = gap
        for a, b in (((g0, yg), (g0, yb)), ((g1, yb), (g1, yg))): sd = Side(a, b); n = 3 if lod == 0 else 1; [sd.panel(m, sd.len * q / n, sd.len * (q + 1) / n, 0, 3.0, rect("concrete" if q % 2 else "block", sd.len / n, 3, r)) for q in range(n)]
        flat(m, g0, g1, yg, yb, 3.0, "p_grey", r, False); front.panel(m, g0 - x0, g1 - x0, 3.0, GROUND, rect(paint, 1.8, .9, r))
        two((g0 + .1, yf - .1, 2.45), (g1 - .1, yf - .1, 2.45), (g1 - .1, yf - .1, 2.95), (g0 + .1, yf - .1, 2.95), rect("yellow")) if lod == 0 else None
        block(m, (g0 + g1) / 2 - .5, (g0 + g1) / 2 + .5, 0, .08, 2.9, 2.97, rect("lamp")); m.quad(((g0 + g1) / 2 - .5, 0, 2.9), ((g0 + g1) / 2 - .5, .08, 2.9), ((g0 + g1) / 2 + .5, .08, 2.9), ((g0 + g1) / 2 + .5, 0, 2.9), rect("lamp")); mount("light_alley", (g0 + g1) / 2, 0, 2.6)
    elif gap: front.panel(m, gap[0] - x0, gap[1] - x0, 0, GROUND, rect("dark"))
    back = Side((x1, yb), (x0, yb)); a = back.at; r = rnd("back"); t = rnd("rear"); kt = s["top"]; room = D / 2 - .12 - yb
    ban = (x1 - gap[1], x1 - gap[0]) if gap else (-9, -9); nb = max(2, round(full / 4)); bw = full / nb; cuts = [bw * q for q in range(nb + 1)]; hx = x0 + .3 if rnd("hx").random() < .5 else x1 - 3.1
    meets = lambda q, lo, hi: cuts[q] < hi and cuts[q + 1] > lo; hall = lambda q: gap and meets(q, ban[0] - .1, ban[1] + .1)
    # an airwell: a shaft cut into the back, open to the sky, the only light the middle rooms get
    well = None
    if lod < 2 and kt != "warehouse":
        ok = [q for q in range(nb) if not hall(q) and not (kt == "deck" and meets(q, x1 - hx - 2.9, x1 - hx + .1)) and not (kt == "penthouse" and full > 9 and q)]
        if ok: q = t.choice(ok); nw = min(2.5, bw - 1.2); n0 = cuts[q] + (bw - nw) / 2; well = (q, n0, n0 + nw, t.uniform(2.8, 4.0))
    wx = (x1 - well[2], x1 - well[1], yb - well[3]) if well else None   # in the world: left, right, how far in
    free = [q for q in range(nb) if not hall(q) and not (well and well[0] == q)]
    off = [0. if q not in free else min(room - .3, t.choice([0, 0, .3, .5, .75])) for q in range(nb)] if lod < 2 else [0.] * nb   # rooms pushed out, floor two and up
    porch = set(t.sample(free, min(len(free), 1 if nb < 4 else t.choice([1, 2])))) if lod < 2 else set(); vz = {q: (1, s["floors"] - (1 if s["floors"] > 3 and t.random() < .5 else 0)) for q in porch}
    for q in porch: off[q] = 0.
    dv = min(1.5, room + .25)
    tj = rnd("jovi"); spots = [e for e in (.3, full - 4.9) if full > 5.1 and not (gap and e < ban[1] + .1 and e + 4.6 > ban[0] - .1) and not (well and e < well[2] + .05 and e + 4.6 > well[1] - .05)]; jovi = tj.choice(spots) if lod < 2 and spots and tj.random() < .75 else None
    for z in range(s["floors"]):   # raw, patched, doors to the alley
        z0, z1 = (0 if z == 0 else GROUND + FLOOR * (z - 1)), GROUND + FLOOR * z
        if lod == 2: back.panel(m, 0, full, z0 - (.4 if z == 0 else 0), z1, rect("concrete", full, z1 - z0, r)); continue
        for q in range(nb):
            o = off[q] if z else 0.; mat = r.choice(rough + ["block", "iron_rust", paint]); segs = [(cuts[q], cuts[q + 1], z0)]
            if z == 0 and gap and meets(q, *ban): segs = [(u, v, 0) for u, v in ((cuts[q], max(cuts[q], ban[0])), (min(cuts[q + 1], ban[1]), cuts[q + 1])) if v - u > .02] + [(max(cuts[q], ban[0]), min(cuts[q + 1], ban[1]), 3.0)]
            if well and well[0] == q: segs = [(cuts[q], well[1], z0), (well[2], cuts[q + 1], z0)]
            for u, v, zz in segs: back.panel(m, u, v, zz - (.4 if zz == 0 else 0), z1, rect(mat, v - u, z1 - zz, r), o)
            if hall(q) and z == 0 or well and well[0] == q: continue
            if z == 0 and jovi is not None and meets(q, jovi, jovi + 4.6): continue
            e = cuts[q] + r.uniform(.4, max(.5, bw - 2.7)); wn = r.choice(WIN[:5] + ["wgrill"]); roll = r.random(); open_ = q in porch and vz[q][0] <= z < vz[q][1]
            if z == 0 and roll < .6 or open_:
                back.panel(m, e, e + .95, z0 + .08, z0 + 2.2, rect(r.choice(["door1", "door3", "door4"])), o + .04)
                if open_ and bw > 3.2: back.panel(m, e + 1.2, e + 1.2 + A[wn]["w"] * .8, z0 + 1, z0 + 1 + A[wn]["h"] * .8, rect(wn), o + .04)
            else: back.panel(m, e, e + A[wn]["w"], z0 + 1.0, z0 + 1.0 + A[wn]["h"], rect(wn), o + .04)
            if lod == 0 and z and not open_:
                if roll > .62: washing(m, lambda u, v, k=o + .4: back.at(u, v, k), cuts[q] + .2, cuts[q + 1] - .2, z0 + 1.15, rnd(f"wash{z}{q}"))
                elif roll > .3: mount("aircon", *back.at(e + .5, 0, o + .1)[:2], z0 + .3, 180)
    if lod < 2:
        for k in range(nb + 1):   # sides of the pushed-out rooms
            p, q = (off[k - 1] if k else 0.), (off[k] if k < nb else 0.); lo, hi = min(p, q), max(p, q)
            if hi - lo < .02: continue
            uv = rect("concrete", hi - lo, 3, r); e = cuts[k]; m.quad(*((a(e, GROUND, lo), a(e, GROUND, hi), a(e, top, hi), a(e, top, lo)) if q > p else (a(e, GROUND, hi), a(e, GROUND, lo), a(e, top, lo), a(e, top, hi))), uv)
        for q in range(nb):
            if off[q] > .02: u, v, o = cuts[q], cuts[q + 1], off[q]; m.quad(a(u, GROUND), a(v, GROUND), a(v, GROUND, o), a(u, GROUND, o), rect("dark")); m.quad(a(u, top, o), a(v, top, o), a(v, top + .3), a(u, top + .3), rect(r.choice(["iron_grey", "iron_rust", "iron_red"]), bw, o, r))
        if well:   # the walls of the shaft, a window for every room, pipes
            for k, (p, q) in enumerate((((wx[1], yb), (wx[1], wx[2])), ((wx[1], wx[2]), (wx[0], wx[2])), ((wx[0], wx[2]), (wx[0], yb)))):
                sd = Side(p, q); t2 = rnd(f"well{k}"); m1 = t2.choice(["concrete", "p_grey", "block"])
                for z in range(s["floors"]):
                    z0, z1 = (0 if z == 0 else GROUND + FLOOR * (z - 1)), GROUND + FLOOR * z; sd.panel(m, 0, sd.len, z0, z1, rect(m1, sd.len, z1 - z0, t2)); wn = t2.choice(WIN[:5]); w2 = min(A[wn]["w"], sd.len - .4) * .85; e = (sd.len - w2) * t2.uniform(.2, .8)
                    if k == 1 and z == 0: sd.panel(m, .3, 1.2, .08, 2.1, rect("door1"), .03)
                    elif k == 1 or t2.random() < .7: sd.panel(m, e, e + w2, z0 + 1.1, z0 + 1.1 + A[wn]["h"] * .85, rect(wn), .03)
                    if lod == 0 and k != 1 and z and t2.random() < .5: mount("aircon", *sd.at(e + .4, 0, .1)[:2], z0 + .4, 90 if k else -90)
                if lod == 0 and k == 1:
                    for e in (sd.len - .3, sd.len - .5): sd.box(m, e, e + .1, .05, top + .4, .1, rect("trim"), rect("trim"))
                if lod == 0 and k == 0 and well[3] > 3: z = GROUND + FLOOR * (s["floors"] - 1) - 1.1; washing(m, lambda u, v: (wx[0] + u, yb - .9, v), .1, wx[1] - wx[0] - .1, z, t2, True)
        for q in porch:   # verandas, one over the other, on posts that go down to the alley
            u, v = cuts[q] + .12, cuts[q + 1] - .12; v0, v1 = vz[q]; ztop = GROUND + FLOOR * (v1 - 1); t2 = rnd(f"porch{q}"); solid = t2.random() < .45; rail = t2.choice([paint, "p_white", "block"]) if solid else "wgrill"; dp = dv * t2.uniform(.8, 1)
            for z in range(v0, v1):
                z0 = GROUND + FLOOR * (z - 1); back.box(m, u, v, z0 - .14, z0 + .02, dp, rect("concrete", v - u, .16, t2), rect("concrete", 1.5, 1.2, t2), True); g0, g1 = z0 + .02, z0 + .95; uv = rect(rail, v - u, .9, t2) if solid else rect(rail)
                two(a(u, g0, dp - .04), a(v, g0, dp - .04), a(v, g1, dp - .04), a(u, g1, dp - .04), uv); side = rect(rail, dp, .9, t2)
                two(a(u + .02, g0), a(u + .02, g0, dp - .04), a(u + .02, g1, dp - .04), a(u + .02, g1), side); two(a(v - .02, g0, dp - .04), a(v - .02, g0), a(v - .02, g1), a(v - .02, g1, dp - .04), side)
                if lod == 0:
                    if t2.random() < .6: back.box(m, (u + v) / 2 - .09, (u + v) / 2 + .09, z0 + 2.45, z0 + 2.6, .14, rect("lamp"), rect("lamp"), True)
                    if t2.random() < .75: washing(m, lambda x, h: back.at(x, h, dp - .15), u + .1, v - .1, z0 + 2.15, rnd(f"line{z}{q}"), True)
                    if t2.random() < .4: back.panel(m, u + .2, min(v - .2, u + 2.4), g1, g1 + .7, rect("plants"), dp - .02)
            for e in (u, v - .14): block(m, *(sorted((a(e, 0)[0], a(e + .14, 0)[0]))), yb + dp - .2, yb + dp - .06, -.3, ztop, rect("trim"))
            m.quad(a(u - .15, ztop - .35, dp + .2), a(v + .15, ztop - .35, dp + .2), a(v + .15, ztop), a(u - .15, ztop), rect(t2.choice(["iron_grey", "iron_rust", "iron_red", "iron_green"]), v - u, dp, t2)); m.quad(a(v + .15, ztop - .4, dp + .2), a(u - .15, ztop - .4, dp + .2), a(u - .15, ztop - .05), a(v + .15, ztop - .05), rect("dark")) if lod == 0 else None
        for q in free:   # lean-to kitchens, extra rooms
            if q in porch or t.random() < .3 or (jovi is not None and meets(q, jovi, jovi + 4.6)): continue
            e, g = cuts[q] + t.uniform(.05, .5), cuts[q + 1] - t.uniform(.05, .8); dep = room * t.uniform(.65, 1.0); h = t.choice([2.5, 2.7, 3.3, 5.6]); mat = t.choice(rough + ["iron_rust", "iron_green", "p_mint", "block"])
            if off[q] and h > GROUND: h = 3.3
            for z0, z1 in ([(-.4, h)] if h < 4 else [(-.4, 2.7), (2.7, h)]):
                mm = mat if z0 < 0 else t.choice(["iron_rust", "iron_grey", "p_grey", "block"]); back.panel(m, e, g, z0, z1, rect(mm, g - e, z1 - max(z0, 0), t), dep); w2 = rect(mm, dep, z1 - max(z0, 0), t)
                m.quad(a(e, z0), a(e, z0, dep), a(e, z1, dep), a(e, z1), w2); m.quad(a(g, z0, dep), a(g, z0), a(g, z1), a(g, z1, dep), w2); wn = t.choice(WIN[:5]); c = e + (g - e) * t.uniform(.1, .35)
                if z0 < 0: back.panel(m, c, c + .95, .08, 2.15, rect(t.choice(["door1", "door3"])), dep + .04)
                elif c + A[wn]["w"] < g: back.panel(m, c, c + A[wn]["w"], z0 + .9, z0 + .9 + A[wn]["h"], rect(wn), dep + .04)
            m.quad(a(e - .1, h - .02, dep + .1), a(g + .1, h - .02, dep + .1), a(g + .1, h + .35), a(e - .1, h + .35), rect(t.choice(["iron_grey", "iron_rust", "iron_red"]), g - e, dep, t)); tr = rect("iron_rust", dep, .35, t); m.tri(a(e, h), a(e, h, dep), a(e, h + .33), tr[:3]); m.tri(a(g, h, dep), a(g, h), a(g, h + .33), tr[:3])
    if lod == 0:   # one bare bulb over a door to the alley
        q = next((q for q in free if q not in porch), free[0] if free else 0); e = cuts[q] + bw * .5; back.box(m, e - .1, e + .1, 2.75, 2.9, .2, rect("lamp"), rect("lamp"), True); mount("light_alley", *back.at(e, 0, .9)[:2], 2.7)
    if s["floors"] > 3 and full > 7: k = next((q for q in free if q not in porch), 0); mount("fire_escape", x1 - (cuts[k] + cuts[k + 1]) / 2, yb + off[k], GROUND, 180)
    if kt in ("iron", "warehouse"): mount("water_tank", x1 - ((well[1] + well[2]) / 2 if well else bw / 2), yb - (1.4 if well else -1.0), .1)
    def tank(x, y, z):   # a stand for one of the game's own water tanks
        mount("water_tank", x, y, z + 1.15)
        if lod == 0:
            for i in (-.65, .65):
                for j in (-.65, .65): block(m, x + i - .06, x + i + .06, y + j - .06, y + j + .06, z, z + 1.05, rect("steel"))
        if lod < 2: block(m, x - .85, x + .85, y - .85, y + .85, z + 1.03, z + 1.15, rect("steel"), rect("concrete", 1.7, 1.7, rnd("tank")))
    fr = Side((x0, yf), (x1, yf)); r = rnd("front"); nb = max(2, round(full / 3.9)); bw = full / nb; style = r.choice(["ledge", "pier", "plain"]); picks = [r.choice(WIN) for _ in range(3)]
    b0, b1, zb0, zb1, out = 0, 0, 1, s["floors"], .55   # a run of bays that stands out from the front
    if lod < 2 and s["bay"] > .3 and not s.get("glass") and "neon" not in s:
        t = rnd("push"); c = max(1, round(nb * t.uniform(.4, .6))); b0 = t.choice([0, nb - c]); b1 = b0 + c; zb0 = 1 if s["floors"] < 4 else t.choice([1, 2]); zb1 = s["floors"] - (1 if s["floors"] > 3 and t.random() < .4 else 0); out = t.uniform(.4, .75)
        e, g, z0, z1 = bw * b0 + .02, bw * b1 - .02, GROUND + FLOOR * (zb0 - 1) + (1.05 if zb0 == 1 else 0), GROUND + FLOOR * (zb1 - 1); a = fr.at; sidew = rect(paint, out, 3, t)
        m.quad(a(e, z0), a(e, z0, out), a(e, z1, out), a(e, z1), sidew); m.quad(a(g, z0, out), a(g, z0), a(g, z1), a(g, z1, out), sidew); m.quad(a(e, z0), a(g, z0), a(g, z0, out), a(e, z0, out), rect("p_grey", g - e, out, t)); m.quad(a(e, z1, out), a(g, z1, out), a(g, z1 + .12), a(e, z1 + .12), rect("concrete", g - e, out, t))
    pushed = lambda z, q: out if b0 <= q < b1 and zb0 <= z < zb1 else 0.
    plain = fr
    tenants = rnd("tenants"); offices = tenants.sample(["ten_malabanan", "ten_tatay", "ten_notaryo", "ten_japan", "ten_caregiver", "ten_nursing"], tenants.choice([0, 1, 1, 2, 3] if full > 9 else [0, 0, 1, 1]))   # who rents upstairs
    doors = {}
    if lod < 2 and not s.get("club") and not s.get("glass"):
        cells = [(z, q) for z in range(1, s["floors"]) for q in range(nb) if z not in s.get("balcony", ()) and not ("neon" in s and z == 1)]; tenants.shuffle(cells); doors = dict(zip(cells, offices))
    for z in range(1, s["floors"]):
        z0, z1 = GROUND + FLOOR * (z - 1), GROUND + FLOOR * z; bal = z in s.get("balcony", ())
        for q in range(nb if lod < 2 else 1):
            e, g = (bw * q, bw * (q + 1)) if lod < 2 else (0, full); o = pushed(z, q); zl = z0 + 1.05 if o and z == 1 else z0
            fr.panel(m, e, g, zl, z1, rect(paint, g - e, z1 - zl, r), o)
            if zl > z0: fr.panel(m, e, g, z0, zl, rect(paint, g - e, zl - z0, r))
        for q in range(nb):
            if s.get("club") or ("neon" in s and z == 1): break   # no windows behind the neon
            o = pushed(z, q); fr = Side(plain.at(0, 0, o)[:2], plain.at(full, 0, o)[:2]) if o else plain; e = bw * q; roll, wn = r.random(), picks[(z + q) % 3] if r.random() < .75 else r.choice(WIN)
            if s.get("glass"): wn = "wslide"
            k = min(1.35 if s.get("glass") else 1.0, (bw - .5) / A[wn]["w"]); ww, wh = A[wn]["w"] * k, A[wn]["h"] * k; c = e + (bw - ww) / 2
            if bal and lod < 2 and roll < .8:
                fr.panel(m, e + .35, e + 1.45, z0 + .05, z0 + 2.2, rect("door4"), .04)
                if bw > 3.4: fr.panel(m, e + 1.75, e + 1.75 + min(ww, bw - 2.0), z0 + 1.0, z0 + 1.0 + wh * min(1, (bw - 2.0) / ww), rect(wn), .04)
                fr.box(m, e + .1, e + bw - .1, z0 - .08, z0 + .92, .85, rect(r.choice([paint, "p_white", "wgrill"]), bw - .2, 1, r), rect("trim"), True)
                if lod == 0 and r.random() < .5: (fr.panel(m, e + .3, e + min(2.6, bw - .3), z0 + .92, z0 + 1.6, rect("plants"), .8) if r.random() < .4 else washing(m, lambda u, v, k=fr: k.at(u, v, .7), e + .15, e + bw - .15, z0 + 2.2, rnd(f"front{z}{q}"), True))
            else:
                fr.panel(m, c, c + ww, z0 + 1.0, z0 + 1.0 + wh, rect(wn), .05)
                if (z, q) in doors: mid = c + ww / 2; fr.panel(m, mid - .8, mid + .8, z0 + 1.42, z0 + 1.95, rect(doors[z, q]), .1)
                if lod == 0 and roll < .3: fr.box(m, c - .15, c + ww + .15, z0 + 1.05 + wh, z0 + 1.2 + wh, .55, rect("trim"), rect("trim"), True)
                elif lod == 0 and roll < .6 and z > (2 if any(x.startswith("ad_wide") for x in s.get("ads", ())) else 1): mount("aircon", *fr.at(c + ww / 2, 0, .1)[:2], z0 + .35)
        fr = plain
        if lod < 2 and style == "ledge" and b1 == b0: fr.box(m, 0, full, z0 - .1, z0 + .12, .16, rect("trim"), rect("trim"), True)
    if lod < 2 and style == "pier" and b1 == b0:
        for q in range(nb + 1): e = min(max(bw * q - .15, 0), full - .3); fr.box(m, e, e + .3, GROUND + .7, top + .6, .14, rect("trim"), rect("trim"))
    if "band" in s: fr.box(m, 0, full, GROUND + 1.0, GROUND + 1.2, .2, rect(s["band"]), rect(s["band"]), True) if lod < 2 else None
    # ── boards ──
    for k, ad in enumerate(s.get("ads", ())):
        h = 1.5 if ad.startswith("ad_wide") else 1.1; w = h * A[ad]["w"] / A[ad]["h"]
        if ad.startswith("ad_wide"):
            if full > 9: e = full - w - .5 if s["seed"] % 2 else .5; fr.panel(m, e, e + w, GROUND + FLOOR - .75, GROUND + FLOOR - .75 + h, rect(ad), .22 + (out if b1 > b0 and e < bw * b1 and e + w > bw * b0 else 0))
        elif lod < 2: X = x0 + .35 if k % 2 else x1 - .35; z = GROUND + 1.1 + .2 * k; q = lambda x, y0, y1: m.quad((x, y0, z), (x, y1, z), (x, y1, z + h), (x, y0, z + h), rect(ad)); q(X + .05, yf - w - .1, yf - .1); q(X - .05, yf - .1, yf - w - .1); Side((X - .05, yf - w - .1), (X + .05, yf - w - .1)).panel(m, 0, .1, z, z + h, rect("steel"))   # sticks out over the pavement
    if "neon" in s:
        nn, nw, tone = s["neon"]; nw = min(nw, full - .6); nh = nw * A[nn]["h"] / A[nn]["w"]; e, z = (full - nw) / 2, GROUND + 1.0
        fr.box(m, e, e + nw, z, z + nh, .22, rect(nn), rect("dark"), True) if lod < 2 else fr.panel(m, e, e + nw, z, z + nh, rect(nn), .15)
        mount("light_neon_" + tone, 0, yf - 1.8, z + nh / 2)
        if lod < 2:   # the marquee: a dark canopy with two burning lines and a lit underside
            fr.box(m, 0, full, GROUND - .3, GROUND + .4, .8, rect("dark"), rect("dark"), True)
            for zz in (GROUND - .24, GROUND + .26): fr.panel(m, .05, full - .05, zz, zz + .09, rect("lamp"), .82)
            a, b = fr.at(0, 0, .75), fr.at(full, 0, .05); m.quad((a[0] + .1, b[1], GROUND - .32), (b[0] - .1, b[1], GROUND - .32), (b[0] - .1, a[1], GROUND - .32), (a[0] + .1, a[1], GROUND - .32), rect("soffit"))
    if "blade" in s:   # a square light box that sticks out over the pavement
        X, z, w = x1 - .3, GROUND + 1.5, 1.15
        if lod < 2: uv = rect(s["blade"]); m.quad((X + .1, yf - w - .15, z), (X + .1, yf - .15, z), (X + .1, yf - .15, z + w), (X + .1, yf - w - .15, z + w), uv); m.quad((X - .1, yf - .15, z), (X - .1, yf - w - .15, z), (X - .1, yf - w - .15, z + w), (X - .1, yf - .15, z + w), uv); t3 = rect("steel"); m.quad((X - .1, yf - w - .15, z), (X + .1, yf - w - .15, z), (X + .1, yf - w - .15, z + w), (X - .1, yf - w - .15, z + w), t3); m.quad((X - .1, yf - w - .15, z + w), (X + .1, yf - w - .15, z + w), (X + .1, yf - .15, z + w), (X - .1, yf - .15, z + w), t3)
    if "church" in s:   # rare: a congregation that meets upstairs, one long board under its windows
        w = min(6.4, full * .42); h = w * A[s["church"]]["h"] / A[s["church"]]["w"]; e = .5 if s["seed"] % 2 else full - w - .5; z = GROUND + FLOOR - .42; o = .3 + (out if b1 > b0 else 0)
        fr.box(m, e, e + w, z, z + h, o, rect(s["church"]), rect("steel"), True) if lod < 2 else fr.panel(m, e, e + w, z, z + h, rect(s["church"]), .12)
    # ── top ──
    r = rnd("top"); kind = s["top"]
    if kind in ("deck", "penthouse"):
        ph = 1.0
        if wx: flat(m, x0, wx[0], yf, yb, top, "concrete", r); flat(m, wx[1], x1, yf, yb, top, "concrete", r); flat(m, wx[0], wx[1], yf, wx[2], top, "concrete", r)
        else: flat(m, x0, x1, yf, yb, top, "concrete", r)
        edge = [((x0, yf), (x1, yf), paint), ((x1, yf), (x1, yb), "concrete"), *([((x1, yb), (x0, yb), "block")] if not wx else [((x1, yb), (wx[1], yb), "block"), ((wx[1], yb), (wx[1], wx[2]), "block"), ((wx[1], wx[2]), (wx[0], wx[2]), "block"), ((wx[0], wx[2]), (wx[0], yb), "block"), ((wx[0], yb), (x0, yb), "block")]), ((x0, yb), (x0, yf), "concrete")]
        for a, b, mat in edge:
            sd = Side(a, b); n = max(1, round(sd.len / 4)) if lod == 0 else 1
            for q in range(n): sd.panel(m, sd.len * q / n, sd.len * (q + 1) / n, top, top + ph, rect(mat, sd.len / n, ph, r))
            if lod < 2: sd.panel(m, 0, sd.len, top + ph, top + ph + .001, rect("trim"), 0, -.15); q = Side(b, a); q.panel(m, .15, q.len - .15, top, top + ph, rect("concrete", 3, 1, r), .15)
        if kind == "deck":
            block(m, hx, hx + 2.8, yb - 4.4, yb - .5, top, top + 2.6, rect(paint, 2.8, 2.6, r), rect("concrete", 2.8, 3.5, r)) if lod < 2 or s["w"] < 3 else None
            if lod < 2: Side((hx, yb - 4.4), (hx + 2.8, yb - 4.4)).panel(m, .8, 1.8, top + .02, top + 2.1, rect("door3"), .04)
            mount("antenna", hx + 1.4, yb - 1.4, top + 2.6); mount("hvac", (x0 + x1) / 2 - (1.4 if full > 9 else 0), yb - 7, top); tank((wx[0] + wx[1]) / 2 if wx else x1 - 1.6, (wx[2] if wx else yb) - 1.4, top)
            if full > 9: mount("hvac", (x0 + x1) / 2 + 1.8, yb - 7, top); mount("solar", (x0 + x1) / 2, yf + 4, top)
            if lod == 0:
                for q in range(max(2, round(full / 4))): px = x0 + .5 + (full - 1) * q / max(1, round(full / 4) - 1); block(m, px - .13, px + .13, yf + 1.2, yf + 1.46, top, top + 1.5, rect("concrete", .3, 1.5, r), rect("dark"))   # the floor that never came
        else:   # an iron-roofed extra floor, set back
            a, b, c, d = x0 + .2, x1 - .2 - (0 if full < 9 else full * .25), yf + 3.2, (wx[2] if wx and full < 9 else yb) - .2; hi, lo = top + 3.0, top + 2.4; mat = r.choice(["iron_rust", "p_white", "block", "iron_green"]); n = max(1, round((b - a) / 3)) if lod == 0 else 1
            for f in "frbl":
                sd = Side(*{"f": ((a, c), (b, c)), "r": ((b, c), (b, d)), "b": ((b, d), (a, d)), "l": ((a, d), (a, c))}[f]); h0, h1 = {"f": (hi, hi), "r": (hi, lo), "b": (lo, lo), "l": (lo, hi)}[f]; t = max(1, round(sd.len / 3)) if lod == 0 else 1
                for q in range(t): u, v = sd.len * q / t, sd.len * (q + 1) / t; m.quad(sd.at(u, top), sd.at(v, top), sd.at(v, h0 + (h1 - h0) * v / sd.len), sd.at(u, h0 + (h1 - h0) * u / sd.len), rect(mat, v - u, 2.6, r))
                if f == "f" and lod < 2: sd.panel(m, .4, 1.4, top + .05, top + 2.1, rect("door1"), .04); wn = r.choice(WIN[:5]); sd.panel(m, 2.0, 2.0 + A[wn]["w"], top + .9, top + .9 + A[wn]["h"], rect(wn), .04)
            roof(m, a - .4, b + .4, c - .6, d + .3, hi + .1, lo - .02, r.choice(["iron_grey", "iron_red", "iron_rust"]), r, lod)
            if lod == 0: washing(m, lambda u, v: (x0 + u, yf + 1.6, v), .5, min(full - .5, 6.5), top + 2.0, rnd("roofline"), True)
            tank(x1 - 1.4, yf + 1.75, top); mount("antenna", a + .6, d - .5, lo)
            if full > 9: mount("hvac", x1 - full * .12, yb - 7.5, top)
    else:
        ph = 1.7 if kind == "warehouse" else .9   # a false front hides the iron roof from the street
        fr.panel(m, 0, full, top, top + ph, rect(paint, full, ph, r)); Side((x1, yf + .2), (x0, yf + .2)).panel(m, 0, full, top - .1, top + ph, rect("concrete", 3, ph, r)); m.quad((x0, yf, top + ph), (x1, yf, top + ph), (x1, yf + .2, top + ph), (x0, yf + .2, top + ph), rect("trim"))
        for x, flip in ((x0, 1), (x1, 0)): q = [(x, yf, top), (x, yf + .2, top), (x, yf + .2, top + ph), (x, yf, top + ph)]; m.quad(*(q[::-1] if flip else q), rect("concrete", .2, ph, r))
        if kind == "iron":
            hi, lo = top + .75, top + .1; mat = r.choice(["iron_grey", "iron_red", "iron_rust"]); ye = yb + .35
            for p, q, y in ([(x0, x1, ye)] if not wx else [(x0, wx[0], ye), (wx[0], wx[1], wx[2]), (wx[1], x1, ye)]): roof(m, p, q, yf + .2, y, hi, hi + (lo - hi) * (y - yf - .2) / (ye - yf - .2), mat, r, lod)
            for x, flip in ((x0, 1), (x1, 0)): q = [(x, yf + .2, top), (x, yb, top), (x, yb, lo + .01), (x, yf + .2, hi)]; m.quad(*(q[::-1] if flip else q), rect("block", 3, .7, r))
            mount("antenna", x0 + 1, yb - 2, top + .3)
        else:
            rise = 1.5; mid = (x0 + x1) / 2; n = round((yb - yf) / 6) if lod == 0 else 1; mats = [r.choice(["iron_grey", "iron_rust", "iron_grey", "iron_red"]) for _ in range(n)]
            for q in range(n):
                c, d = yf + .2 + (yb + .3 - yf - .2) * q / n, yf + .2 + (yb + .3 - yf - .2) * (q + 1) / n
                m.quad((x1, c, top + .05), (x1, d, top + .05), (mid, d, top + rise), (mid, c, top + rise), rect(mats[q], d - c, full / 2, r)); m.quad((x0, d, top + .05), (x0, c, top + .05), (mid, c, top + rise), (mid, d, top + rise), rect(mats[q], d - c, full / 2, r))
            m.tri((x1, yb, top), (x0, yb, top), (mid, yb, top + rise), rect("iron_rust", 3, 1.5, r)[:3])
            if lod < 2: block(m, mid - .5, mid + .5, yf + 4, yb - 4, top + rise - .25, top + rise + .35, rect("steel"), rect("iron_grey", 1, 3, r))   # ridge vent
            mount("solar", x0 + full * .27, 0, top + .9); mount("antenna", mid, yf + .4, top + ph)
            big = next((a for a in s.get("ads", ()) if a.startswith("ad_wide")), None)
    if lod == 0:   # the tangle of cables along the front, close view only
        for q in range(3):
            z = GROUND + .95 + .16 * q; a, b, c = (x0, yf - .3, z), (0, yf - .34, z - .25 - .1 * q), (x1, yf - .3, z + .05)
            for u, v in ((a, b), (b, c)): two(u, v, (v[0], v[1], v[2] + .035), (u[0], u[1], u[2] + .035), rect("wire"))
    if lod < 2:   # JON BON JOVI was here. Nobody knows who writes it.
        t = rnd("jovi"); th = 1.36; tw = 4.6; tag = lambda: rect(t.choice(["tag1", "tag1", "tag2", "tag3"]))
        if jovi is not None: back.panel(m, jovi, jovi + tw, .45, .45 + th, tag(), .025)
        for lean, a, b in ((ll, (x0, yb), (x0, yf)), (lr, (x1, yf), (x1, yb))):
            if lean: sd = Side(a, b); sd.panel(m, 5.3, 5.3 + tw, .45, .45 + th, tag(), .025)
        if gap: Side((gap[0], yg), (gap[0], yb)).panel(m, 3.2, 3.2 + tw, .6, .6 + th, tag(), .03)
        if s["floors"] > 3 and not (ll or lr) and t.random() < .7: sd = Side((x1, yf), (x1, yb)) if t.random() < .5 else Side((x0, yb), (x0, yf)); sd.panel(m, 4, 4 + tw, top - 1.9, top - 1.9 + th, tag(), .012)   # high up, where nobody could reach
    evening(m, s["seed"])
    m.v = [organic(name, v) for v in m.v]
    if mounts is not None:
        for q in mounts: q["x"], q["y"], q["z"] = (round(v, 2) for v in organic(name, (q["x"], q["y"], q["z"])))
    return m


def roof(m, x0, x1, y0, y1, hi, lo, mat, r, lod):
    n = max(1, round((x1 - x0) / 3)) if lod == 0 else 1; k = max(1, round((y1 - y0) / 5)) if lod == 0 else 1; z = lambda y: hi + (lo - hi) * (y - y0) / (y1 - y0)
    for i in range(n):
        for j in range(k):
            a, b, c, d = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n, y0 + (y1 - y0) * j / k, y0 + (y1 - y0) * (j + 1) / k; m.quad((a, c, z(c)), (b, c, z(c)), (b, d, z(d)), (a, d, z(d)), rect(mat if r.random() < .75 else r.choice(["iron_grey", "iron_rust"]), b - a, d - c, r))
            if lod == 0: m.quad((a, d, z(d) - .05), (b, d, z(d) - .05), (b, c, z(c) - .05), (a, c, z(c) - .05), rect("dark"))   # sheet by sheet, so it bends with the top


def to_object(m, name, scale=100):
    me = bpy.data.meshes.new(name); me.from_pydata([(x * scale, y * scale, z * scale) for x, y, z in m.v], [], m.f); layer = me.uv_layers.new(name="UVMap")
    for i, uv in enumerate(m.uv): layer.data[i].uv = uv
    me.materials.append(bpy.data.materials.get("KLYAtlas") or bpy.data.materials.new("KLYAtlas")); me.update(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o


def main(out):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.unit_settings.scale_length = .01; report = []; every = {}
    for name, s in P.items():
        file = f"{name}_{s['w']}x{s['d']}"; os.makedirs(f"{out}/{file}", exist_ok=True); counts = []; mounts = []
        for lod in range(3):
            m = building(name, lod, mounts if lod == 0 else None); o = to_object(m, file + (f"_LOD{lod}" if lod else "")); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
            bpy.ops.export_scene.fbx(filepath=f"{out}/{file}/{o.name}.fbx", use_selection=True, axis_forward="-Z", axis_up="Y", bake_space_transform=True, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", object_types={"MESH"}, use_triangles=True, mesh_smooth_type="FACE", use_tspace=False, bake_anim=False, path_mode="STRIP")
            counts.append(m.tris); size = [round(max(p[k] for p in m.v) - min(p[k] for p in m.v), 1) for k in range(3)] if lod == 0 else size; bpy.data.objects.remove(o)
        json.dump({"sharedAssets": {f"*{{Model}}/_{k}Map": f"../KLYAtlas/KLYAtlas_{f}.png" for k, f in (("BaseColor", "BaseColor"), ("Normal", "Normal"), ("Mask", "MaskMap"))} | {"*{Model}/_Emissive": "../KLYAtlas/KLYAtlas_Emissive.png"}}, open(f"{out}/{file}/settings.json", "w"), indent=2); every[file] = mounts
        report.append(dict(name=file, floors=s["floors"], lod0=counts[0], lod1=counts[1], lod2=counts[2], size=size, mounts=len(mounts))); print("%-20s %d fl  %5d %5d %4d  %s  %d mounts" % (file, s["floors"], *counts, size, len(mounts)))
    os.makedirs(f"{out}/KLYAtlas", exist_ok=True); [shutil.copy(f"{HERE}/atlas/KLYAtlas_{t}.png", f"{out}/KLYAtlas/") for t in ("BaseColor", "Normal", "MaskMap", "Emissive")]; json.dump(report, open(f"{out}/../docs/triangles.json", "w"), indent=1); json.dump(every, open(f"{out}/../docs/mounts.json", "w"), indent=1)


if __name__ == "__main__": main(os.path.abspath(sys.argv[1]))
