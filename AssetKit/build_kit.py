"""Kalye kit, step 2: Manila row buildings (shops below, homes above), low-poly on one shared atlas.

    pip install bpy numpy pillow
    python build_atlas.py && python build_kit.py ../Assets [--render FOLDER]

Fronts face -Y. Lots are in 8 m cells. Each asset: Name_WxD(.fbx, _LOD1.fbx, _LOD2.fbx), settings.json. docs/mounts.json lists where the game's OWN
props go (HVAC, antennas, solar panels, water tanks, fire escapes). Nothing of that kind is modelled here.
"""
import json, math, os, random, shutil, sys
import bpy

HERE = os.path.dirname(os.path.abspath(__file__)); A = json.load(open(f"{HERE}/atlas/atlas.json")); CELL, GROUND, FLOOR = 8.0, 3.9, 3.0
_c = A["concrete"]; _du, _dv = (_c["u1"] - _c["u0"]) * .05, (_c["v1"] - _c["v0"]) * .07; A["concrete"] = dict(u0=_c["u0"] + _du, u1=_c["u1"] - _du, v0=_c["v0"] + _dv, v1=_c["v1"] - _dv, w=_c["w"] * .9, h=_c["h"] * .86)   # its picture has a pale rim that shows as lines on floors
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
B("KLYHardware01", 2, 3, 3, "p_grey", [("shop_hardware", "sign_hardware"), ("shut_blue", None)], top="warehouse", ads=["ad_wide4"], board="board_generic")
B("KLYBodega01", 3, 3, 3, "p_cream", [("shop_genmdse", "sign_genmdse"), ("shut_green", None), ("shop_vulca", "sign_vulca")], top="warehouse", ads=["ad_wide1"], board="board_typical")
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
# Street corners, for the right (R) and the left (L) end of a block as seen from the street, after the old rounded corners of Avenida, Recto and Pedro Gil.
for _n, _f, _p, _front, _side, _k in (("KLYEskina01", 4, "p_white", [("shop_botika", "sign_botika"), ("shop_convenience", "sign_convenience")], [("shop_sisig", "sign_sisig"), ("shop_barber", "sign_barber")], dict(style="deco", board="board_gising", plate="plate_malou", tile="t_white")),
                                      ("KLYEskina02", 3, "p_pink", [("shop_utang", "sign_utang"), ("shop_utangnaman", "sign_utangnaman")], [("shop_ratsilog", "sign_ratsilog"), ("shop_laba", "sign_laba")], dict(style="ribbon", board="board_malayo", plate="plate_tasyo", tile="t_maroon")),
                                      ("KLYEskina03", 4, "p_cream", [("shop_ukay", "sign_ukay"), ("shop_bacon", "sign_bacon")], [("shop_hardware", "sign_hardware"), ("shop_katim", "sign_katim")], dict(style="grid", board="board_average", tower="p_yellow", tile="t_green"))):
    B(_n + "R", 2, 2, _f, _p, _front, side=_side, corner="r", top="deck", **_k); B(_n + "L", 2, 2, _f, _p, _front[::-1], side=_side, corner="l", top="deck", **_k)
# Hotels and more spas.
B("KLYHotel01", 2, 2, 5, "p_blue", [("shop_hotel", "sign_anuto"), ("shop_laba", "sign_laba")], top="deck", blade="blade_hotel", balcony=[3])
B("KLYHotel02", 3, 2, 5, "p_white", [("shop_hotel", "sign_shoge"), ("shop_hotel", None), ("shop_spa", "sign_happyland")], top="deck", blade="blade_hotel", band="red")
B("KLYHotel03", 2, 2, 4, "p_yellow", [("shop_hotel", "sign_newyork"), ("shop_adobo", "sign_adobo")], top="penthouse", blade="blade_hotel")
B("KLYMasahe02", 1, 2, 3, "p_mint", [("shop_spa", "sign_boys")], top="iron", ads=["ad_cash"])
B("KLYMasahe03", 1, 2, 4, "p_cream", [("shop_spa", "sign_there")], top="deck", balcony=[2], ads=["ad_load"])
B("KLYMasahe04", 1, 2, 3, "p_pink", [("shop_spa", "sign_happyland")], top="penthouse", ads=["ad_load"])
B("KLYMasahe05", 1, 2, 4, "p_grey", [("shop_spa", "sign_wakasan")], top="deck", balcony=[2, 3], ads=["ad_cash"])
# Sound systems, electronics, guitars.
B("KLYTunog01", 1, 2, 3, "p_brick", [("shop_sound", "sign_raon")], top="iron", ads=["ad_load"])
B("KLYTunog02", 2, 2, 3, "p_cream", [("shop_sound", "sign_boyet"), ("shop_sound", "sign_ligaya")], top="deck", ads=["ad_wide2"])
B("KLYTunog03", 2, 2, 4, "p_blue", [("shop_sound", "sign_makati"), ("shop_music", None)], top="penthouse", balcony=[2])
B("KLYTunog04", 1, 2, 4, "p_mint", [("shop_music", "sign_andeng")], top="deck", balcony=[3], ads=["ad_cash"])
BRAND = {"sign_" + n for n in ("raon", "boyet", "makati", "ligaya", "andeng", "anuto", "shoge", "newyork", "boys", "there", "happyland", "wakasan")} | {"sign_masahe"} | {"sign_" + n for n in ("nena", "ratsilog", "meowsilog", "sisig", "katim", "bacon", "laba", "utang", "utangnaman", "adobo", "fastfood", "convenience")}
BIG = {k: {"shop_fastfood": 6.4, "shop_convenience": 6.6}.get(k, 5.9) for k in A if k.startswith("shop_")}   # photo fronts: about this wide
# (bow inwards only a little, or the wall swallows the shop window)
for _n, _s in P.items():   # no two in line: setback from the street, how far the back stops short of the lot, floor height, how crooked it stands
    _r = random.Random("organic" + _n); _s["set"] = round(_r.choice([0, .15, .35, .6, .9, 1.2]) + _r.uniform(0, .15), 2); _s["short"] = round(_r.uniform(1.5, 3.0), 2) if "passage" not in _s else round(_r.uniform(1.3, 2.2), 2)
    _s["tall"] = _r.uniform(.95, 1.07); _s["skew"] = _r.choice([-1, 1]) * _r.uniform(.12, .32); _s["bow"] = min(_r.uniform(-.12, .12), .03); _s["bay"] = _r.random()


def organic(name, p):
    """Nothing in these streets is square: the front runs at a slight angle, bows a little, floors differ in height. The same for every LOD
    and for the mounts, so nothing comes apart. The sides stay on the lot line, wall to wall with any neighbour; the pavement stays put."""
    s = P[name]; x, y, z = p; W, D = s["w"] * CELL, s["d"] * CELL
    if z <= .061 and abs(y) > D / 2 - .01: return p
    t = max(-1, min(1, 2 * x / W)); f = .5 - y / D   # 1 at the front, 0 at the back
    y += (s["skew"] * t + s["bow"] * (1 - t * t)) * (f * 1.0 - (1 - f) * .7) + .03 * math.sin(z * .9 + s["seed"]) * (z > 4)
    return (x, max(-D / 2 - 1.2, y), z * (s["tall"] if z > 0 else 1) + (.05 * math.sin(x * .45 + s["seed"]) if z > 5 else 0))


# The warehouses in series: the same building, another board on the second floor.
for _b, _t in (("KLYHardware0", ("generic", "balikan", "ordinary", "average", "sameday", "malayo", "doon")), ("KLYBodega0", ("typical", "gising", "pasado", "pwede", "manok", "computer", "unity"))):
    for _i, _k in enumerate(_t, 1): P[f"{_b}{_i}"] = dict(P[_b + "1"], board="board_" + _k)

# Roofs: one sheet for the whole roof, and what it was patched with later. Dealt out in turn, so that neighbours differ.
ROOFS = [("iron_rust", ("iron_grey", "iron_brown")), ("iron_new", ("iron_grey",)), ("iron_red", ("iron_rust", "iron_grey")), ("iron_blue", ("iron_blue", "iron_grey")), ("iron_brown", ("iron_rust", "iron_tar")), ("iron_green", ("iron_rust", "iron_new")),
         ("iron_grey", ("iron_new", "iron_rust")), ("iron_maroon", ("iron_red", "iron_maroon")), ("iron_tar", ("iron_brown", "iron_grey")), ("iron_cream", ("iron_rust", "iron_cream"))]
for _i, _n in enumerate(n for n, _s in sorted(P.items(), key=lambda q: q[0].startswith(("KLYHotel", "KLYMasahe0", "KLYTunog")) and q[0] != "KLYMasahe01") if _s["top"] != "deck"): P[_n]["roof"] = _i * 3 % len(ROOFS)
for _i, _n in enumerate(n for _q in range(1, 8) for n in (f"KLYBodega0{_q}", f"KLYHardware0{_q}")): P[_n]["roof"] = (_i * 3 + 2) % len(ROOFS)


# Somebody had money for paint this year, most did not: only the front, the way it is done here. The sides stay as they are.
for _n, _c in dict(KLYTindahan02="f_coral", KLYSilog01="f_sun", KLYManok01="f_white", KLYMart01="f_sky", KLYUkay01="f_lavender", KLYPaupahan02="f_lime", KLYVulca01="f_sky", KLYKanto01="f_coral", KLYMasahe01="f_lime", KLYHotel01="f_sky", KLYTunog02="f_lime", KLYTunog04="f_coral", KLYHotel02="f_white", KLYMasahe04="f_sun", KLYMasahe05="f_lavender", KLYHardware02="f_sun", KLYHardware05="f_sky",
                   KLYBodega03="f_white", KLYBodega06="f_coral", KLYBodega07="f_lavender", KLYEskina01L="f_sky", KLYEskina02R="f_coral", KLYEskina03R="f_white").items(): P[_n]["paint"] = _c


def sheet(s, r, odd=.14): main, others = ROOFS[s["roof"]]; return main if r.random() > odd else r.choice(others)


IRONS = ["iron_grey", "iron_rust", "iron_new", "iron_brown", "iron_red", "iron_tar", "iron_green", "iron_blue"]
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


RC = 3.0   # radius of a rounded street corner


def eskina(m, s, lod, x0, x1, yf, yb, over, top, r, mount):
    """A corner building's two streets, drawn for the right end of a block and mirrored for the left one. One skin runs along the front, round the
    corner and down the side street; shops and a covered walk under it. u: metres along that skin. x0, x1: the outer walls."""
    left = s["corner"] == "l"; X0, X1 = (-x1, -x0) if left else (x0, x1); paint, style, fl = s["paint"], s["style"], s["floors"]; tr = rect("trim"); P0 = X1 - RC - X0; arc = RC * math.pi / 2; P1 = P0 + arc; U = P1 + yb - yf - RC; N = (6, 4, 2)[lod]
    w = lambda p: (-p[0], p[1], p[2]) if left else p
    quad = lambda a, b, c, d, uv: m.quad(w(b), w(a), w(d), w(c), uv) if left else m.quad(a, b, c, d, uv)   # pictures still read from left to right
    tri = lambda a, b, c, uv: m.tri(w(b), w(a), w(c), uv[:3]) if left else m.tri(a, b, c, uv[:3])
    put = lambda kind, x, y, z, turn=0: mount(kind, -x if left else x, y, z, -turn if left else turn)
    def pt(u, o=0.):
        if u <= P0: return (X0 + u, yf - o)
        if u >= P1: return (X1 + o, yf + RC + u - P1)
        a = (u - P0) / RC; return (X1 - RC + (RC + o) * math.sin(a), yf + RC - (RC + o) * math.cos(a))
    stops = [P0 + arc * k / N for k in range(N + 1)]
    def cut(a, b, step=4.2):
        q = sorted({a, b, *[v for v in stops if a < v < b]}); out = [q[0]]
        for u, v in zip(q, q[1:]): n = max(1, round((v - u) / step)) if lod == 0 else 1; out += [u + (v - u) * (k + 1) / n for k in range(n)]
        return list(zip(out, out[1:]))
    def pic(a, b, z0, z1, uv, o=.04):   # one picture, bent round the corner if need be
        q = cut(a, b, 99)
        for u, v in q: k0, k1 = (u - a) / (b - a), (v - a) / (b - a); k0, k1 = (1 - k1, 1 - k0) if left else (k0, k1); g = lambda k: uv[0][0] + (uv[1][0] - uv[0][0]) * k; quad((*pt(u, o), z0), (*pt(v, o), z0), (*pt(v, o), z1), (*pt(u, o), z1), uv if len(q) == 1 else [(g(k0), uv[0][1]), (g(k1), uv[0][1]), (g(k1), uv[2][1]), (g(k0), uv[2][1])])
    def wall(a, b, z0, z1, mat, o=0.):
        for u, v in cut(a, b): quad((*pt(u, o), z0), (*pt(v, o), z0), (*pt(v, o), z1), (*pt(u, o), z1), rect(mat, v - u, z1 - z0, r))
    def slab(a, b, z0, z1, d, front, o=0., pictured=False):   # sticks out by d: a ledge, a band, a fin, a board
        if lod == 2: return pic(a, b, z0, z1, rect(front) if pictured else rect(front, 3, z1 - z0, r), o + d * .5)
        (pic(a, b, z0, z1, rect(front), o + d) if pictured else wall(a, b, z0, z1, front, o + d)); t = rect("concrete", 1.5, max(.1, d), r) if not pictured else rect("dark")
        for u, v in cut(a, b, 99): quad((*pt(u, o + d), z1), (*pt(v, o + d), z1), (*pt(v, o), z1), (*pt(u, o), z1), t); quad((*pt(u, o), z0), (*pt(v, o), z0), (*pt(v, o + d), z0), (*pt(u, o + d), z0), t)
        for u, k in ((a, 0), (b, 1)): e, f = (pt(u, o), pt(u, o + d)) if not k else (pt(u, o + d), pt(u, o)); quad((*e, z0), (*f, z0), (*f, z1), (*e, z1), t)
    def panes(a, b, z0, z1, names, step, o=.04, gap=.12):
        n = max(1, round((b - a) / step))
        for k in range(n): u, v = a + (b - a) * k / n, a + (b - a) * (k + 1) / n; pic(u + gap / 2, v - gap / 2, z0, z1, rect(names[(k * 7 + int(z0)) % len(names)]), o)
    runs = ((.25, P0 - .1), (P1 + .1, U - .25)); f0 = lambda z: GROUND + FLOOR * (z - 1)
    # ── the walk under the side street, and its shops ──
    xs = X1 - 1.0; yg = yf + over; side = Side((xs, yg), (xs, yb)); L = side.len; sq = lambda a, b, z0, z1, uv, o=0.: quad(side.at(a, z0, o), side.at(b, z0, o), side.at(b, z1, o), side.at(a, z1, o), uv)
    fr = Side((X1 - RC, yg), (xs, yg)); quad(fr.at(0, -.4), fr.at(fr.len, -.4), fr.at(fr.len, GROUND), fr.at(0, GROUND), rect(paint, fr.len, GROUND, r))
    n = 3 if lod == 0 else 1; [sq(L * k / n, L * (k + 1) / n, -.4, GROUND, rect(s["tile"], L / n, GROUND, r)) for k in range(n)]
    quad(fr.at(.4, .08, .04), fr.at(1.5, .08, .04), fr.at(1.5, 2.3, .04), fr.at(.4, 2.3, .04), rect("door4"))   # stairs up
    b = (L - .6) / len(s["side"])
    for k, (shop, sign) in enumerate(s["side"]):
        e = .4 + b * k; pw = min(5.7, b - .4); a = e + (b - pw) / 2; hh = pw * A[shop]["h"] / A[shop]["w"] + .1; sq(a, a + pw, .1, hh, rect(shop), .04); half = (U - P1 - .2) / len(s["side"]); w2 = min(5.6, half - .2); h = w2 * A[sign]["h"] / A[sign]["w"]; c = P1 + .1 + half * k + (half - w2) / 2
        slab(c, c + w2, GROUND - .42, GROUND - .42 + h, .2, sign, pictured=True); put("light_shop", *pt(c + w2 / 2, .5), 3.3)
    put("light_facade", *pt(P0 + arc / 2, 1.4), GROUND + 2.2); put("light_shop", *pt(P0 + arc / 2, -.9), 3.4)
    if lod < 2:   # pavement strip, ceiling, posts in the city's orange and blue
        c = (X1 - RC, yf + RC); arcpts = [pt(v) for v in stops]
        quad((xs, yf + RC, GROUND), (xs, yb, GROUND), (X1, yb, GROUND), (X1, yf + RC, GROUND), rect("p_grey", 1, 3, r)); quad((X0, yf, GROUND), (X0, yg, GROUND), (X1 - RC, yg, GROUND), (X1 - RC, yf, GROUND), rect("p_grey", 4, 1, r))
        for p, q in zip(arcpts, arcpts[1:]): tri((*c, GROUND), (*q, GROUND), (*p, GROUND), rect("p_grey", 1, 1, r))
        for u in ([P1 + .02, (P1 + U) / 2 - .2, U - .42] + [P0 + arc / 2 - .2]):
            for z0, z1, mat in ((-.3, 1.15, "navy"), (1.15, 2.3, "orange"), (2.3, GROUND, paint)):
                q = [pt(u), pt(u + .4), pt(u + .4, -.4), pt(u, -.4)]; [quad((*q[i], z0), (*q[(i + 1) % 4], z0), (*q[(i + 1) % 4], z1), (*q[i], z1), rect(mat) if mat != paint else rect(paint, .4, 1.5, r)) for i in range(4)]
    # ── the skin ──
    lid = top + (1.0 if style != "grid" else .9); steel = ["wsteel", "wsteel", "wgrill", "win7"]
    if style == "deco":   # rounded corner with tall windows between round piers, a half-round canopy, long ledges
        crown = lid + .9; lo, hi = f0(1) + .95, f0(3) + (1.9 if fl > 3 else -.4); wall(0, P0, GROUND, lid, paint); wall(P1, U, GROUND, lid, paint); wall(P0, P1, GROUND, crown, paint)
        zs = [lo + (hi - lo) * k / 4 for k in range(5)]
        for u, v in zip(stops, stops[1:]):
            for c, d in (zip(zs, zs[1:]) if lod < 2 else ((lo, hi),)): pic(u + .13, v - .13, c + .03, d - .03, rect("wsteel"), .03)
        if lod < 2: [slab(max(P0 + .02, v - .16), min(P1 - .02, v + .16), lo, hi, .3, "p_white") for v in stops]
        slab(P0 - .35, P1 + .35, hi, hi + .22, .95, "concrete"); slab(P0 - .1, P1 + .1, lo - .25, lo, .4, "concrete"); pic(P0 + arc * .2, P0 + arc * .8, hi + .85, hi + .85 + arc * .6 * A[s["plate"]]["h"] / A[s["plate"]]["w"], rect(s["plate"]), .05)
        for z in range(1, fl):
            for a, b in runs:
                z0 = f0(z); last = z == fl - 1 and fl > 3; slab(a, b, z0 + .78, z0 + .95, .3, "trim"); panes(a + .5, b - .5, z0 + .97, z0 + 2.4, steel if not last else ["wgrill", "wsteel"], 1.7 if not last else 2.9, gap=.1 if not last else 1.3)
                if not last: slab(a, b, z0 + 2.42, z0 + 2.58, .62, "concrete")
                if lod == 0:
                    for k in range(2): u = a + (b - a) * r.uniform(.12 + .45 * k, .4 + .45 * k); put("aircon", *pt(u, .1), z0 + 1.0, 0 if u < P0 else 90)
        slab(0, P0, lid - .16, lid, .2, "trim"); slab(P1, U, lid - .16, lid, .2, "trim")
        if lod == 0: [slab(u, u + .12, GROUND + .3, lid - .2, .12, "trim") for u in (P0 - .28, P1 + .16, U - .2)]   # rain pipes
    elif style == "ribbon":   # solid bands that run round the corner, windows in one long row between them
        crown = lid; d = .45; wall(0, U, GROUND, top, paint)
        for z in range(1, fl):
            z0 = f0(z); slab(.02, U - .02, z0 + 2.45, (z0 + 3.0 + (.95 if z < fl - 1 else 1.0)), d, paint)
            for a, b in runs: panes(a, b, z0 + .98, z0 + 2.4, ["wslide", "win1", "wslide", "win7", "wslide", "win3"], 2.3, gap=.14)
            if lod == 0:
                for k, (a, b) in enumerate(runs): u = a + (b - a) * r.uniform(.2, .8); put("aircon", *pt(u, .1), z0 + 1.0, 90 * k)
        wall(0, P0, top, top + .05, paint); pic(P0 + arc * .12, P0 + arc * .88, GROUND + .28, GROUND + .28 + arc * .76 * A[s["plate"]]["h"] / A[s["plate"]]["w"], rect(s["plate"]), .03)
        if lod == 0:   # racks of signs long gone, rusting on
            for u in (P0 * .3, P0 * .62, P1 + 1.2):
                z = f0(fl - 1) - .95; [slab(q, q + .06, z - (1.5 if k else 0), z + 1.0, .06, "iron_rust", d + .35) for k, q in ((0, u), (1, u + .55), (1, u + 1.05), (0, u + 1.6))]; [slab(u, u + 1.66, c, c + .06, .4, "iron_rust", d) for c in (z, z + .95)]; slab(u + .55, u + 1.1, z - .75, z - .69, .06, "iron_rust", d + .35)
    else:   # a crate of concrete fins against the sun on both streets, a blank round tower between
        crown = lid + 1.8; wall(0, P0, GROUND, lid, paint); wall(P1, U, GROUND, lid, paint); slab(P0 - .5, P1 + .5, GROUND + .1, crown, .75, s["tower"])
        if lod < 2:
            for k in range(1, N): slab(stops[k] - .07, stops[k] + .07, GROUND + .4, crown - .3, .12, s["tower"], .75)
            for z in range(2, fl): u = P0 + arc * .62; pic(u - .28, u + .28, f0(z) + 1.0, f0(z) + 1.7, rect("wgrill"), .9)
        for i, (a, b) in enumerate(runs):
            a, b = (a, b - .55) if not i else (a + .55, b); n = round((b - a) / 1.62); bw = (b - a) / n
            for z in range(1, fl): panes(a, b, f0(z) + .95, f0(z) + 2.4, steel, bw * 2, gap=.3)
            if lod < 2:
                for k in range(n + 1): u = a + bw * k; slab(u - .07, u + .07, GROUND + 1.0, lid - .35, .6, "concrete")
                offices = random.Random(f"{s['seed']}{i}").sample(["ten_malabanan", "ten_tatay", "ten_notaryo", "ten_japan", "ten_caregiver", "ten_nursing"], 4)
                for k, t in zip(random.Random(f"{s['seed']}c{i}").sample(range(n), 4), offices): c = a + bw * k + .09; pic(c, c + bw - .18, f0(fl - 1) - .52, f0(fl - 1) - .03, rect(t), .63)
            for z in range(1, fl): [slab(a, b, c, c + .13, .55, "concrete") for c in ((f0(z) + (.55 if z > 1 else .98), f0(z) + 2.45) if lod < 2 else (f0(z) + (.55 if z > 1 else .98),))]
            slab(a - .07, b + .07, lid - .35, lid, .66, "concrete")
            if lod == 0: put("aircon", *pt(a + bw * 1.5, .1), f0(1) + .75, 90 * i)
    if "board" in s:
        w3 = 5.7; h = w3 * A[s["board"]]["h"] / A[s["board"]]["w"]; z = GROUND + (.72 if style == "ribbon" else 1.12 if style == "grid" else .98); slab(U - w3 - .5, U - .5, z + (FLOOR - 1.6 if style == "ribbon" else 0), z + (FLOOR - 1.6 if style == "ribbon" else 0) + h, .3, s["board"], .45 if style == "ribbon" else .62, True)
    # ── roof ──
    c = (X1 - RC, yf + RC); quad((X0, yf, top), (X1 - RC, yf, top), (X1 - RC, yb, top), (X0, yb, top), rect("concrete", 4, 4, r)); quad((X1 - RC, yf + RC, top), (X1, yf + RC, top), (X1, yb, top), (X1 - RC, yb, top), rect("concrete", 3, 4, r))
    for u, v in zip(stops, stops[1:]): tri((*c, top), (*pt(u), top), (*pt(v), top), rect("concrete", 1, 1, r))
    if lod < 2:   # the inside of the parapet, and its coping
        for a, b, h in ((0, P0, lid), (P0, P1, crown), (P1, U, lid)):
            o = .45 if style == "ribbon" else .75 if style == "grid" and (a, b) == (P0, P1) else 0.
            for u, v in cut(a, b, 99): quad((*pt(v, -.2), top), (*pt(u, -.2), top), (*pt(u, -.2), h), (*pt(v, -.2), h), rect("concrete", 2, 1, r)); quad((*pt(u, o), h), (*pt(v, o), h), (*pt(v, -.2), h), (*pt(u, -.2), h), tr)
        for u, hh in ((P0, 1), (P1, 0)):
            if crown > lid + .1: p, q = pt(u), pt(u, -.2); p, q = (q, p) if hh else (p, q); quad((*p, lid), (*q, lid), (*q, crown), (*p, crown), tr) if style != "grid" else None
    for p, q in (((X1, yb), (X0, yb)), ((X0, yb), (X0, yf))):
        sd = Side(p, q); quad(sd.at(0, top), sd.at(sd.len, top), sd.at(sd.len, top + .9), sd.at(0, top + .9), rect("block", 5, .9, r)); lod < 2 and quad(sd.at(sd.len, top, -.15), sd.at(0, top, -.15), sd.at(0, top + .9, -.15), sd.at(sd.len, top + .9, -.15), rect("concrete", 4, .9, r))
    sd = Side((X1, yb), (xs, yb)); quad(sd.at(0, GROUND), sd.at(1, GROUND), sd.at(1, top), sd.at(0, top), rect("concrete", 1, 4, r))
    if lod < 2:   # the stair house
        a, b, c, d = X0 + 1.2, X0 + 4.2, yb - 4.6, yb - .6
        for p, q in (((a, c), (b, c)), ((b, c), (b, d)), ((b, d), (a, d)), ((a, d), (a, c))): sd = Side(p, q); quad(sd.at(0, top), sd.at(sd.len, top), sd.at(sd.len, top + 2.6), sd.at(0, top + 2.6), rect(paint, sd.len, 2.6, r))
        quad((a, c, top + 2.6), (b, c, top + 2.6), (b, d, top + 2.6), (a, d, top + 2.6), rect("concrete", 3, 4, r)); sd = Side((a, c), (b, c)); quad(sd.at(.9, top + .02, .04), sd.at(1.9, top + .02, .04), sd.at(1.9, top + 2.1, .04), sd.at(.9, top + 2.1, .04), rect("door3"))
    put("antenna", X0 + 2.7, yb - 2, top + 2.6); put("water_tank", X1 - 2.2, yb - 2.4, top); put("hvac", (X0 + X1) / 2, yb - 5.5, top); put("solar", (X0 + X1) / 2 - 1, yf + 3.6, top)


def worn(name, mounts, x0, x1, yf, yb, top, front, jovi=None):
    """Where cracks, damp, creepers and spray paint would sit, for decal packs the player may have. x, y, z is the middle of a stretch of
    wall, w x h its size; the mod picks something that fits, or nothing. More on a building nobody has painted lately."""
    s = P[name]; r = random.Random(f"worn{name}"); new = s["paint"].startswith("f_"); W = s["w"] * CELL; add = lambda kind, x, y, z, turn, w, h: mounts.append(dict(kind="decal_" + kind, x=x, y=y, z=z, turn=turn, w=round(w, 1), h=round(h, 1)))
    if front:
        if not new and r.random() < .75: add("crack", (x0 + x1) / 2, yf - .15, (GROUND + top) / 2 + .8, 0, x1 - x0, top - GROUND + 1.6)
        elif not new: add("damp", (x0 + x1) / 2, yf - .15, top - 1.2, 0, x1 - x0, 5)
        if r.random() < .3: add("vine", x0 + (x1 - x0) * r.choice([.12, .88]), yf - .1, top - 1.6, 0, 2.2, 5.2)
        shut = [k for k, (shop, _) in enumerate(s["shops"]) if shop.startswith("shut")]
        if shut and "passage" not in s: b = (x1 - x0) / len(s["shops"]); add("tag", x0 + b * (shut[0] + .5), yf + 1.0, 1.75, 0, b + .3, 4.4)
    for f, x, turn in (("r", x1, 90), ("l", x0, -90)):
        if s.get("corner") == f: continue
        y = (yf + yb) / 2 + r.uniform(-1, 1); L = yb - yf; add(r.choice(["crack", "crack", "damp"]), x, y, GROUND + (top - GROUND) * .55, turn, L, top - GROUND + 1)
        add("tag", x, yb - 5.2 + r.uniform(-.3, .3), 2.3 if r.random() < .7 else top - 1.8, turn, 10.2 if L > 11 else 8.2, 5.2)
        if r.random() < .35: add("vine", x, yb - r.uniform(1.6, 3), top - 1.4, turn, 2.2, 5.2)
    if jovi is not None: add("tag", x1 - jovi - 2.3 + r.choice([-1.6, 1.6]), yb, 1.9, 180, 8.2, 4.4)   # everybody writes where somebody wrote before
    for k in range(s["w"]):   # the slum side
        x = x0 + (k + .5) * (x1 - x0) / s["w"]
        if r.random() < .5: add(r.choice(["damp", "damp", "crack"]), x, yb, GROUND + (top - GROUND) * .6, 180, 10.2, 5.2)
        elif r.random() < .6: add("vine", x + r.uniform(-1, 1), yb, top - 1.5, 180, 2.2, 5.2)


def finish(m, name, mounts):
    evening(m, P[name]["seed"])
    m.v = [organic(name, v) for v in m.v]
    if mounts is not None:
        for q in mounts: q["x"], q["y"], q["z"] = (round(v, 2) for v in organic(name, (q["x"], q["y"], q["z"])))
    return m


def building(name, lod, mounts=None):
    s = P[name]; m = Mesh(); rnd = lambda tag: random.Random(f"{s['seed']}:{tag}"); paint = s["paint"]; W, D = s["w"] * CELL, s["d"] * CELL; ll, lr = s.get("lean", (0, 0)); mount = (lambda kind, x, y, z, turn=0: mounts.append(dict(kind=kind, x=round(x, 2), y=round(y, 2), z=round(z, 2), turn=turn))) if mounts is not None else (lambda *a, **k: None)
    x0, x1, yf, yb = -W / 2 + .02 - ll, W / 2 - .02 + lr, -D / 2 + .15 + s["set"], D / 2 - .15 - s["short"]; over = 1.0; yg = yf + over; top = GROUND + FLOOR * (s["floors"] - 1); X0, X1, cn = x0, x1, s.get("corner"); x0, x1 = x0 + (cn == "l"), x1 - (cn == "r"); full = x1 - x0; two = lambda a, b, c, d, uv: both_sides(m, a, b, c, d, uv)
    # ── ground ──
    r = rnd("ground")
    if lod < 2: flat(m, X0, X1, -D / 2, D / 2, .06, "concrete", r); [Side(a, b).panel(m, 0, W, -.6, .06, rect("concrete", 3, .6, r)) for a, b in (((-W / 2, -D / 2), (W / 2, -D / 2)), ((W / 2, D / 2), (-W / 2, D / 2)))]
    spans, gap = [(X0 + RC * (cn == "l"), X1 - RC * (cn == "r"))], None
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
        for q in range(0 if big else n): e = fx + .25 + sw * q / n; front.panel(m, e + .05, e + sw / n - .05, .08, 3.0, rect(shop + "_jovi" if shop + "_jovi" in A and rnd(f"shut{k}").random() < .7 and q == n - 1 else shop), .05)
        if door: front.panel(m, fx + w - 1.35, fx + w - .35, .08, 2.3, rect("door4"), .05)
        if sign:
            h = .95; sx0, sx1 = a - x0 + .2, b - x0 - .2
            if sign.startswith("ad_"): h = 1.15; sx1 = min(sx1, sx0 + h * A[sign]["w"] / A[sign]["h"] * 1.35)
            else: want = h * A[sign]["w"] / A[sign]["h"] * 1.3; mid = (sx0 + sx1) / 2; sx0, sx1 = max(sx0, mid - want / 2), min(sx1, mid + want / 2)
            if sign in BRAND: mid = (a + b) / 2 - x0; w2 = min(b - a - .3, 6.9); sx0, sx1, h = mid - w2 / 2, mid + w2 / 2, w2 / 5.5   # never stretched
            up = Side((x0, yf), (x1, yf)); trim = rect("dark")
            if big and s.get("fascia"): up.box(m, 0, full, GROUND - .42, GROUND - .1 + h, .14, rect(s["fascia"]), rect(s["fascia"]), True) if lod < 2 else up.panel(m, 0, full, GROUND - .42, GROUND - .1 + h, rect(s["fascia"]), .06)
            if lod < 2: up.box(m, sx0, sx1, GROUND - .3, GROUND - .3 + h, .42 if big else .18, rect(sign), rect(s.get("fascia", "navy")) if "blade" in s and sign in ("sign_convenience", "sign_fastfood") else trim, True)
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
    if not cn: flat(m, x0, x1, yf, yg, GROUND, "p_grey", rnd("soffit"), False)
    # ── upper walls ──
    r = rnd("sides"); rough = ["block", "concrete", "p_grey", "concrete"]
    for f, (a, b) in {"r": ((x1, yf), (x1, yb)), "l": ((x0, yb), (x0, yf))}.items():
        if f == cn: continue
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
    if lod < 2 and kt != "warehouse" and not cn:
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
            o = off[q] if z else 0.; mat = r.choice(rough + ["block", "iron_rust", paint if paint[0] == "p" else "concrete"]); segs = [(cuts[q], cuts[q + 1], z0)]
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
            if off[q] > .02: u, v, o = cuts[q], cuts[q + 1], off[q]; m.quad(a(u, GROUND), a(v, GROUND), a(v, GROUND, o), a(u, GROUND, o), rect("dark")); m.quad(a(u, top, o), a(v, top, o), a(v, top + .3), a(u, top + .3), rect(r.choice(IRONS), bw, o, r))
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
            m.quad(a(u - .15, ztop - .35, dp + .2), a(v + .15, ztop - .35, dp + .2), a(v + .15, ztop), a(u - .15, ztop), rect(t2.choice(IRONS), v - u, dp, t2)); m.quad(a(v + .15, ztop - .4, dp + .2), a(u - .15, ztop - .4, dp + .2), a(u - .15, ztop - .05), a(v + .15, ztop - .05), rect("dark")) if lod == 0 else None
        for q in free:   # lean-to kitchens, extra rooms
            if q in porch or t.random() < .3 or (jovi is not None and meets(q, jovi, jovi + 4.6)): continue
            e, g = cuts[q] + t.uniform(.05, .5), cuts[q + 1] - t.uniform(.05, .8); dep = room * t.uniform(.65, 1.0); h = t.choice([2.5, 2.7, 3.3, 5.6]); mat = t.choice(rough + ["iron_rust", "iron_green", "p_mint", "block"])
            if off[q] and h > GROUND: h = 3.3
            for z0, z1 in ([(-.4, h)] if h < 4 else [(-.4, 2.7), (2.7, h)]):
                mm = mat if z0 < 0 else t.choice(["iron_rust", "iron_grey", "p_grey", "block"]); back.panel(m, e, g, z0, z1, rect(mm, g - e, z1 - max(z0, 0), t), dep); w2 = rect(mm, dep, z1 - max(z0, 0), t)
                m.quad(a(e, z0), a(e, z0, dep), a(e, z1, dep), a(e, z1), w2); m.quad(a(g, z0, dep), a(g, z0), a(g, z1), a(g, z1, dep), w2); wn = t.choice(WIN[:5]); c = e + (g - e) * t.uniform(.1, .35)
                if z0 < 0: back.panel(m, c, c + .95, .08, 2.15, rect(t.choice(["door1", "door3"])), dep + .04)
                elif c + A[wn]["w"] < g: back.panel(m, c, c + A[wn]["w"], z0 + .9, z0 + .9 + A[wn]["h"], rect(wn), dep + .04)
            m.quad(a(e - .1, h - .02, dep + .1), a(g + .1, h - .02, dep + .1), a(g + .1, h + .35), a(e - .1, h + .35), rect(t.choice(IRONS), g - e, dep, t)); tr = rect("iron_rust", dep, .35, t); m.tri(a(e, h), a(e, h, dep), a(e, h + .33), tr[:3]); m.tri(a(g, h, dep), a(g, h), a(g, h + .33), tr[:3])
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
    if mounts is not None: worn(name, mounts, x0, x1, yf, yb, top, not cn and not s.get("club") and "neon" not in s and not s.get("glass"), jovi)
    if cn:
        if jovi is not None: back.panel(m, jovi, jovi + 4.6, .45, 1.81, rect("tag1"), .025)
        eskina(m, s, lod, X0, X1, yf, yb, over, top, rnd("eskina"), mount); return finish(m, name, mounts)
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
    if "board" in s:   # an agency or a school upstairs, one long board under its windows
        w = min(6.4, full * .42); h = w * A[s["board"]]["h"] / A[s["board"]]["w"]; e = .5 if s["seed"] % 2 else full - w - .5; z = GROUND + FLOOR - .42; o = .3 + (out if b1 > b0 else 0)
        fr.box(m, e, e + w, z, z + h, o, rect(s["board"]), rect("steel"), True) if lod < 2 else fr.panel(m, e, e + w, z, z + h, rect(s["board"]), .12)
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
            roof(m, a - .4, b + .4, c - .6, d + .3, hi + .1, lo - .02, s, r, lod)
            if lod == 0: washing(m, lambda u, v: (x0 + u, yf + 1.6, v), .5, min(full - .5, 6.5), top + 2.0, rnd("roofline"), True)
            tank(x1 - 1.4, yf + 1.75, top); mount("antenna", a + .6, d - .5, lo)
            if full > 9: mount("hvac", x1 - full * .12, yb - 7.5, top)
    else:
        ph = 1.7 if kind == "warehouse" else .9   # a false front hides the iron roof from the street
        fr.panel(m, 0, full, top, top + ph, rect(paint, full, ph, r)); Side((x1, yf + .2), (x0, yf + .2)).panel(m, 0, full, top - .1, top + ph, rect("concrete", 3, ph, r)); m.quad((x0, yf, top + ph), (x1, yf, top + ph), (x1, yf + .2, top + ph), (x0, yf + .2, top + ph), rect("trim"))
        for x, flip in ((x0, 1), (x1, 0)): q = [(x, yf, top), (x, yf + .2, top), (x, yf + .2, top + ph), (x, yf, top + ph)]; m.quad(*(q[::-1] if flip else q), rect("concrete", .2, ph, r))
        if kind == "iron":
            hi, lo = top + .75, top + .1; ye = yb + .35
            for p, q, y in ([(x0, x1, ye)] if not wx else [(x0, wx[0], ye), (wx[0], wx[1], wx[2]), (wx[1], x1, ye)]): roof(m, p, q, yf + .2, y, hi, hi + (lo - hi) * (y - yf - .2) / (ye - yf - .2), s, r, lod)
            for x, flip in ((x0, 1), (x1, 0)): q = [(x, yf + .2, top), (x, yb, top), (x, yb, lo + .01), (x, yf + .2, hi)]; m.quad(*(q[::-1] if flip else q), rect("block", 3, .7, r))
            mount("antenna", x0 + 1, yb - 2, top + .3)
        else:
            rise = 1.5; mid = (x0 + x1) / 2; n = round((yb - yf) / 6) if lod == 0 else 1; cols = max(1, round(full / 8)) if lod == 0 else 1
            for q in range(n):
                c, d = yf + .2 + (yb + .3 - yf - .2) * q / n, yf + .2 + (yb + .3 - yf - .2) * (q + 1) / n
                for k in range(cols):   # sheet by sheet on both slopes
                    u, v = k / cols, (k + 1) / cols; at = lambda side, t, y: (side + (mid - side) * t, y, top + .05 + (rise - .05) * t)
                    m.quad(at(x1, u, c), at(x1, u, d), at(x1, v, d), at(x1, v, c), rect(sheet(s, r), d - c, full / 2 / cols, r)); m.quad(at(x0, u, d), at(x0, u, c), at(x0, v, c), at(x0, v, d), rect(sheet(s, r), d - c, full / 2 / cols, r))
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
    return finish(m, name, mounts)


def roof(m, x0, x1, y0, y1, hi, lo, s, r, lod):
    n = max(1, round((x1 - x0) / 3)) if lod == 0 else 1; k = max(1, round((y1 - y0) / 5)) if lod == 0 else 1; z = lambda y: hi + (lo - hi) * (y - y0) / (y1 - y0)
    for i in range(n):
        for j in range(k):
            a, b, c, d = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n, y0 + (y1 - y0) * j / k, y0 + (y1 - y0) * (j + 1) / k; m.quad((a, c, z(c)), (b, c, z(c)), (b, d, z(d)), (a, d, z(d)), rect(sheet(s, r), b - a, d - c, r))
            if lod == 0: m.quad((a, d, z(d) - .05), (b, d, z(d) - .05), (b, c, z(c) - .05), (a, c, z(c) - .05), rect("dark"))   # sheet by sheet, so it bends with the top

# ── Backyards ──
# What people put up behind such a building, on a lot of its own right behind it: the mod joins the two, so one front can stand on lots of three, four
# or five cells. The back of a block is then straight in one place and all over in another.
# kind: wall = a yard behind a straight block wall; row = rental rooms along the back; wing = the building grew down one side; steps = shacks, each as far as
# money went; bits = a lean-to or two and the rest left open; park = parking with a tin carport, dumpsters and cars that will never drive again
Y = {}
for _k, (_w, _d, _kind) in enumerate([(1, 1, "wall"), (1, 1, "steps"), (1, 1, "bits"), (2, 1, "wall"), (2, 1, "steps"), (2, 1, "bits"), (3, 1, "wall"), (3, 1, "steps"),
                                      (1, 2, "wall"), (1, 2, "wing"), (1, 2, "steps"), (1, 2, "bits"), (2, 2, "row"), (2, 2, "wing"), (2, 2, "steps"), (2, 2, "bits"), (3, 2, "row"), (3, 2, "steps"), (3, 2, "wing"),
                                      (1, 3, "wing"), (1, 3, "steps"), (1, 3, "row"), (2, 3, "row"), (2, 3, "steps"), (2, 3, "wing"), (3, 3, "steps"), (3, 3, "row"),
                                      (1, 1, "park"), (2, 1, "park"), (3, 1, "park"), (1, 2, "park"), (2, 2, "park"), (2, 2, "park"), (3, 2, "park"), (1, 3, "park"), (2, 3, "park"), (3, 3, "park")], 1): Y[f"KLYLikod{_k:02}"] = dict(w=_w, d=_d, kind=_kind, seed=5000 + 53 * _k)
RAW = ["block", "block", "concrete", "p_grey", "iron_rust", "iron_brown", "p_mint", "p_pink", "p_cream", "f_sky", "f_lime"]


def vehicle(m, kind, x, y, turn, colour, lod):
    """Parked for good, or nearly: a few boxes. Junk cars and dumpsters are the game's own."""
    if lod == 2: return
    c, q = math.cos(turn), math.sin(turn); g = lambda u, v, z: (x + u * c - v * q, y + u * q + v * c, z); body, glass, tyre = rect(colour), rect("dark"), rect("wire")
    def hull(u0, u1, v0, v1, z0, z1, side, top, iu=0., i0=0., i1=0.):   # a box whose top is drawn in: iu at the sides, i0 at the front, i1 at the back
        a = [g(u0, v0, z0), g(u1, v0, z0), g(u1, v1, z0), g(u0, v1, z0)]; b = [g(u0 + iu, v0 + i0, z1), g(u1 - iu, v0 + i0, z1), g(u1 - iu, v1 - i1, z1), g(u0 + iu, v1 - i1, z1)]
        [m.quad(a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i], side) for i in range(4)]; m.quad(*b, top)
    w, l = {"car": (.84, 2.1), "van": (.86, 2.2), "jeepney": (.98, 3.1), "tricycle": (.75, 1.1)}[kind]
    for v in (-l * .62, l * .62): hull(-w - .02, w + .02, v - .32, v + .32, .02, .64, tyre, tyre)
    if kind == "car": hull(-w, w, -l, l, .3, .84, body, body, .03, .06, .06); hull(-w + .06, w - .06, -l * .42, l * .72, .84, 1.42, glass, body, .16, .55, .45)
    elif kind == "van": hull(-w, w, -l, l, .3, 1.0, body, body, 0, .1, 0); hull(-w, w, -l + .1, l, 1.0, 1.5, glass, body, .06, .5, .06); hull(-w + .06, w - .06, -l + .6, l - .06, 1.5, 1.85, body, body, .06, .1, .04)
    elif kind == "jeepney": hull(-w + .2, w - .2, -l, -l + 1.2, .35, 1.25, rect("steel"), rect("steel"), .04, .06, 0); hull(-w, w, -l + 1.2, l, .4, 1.25, body, body); hull(-w + .02, w - .02, -l + 1.25, l, 1.25, 1.8, glass, body); hull(-w, w, -l + 1.0, l + .15, 1.8, 2.1, rect("yellow"), rect("steel"), .06, .1, .06)
    else: hull(-w, .1, -l * .7, l * .8, .3, 1.0, body, body, .02, .2, 0); hull(-w, .1, -l * .5, l * .8, 1.0, 1.5, glass, body); hull(-w - .05, .15, -l * .7, l * .85, 1.5, 1.62, body, body); hull(.3, .52, -l * .9, l, .3, .9, glass, glass, .02, .2, .1)


def backyard(name, lod, mounts=None):
    """Drawn like the buildings, back towards +y. Its front edge is the back edge of the building's lot."""
    s = Y[name]; m = Mesh(); W, D = s["w"] * CELL, s["d"] * CELL; X0, X1, Y0, Y1 = -W / 2 + .05, W / 2 - .05, -D / 2, D / 2 - .1; kind = s["kind"]; plan = random.Random(f"{s['seed']}plan"); r = random.Random(f"{s['seed']}tex{0}")
    mount = lambda k, x, y, z, turn=0, **q: mounts.append(dict(kind=k, x=round(x, 2), y=round(y, 2), z=round(z, 2), turn=turn, **q)) if mounts is not None else None
    def wall(a, b, z0, za, mat, zb=None, out=0.):   # za, zb: height at either end
        sd = Side(a, b); zb = za if zb is None else zb; n = max(1, math.ceil(sd.len / A[mat]["w"] - .15)) if lod == 0 else 1
        for q in range(n):
            u, v = sd.len * q / n, sd.len * (q + 1) / n; h = lambda e: za + (zb - za) * e / sd.len; m.quad(sd.at(u, z0, out), sd.at(v, z0, out), sd.at(v, h(v), out), sd.at(u, h(u), out), rect(mat, v - u, max(za, zb) - max(0, z0), r))
        return sd
    def fence(a, b, h, mat, gate=False):   # seen from both sides, with a top
        sd = wall(a, b, -.4, h, mat); wall(b, a, -.4, h, mat, out=.14)
        if lod < 2: m.quad(sd.at(0, h), sd.at(sd.len, h), sd.at(sd.len, h, -.14), sd.at(0, h, -.14), rect("concrete", 3, .15, r))
        if gate and lod < 2: c = sd.len * plan.uniform(.2, .7); sd.panel(m, c, c + 1.0, .05, 2.05, rect("door3"), .03); q = Side(b, a); q.panel(m, sd.len - c - 1.0, sd.len - c, .05, 2.05, rect("door3"), .17)
        return sd
    def pad(x0, x1, y0, y1, z=.07): flat(m, x0, x1, y0, y1, z, "concrete", r) if lod < 2 else None
    def shack(x0, x1, y0, y1, h, storeys=1, door="f", slope="b", mats=None, skew=0.):
        """One room deep, a tin roof on top. slope: the side its roof falls to. skew: how far its right back corner sticks out."""
        t = random.Random(f"{s['seed']}{round(x0, 1)}{round(y0, 1)}"); c = [(x0, y0), (x1, y0), (x1, y1 + skew), (x0, y1)]; lo, hi = h - .45, h + .25; z = {"b": (hi, hi, lo, lo), "f": (lo, lo, hi, hi), "l": (lo, hi, hi, lo), "r": (hi, lo, lo, hi)}[slope]
        fl = [-.4] + [h * (k + 1) / storeys for k in range(storeys - 1)]; mats = mats or [t.choice(RAW) for _ in range(storeys)]
        for k in range(storeys):
            for f, (i, j) in enumerate(((0, 1), (1, 2), (2, 3), (3, 0))):
                last = k == storeys - 1; mat = mats[k] if lod == 2 or f % 2 == 0 or t.random() < .6 else t.choice(RAW[:6]); sd = wall(c[i], c[j], fl[k], z[i] if last else fl[k + 1], mat, z[j] if last else None)
                if lod == 2 or sd.len < 1.5: continue
                zz = max(0, fl[k]); side = "frbl"[f]; wn = t.choice(WIN[:5] + ["wgrill"]); e = sd.len * t.uniform(.12, .3)
                if side == door and k == 0: sd.panel(m, e, e + .95, .08, 2.1, rect(t.choice(["door1", "door3", "door4"])), .04); e += 1.3
                if e + A[wn]["w"] < sd.len - .1 and (side == door or t.random() < (.75 if side in "fb" else .35)): sd.panel(m, e, e + A[wn]["w"], zz + 1.0, min(zz + 1.0 + A[wn]["h"], zz + h / storeys - .5), rect(wn), .04)
        o = .28; q = [(x0 - o, y0 - o, z[0]), (x1 + o, y0 - o, z[1]), (x1 + o, y1 + skew + o, z[2]), (x0 - o, y1 + o, z[3])]; q = [(max(-W / 2, min(W / 2, a)), b, c2 + .04) for a, b, c2 in q]; n = max(1, round((x1 - x0) / 2.6)) if lod == 0 else 1; mix = lambda a, b, k: tuple(a[i] + (b[i] - a[i]) * k for i in range(3)); main = t.choice(IRONS)
        for k in range(n):
            u, v = k / n, (k + 1) / n; g = [mix(q[0], q[1], u), mix(q[0], q[1], v), mix(q[3], q[2], v), mix(q[3], q[2], u)]; m.quad(*g, rect(main if t.random() < .7 else t.choice(IRONS), (x1 - x0) / n, y1 - y0, t))
        if lod < 2: m.quad(*[(a, b, c2 - .05) for a, b, c2 in (q[1], q[0], q[3], q[2])], rect("dark"))
        if lod == 0 and t.random() < .8:   # tyres and hollow blocks keep the roof down
            for _ in range(t.choice([1, 2, 3])): p = mix(mix(q[0], q[1], .5), mix(q[3], q[2], .5), t.uniform(.1, .9)); p = (x0 + (x1 - x0) * t.uniform(.2, .8), p[1], 0); kx, ky = (p[0] - x0) / (x1 - x0), (p[1] - y0) / (y1 - y0); zz = mix(mix(q[0], q[1], kx), mix(q[3], q[2], kx), ky)[2]; block(m, p[0] - .22, p[0] + .22, p[1] - .12, p[1] + .12, zz - .1, zz + .16, rect("dark"), rect("block", .4, .2, t))
        return h
    def line(x0, x1, y, z, tag):
        if x1 - x0 > 8.5: g = random.Random(f"{s['seed']}{tag}cut"); w = g.uniform(5, 8.5); x0 += g.uniform(0, x1 - x0 - w); x1 = x0 + w
        if lod == 0 and x1 - x0 > 1.6: washing(m, lambda u, v: (u, y, v), x0, x1, z, random.Random(f"{s['seed']}{tag}"), True); [block(m, x - .04, x + .04, y - .04, y + .04, 0, z + .1, rect("trim")) for x in (x0, x1)]
    def drums(x, y, n=2):
        if lod == 0: [cylinder(m, x + .5 * k, y + .12 * (k % 2), .23, .05, .85, rect("tank" if k % 2 else "blue")) for k in range(n)]
    def green(x, y, w=2.2):
        if lod < 2: both_sides(m, (x, y, .05), (x + w, y, .05), (x + w, y, .05 + w * .38), (x, y, .05 + w * .38), rect("plants"))
    def jovi(a, b, out, x=None):   # that name again, on the same wall as the other tags
        sd = Side(a, b)
        if lod < 2 and sd.len > 5: e = (sd.len - 4.6) * (plan.uniform(.1, .9) if x is None else x); sd.panel(m, e, e + 4.6, .3, 1.66, rect("tag_block"), out)
    worn_ = lambda k, x, y, z, turn, w, h: mount("decal_" + k, x, y, z, turn, w=round(w, 1), h=round(h, 1))
    if kind == "wall":
        pad(X0, X1, Y0, Y1); h = plan.uniform(2.0, 2.5); mat = plan.choice(["block", "concrete", "block"]); fence((X1, Y1), (X0, Y1), h, mat, True); fence((X1, Y0), (X1, Y1), h - .2, "block"); fence((X0, Y1), (X0, Y0), h - .1, plan.choice(["block", "iron_rust", "p_grey"]))
        jovi((X1, Y1), (X0, Y1), .02)
        left = plan.random() < .5; w = min(3.6, W * .42); dp = min(3.4, D * .5); a = X0 + .15 if left else X1 - .15 - w; shack(a, a + w, Y1 - .2 - dp, Y1 - .2, 2.7, door="f", slope="f")
        b0, b1 = (a + w + .4, X1 - .5) if left else (X0 + .5, a - .4); line(b0, b1, Y1 - 1.6, 2.1, "l1"); line(b0, b1, Y1 - 3.4, 2.1, "l2"); D > 9 and line(X0 + .6, X1 - .6, Y0 + 2.6, 2.1, "l3"); drums(b0 + .2, Y0 + 1.0, 3); green((b0 + b1) / 2 - 1, Y1 - .4)
        worn_("tag", (X0 + X1) / 2, Y1, 1.5, 180, W + .3, 4.4); worn_("crack", X1 if left else X0, (Y0 + Y1) / 2, 1.2, 90 if left else -90, D + 2.2, 5.2); plan.random() < .5 and worn_("vine", plan.uniform(X0 + 1.2, X1 - 1.2), Y1, .6, 180, 2.2, 5.2)
        mount("light_alley", (b0 + b1) / 2, Y1 - 2.4, 2.6); D > 9 and mount("junk_pile", b1 - 1.2, Y0 + 2.0, .06, plan.uniform(0, 90))
    elif kind == "row":
        jovi((X1, Y1), (X0, Y1), .03); n = s["w"] * 2; st = plan.choice([1, 2]) if s["d"] > 1 else 1; dp = 4.2; y0 = Y1 - dp; w = (X1 - X0) / n; h = 2.75 * st; mats = [plan.choice(["p_mint", "p_cream", "block", "f_sky"]) for _ in range(st)]; pad(X0, X1, Y0, Y1)
        for k in range(n): shack(X0 + w * k, X0 + w * (k + 1), y0, Y1, h, st, "f", "b", mats if plan.random() < .8 else None)
        if st > 1:   # the walk along the upper rooms, and the stairs to it
            sd = Side((X0, y0), (X1, y0)); z0 = 2.75; sd.box(m, 0, sd.len, z0 - .14, z0, 1.1, rect("concrete", 4, .15, r), rect("concrete", 4, 1, r), True) if lod < 2 else sd.panel(m, 0, sd.len, z0 - .14, z0, rect("concrete", 4, .2, r), 1.1)
            if lod < 2:
                k = max(1, round(sd.len / 4)); [both_sides(m, sd.at(sd.len * q / k, z0, 1.05), sd.at(sd.len * (q + 1) / k, z0, 1.05), sd.at(sd.len * (q + 1) / k, z0 + .9, 1.05), sd.at(sd.len * q / k, z0 + .9, 1.05), rect("wgrill")) for q in range(k)]
                a = (X0 + .1, y0 - 1.1); m.quad((a[0], a[1] - 3.2, 0), (a[0] + .9, a[1] - 3.2, 0), (a[0] + .9, a[1], z0), (a[0], a[1], z0), rect("concrete", .9, 4, r)); m.quad((a[0] + .9, a[1] - 3.2, -.2), (a[0], a[1] - 3.2, -.2), (a[0], a[1], z0 - .2), (a[0] + .9, a[1], z0 - .2), rect("dark"))
                for e in (.6, sd.len / 2, sd.len - .6): x, y, _ = sd.at(e, 0, 1.0); block(m, x - .07, x + .07, y - .07, y + .07, -.2, z0 - .14, rect("trim"))
            line(X0 + 1.4, X1 - .4, y0 - .9, z0 + 2.0, "up")
        yy = Y0 + 1.2
        while yy < y0 - 2.4: line(X0 + (1.4 if st > 1 else .5), X1 - .5, yy, 2.1, f"l{yy:.0f}"); yy += plan.uniform(1.8, 3.4)
        drums(X1 - 1.6, y0 - 1.8, 3); lod < 2 and fence((X1, Y0 + 1), (X1, y0), 1.9, plan.choice(["iron_rust", "block"])); worn_("tag", (X0 + X1) / 2, Y1, 1.0 if st == 1 else 2.2, 180, W + 2.3, 5.2); worn_("damp", X1, Y1 - dp / 2, h - .8, 90, 5.2, 5.2); mount("light_alley", (X0 + X1) / 2, y0 - 1.5, 2.6); mount("water_tank", X0 + (X1 - X0) * .7, Y0 + 1.6, .1)
    elif kind == "wing":
        left = plan.random() < .5; w = 3.6 if s["w"] == 1 else 4.6; st = plan.choice([2, 2, 3]); a = X0 if left else X1 - w; y = Y0; k = 0; end = Y1 - plan.uniform(0, .6)
        while y < end - 1.6:   # room after room, lower the further back
            d = min(plan.uniform(3.8, 5.2), end - y); d = end - y if end - y - d < 1.8 else d; f = max(1, st - k // (1 if st == 3 else 2)); shack(a, a + w, y, y + d, 2.75 * f + plan.uniform(-.1, .25), f, "l" if not left else "r", plan.choice("lr") if s["d"] > 1 else "b"); y += d; k += 1
        b0, b1 = (a + w + .25, X1) if left else (X0, a - .25); pad(b0, b1, Y0, Y0 + D * .55); yy = Y0 + 1.6; q = 0
        while yy < Y1 - 1: line(b0 + .3, b1 - .3, yy, 2.1, f"w{q}"); yy += plan.uniform(2.2, 3.6); q += 1
        ye = Y0 + D * plan.uniform(.6, .95); fence((b1, ye), (b0, ye), plan.uniform(1.7, 2.2), plan.choice(["iron_rust", "iron_grey", "block"]), True); s["w"] > 1 and shack(*((b1 - 3.2, b1 - .1) if left else (b0 + .1, b0 + 3.2)), Y0 + 2.4, Y0 + 5.2, 2.5, 1, "f", "f"); drums(b0 + .5, ye - .9); green(b0 + .3, ye + .3)
        worn_("tag", X0 if left else X1, Y0 + min(5.2, D / 2), 2.4, -90 if left else 90, min(10.2, D + .3), 5.2); worn_("damp", a + w / 2, end, 2.2, 180, w + .6, 5.2); worn_("vine", X0 if left else X1, Y0 + 1.6, 4.6, -90 if left else 90, 2.2, 5.2); mount("light_alley", (b0 + b1) / 2, ye - 1.6, 2.6)
    elif kind == "park":
        pad(X0, X1, Y0, Y1); left = plan.random() < .5; h = 1.8; mat = plan.choice(["iron_rust", "block", "iron_grey"]); g0 = X0 if left else X1 - 3.6; fence((X1, Y0), (X1, Y1), h, "block"); fence((X0, Y1), (X0, Y0), h, plan.choice(["block", "iron_rust"]))
        for a, b in ((X0, g0), (g0 + 3.6, X1)):   # the way out, to the lane behind: a wide gate that stands open
            if b - a > .4: fence((b, Y1), (a, Y1), h + .2, mat)
        jovi((X0, Y1), (X0, Y0), .02); s["w"] > 1 and jovi((X1, Y1) if left else (g0, Y1), (g0 + 3.6, Y1) if left else (X0, Y1), .02)
        if lod < 2: both_sides(m, (g0 + .1, Y1, .1), (g0 + .25, Y1 - 3.0, .1), (g0 + .25, Y1 - 3.0, 1.9), (g0 + .1, Y1, 1.9), rect("wgrill"))
        n = max(2, int((X1 - X0 - .4) / 2.75)); bw = (X1 - X0 - .4) / n; dy = 5.0 if D > 9 else 4.8; rows = [Y0 + .4] + ([Y1 - .4 - dy] if D > 15 else []); roofed = [1, 0, 0][int(name[-1]) % 3]; left_ = [(k, i) for i in range(len(rows)) for k in range(n) if not (i and g0 - .5 < X0 + .2 + bw * (k + .5) < g0 + 4.1)]
        for i, y in enumerate(rows):
            if lod == 0:
                for k in range(n + 1): x = X0 + .2 + bw * k; m.quad((x - .06, y, .085), (x + .06, y, .085), (x + .06, y + dy, .085), (x - .06, y + dy, .085), rect("trim"))
        if roofed:   # tin on posts over the first row
            a, b, y, o = X0 + .1, X1 - .1 - (W * .45 if s["w"] > 1 else 0), rows[0], .25; k = max(1, round((b - a) / 3)); main = plan.choice(IRONS)
            for q in range(k if lod == 0 else 1):
                u, v = (a + (b - a) * q / k, a + (b - a) * (q + 1) / k) if lod == 0 else (a, b); m.quad((u, y - o, 2.9), (v, y - o, 2.9), (v, y + dy, 2.45), (u, y + dy, 2.45), rect(main if q % 3 else plan.choice(IRONS), v - u, dy, r))
            if lod < 2: m.quad((b, y - o, 2.86), (a, y - o, 2.86), (a, y + dy, 2.41), (b, y + dy, 2.41), rect("dark")); [block(m, x - .06, x + .06, yy - .06, yy + .06, 0, zz, rect("steel")) for x in (a + .1, (a + b) / 2, b - .1) for yy, zz in ((y + .1, 2.8), (y + dy - .2, 2.42))]
        plan.shuffle(left_); junk = 1 if len(left_) < 5 else plan.choice([2, 2, 3]); free = plan.randint(0, 1) if len(left_) > 3 else 0; big = False
        for q, (k, i) in enumerate(left_[:len(left_) - free]):
            x, y = X0 + .2 + bw * (k + .5), rows[i] + dy / 2; tilt = plan.uniform(-.06, .06)
            if q < junk: mount("junk_car", x, y, .06, plan.choice([0, 180]) + plan.uniform(-9, 9))
            else:
                kind_ = plan.choice(["car", "car", "van", "tricycle", "car"] + ([] if big or D < 9 or (roofed and s["w"] == 1) else ["jeepney"] * 2)); big |= kind_ == "jeepney"; vehicle(m, kind_, x, y + ((-.6 if i else .6) if kind_ == "jeepney" else 0), tilt + (math.pi if plan.random() < .5 else 0), plan.choice(["p_white", "red", "navy", "steel", "teal", "p_grey", "yellow" if kind_ == "tricycle" else "dark", "orange" if kind_ == "tricycle" else "trim"]), lod)
        gx = X1 - 1.4 if left else X0 + 1.4; gy = Y1 - 1.0 if D < 15 else (Y0 + Y1) / 2 + .4
        if D > 9: mount("dumpster", gx, gy, .06, 0); s["w"] > 1 and mount("dumpster", gx - 2.4 * (1 if left else -1), gy, .06, plan.uniform(-6, 6)); mount("junk_pile", X0 + W * (.62 if left else .38), gy + .2, .06, plan.uniform(0, 90)); mount("trash_bags", gx + .5, gy - 1.4, .06, 30)
        else: mount("dumpster", gx, Y1 - .95, .06, 0); mount("trash_bags", gx - 1.7 * (1 if left else -1), Y1 - .8, .06, 20)
        worn_("tag", (X0 + (g0 if not left else X1) + (3.6 if left else 0)) / 2, Y1, 1.3, 180, max(0, W - 3.6), 4.4); worn_("tag", X1, Y0 + min(5, D / 2), 1.2, 90, min(10.2, D), 4.4); worn_("tag", X0, Y0 + min(5, D / 2), 1.2, -90, min(10.2, D), 4.4); mount("light_alley", (X0 + X1) / 2, Y0 + D * .62, 2.6)
    else:
        n = max(1, round(W / (4.4 if kind == "steps" else 6.5))) + (kind == "steps" and s["w"] == 1); edge = [X0]
        for k in range(1, n): edge.append(X0 + (X1 - X0) * k / n + plan.uniform(-.7, .7))
        edge.append(X1); order = sorted(range(n), key=lambda _: plan.random()); deep = [0.] * n
        for i, k in enumerate(order): deep[k] = D * ((.98 - .62 * i / max(1, n - 1)) * plan.uniform(.9, 1) if kind == "steps" else plan.uniform(.3, .6))
        for k in range(n):
            x0, x1 = edge[k] + (0 if k == 0 else plan.uniform(0, .25)), edge[k + 1] - (0 if k == n - 1 else plan.uniform(0, .25)); y = Y0; end = Y0 + max(2.4, deep[k]); q = 0; x1 -= plan.uniform(.6, 2.2) if kind == "bits" and x1 - x0 > 5 else 0
            pad(x0, x1, Y0, min(Y1, end + .5))
            while y < end - .9:
                if q and plan.random() < .35 and end - y > 4.2: line(x0 + .2, x1 - .2, y + 1.1, 2.1, f"s{k}{q}"); y += 2.2; continue   # a gap to hang the washing in
                d = min(plan.uniform(2.8, 4.6), end - y); d = end - y if end - y - d < 1.6 else d; f = 2 if plan.random() < (.5 if q == 0 else .25) else 1; sk = plan.uniform(-.5, .5) if y + d < Y1 - .8 else plan.uniform(-.6, 0); wn = plan.uniform(0, .5); shack(x0 + (wn if k % 2 else 0), x1 - (0 if k % 2 else wn), y, y + d - max(0, sk), plan.uniform(2.4, 2.9) * f, f, "b" if y + d >= end - .1 else plan.choice("lr"), plan.choice("bbflr"), skew=sk); y += d + plan.choice([0, 0, .15]); q += 1
            if k in order[:2] or n == 1: worn_(plan.choice(["tag", "damp", "crack"]) if s["w"] > 1 else "damp", (x0 + x1) / 2, end, 1.8, 180, x1 - x0 + 1.2, 4.4)
            if end < Y1 - 5.4 and x1 - x0 > 3: junk = plan.choice(["junk_car", "junk_pile", "dumpster", None]); junk and mount(junk, (x0 + x1) / 2, end + (3.2 if junk == "junk_car" else 2), .02, plan.uniform(-25, 25))
            if lod == 0 and end < Y1 - 2.5 and plan.random() < .8: (green if plan.random() < .5 else drums)(x0 + .4, end + .7)
        worn_("tag", X1, Y0 + 3.0, 1.9, 90, min(8.2, D * .9), 4.4); worn_("tag", X0, Y0 + 3.0, 1.9, -90, min(8.2, D * .9), 4.4); mount("light_alley", edge[1] if n > 1 else 0, Y0 + 1.0 if n > 1 else Y0 + deep[0] + .8, 2.6)
    evening(m, s["seed"]); return m


def to_object(m, name, scale=100):
    me = bpy.data.meshes.new(name); me.from_pydata([(x * scale, y * scale, z * scale) for x, y, z in m.v], [], m.f); layer = me.uv_layers.new(name="UVMap")
    for i, uv in enumerate(m.uv): layer.data[i].uv = uv
    me.materials.append(bpy.data.materials.get("KLYAtlas") or bpy.data.materials.new("KLYAtlas")); me.update(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o


def main(out):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.unit_settings.scale_length = .01; report = []; every = {}
    for name, s in [*P.items(), *Y.items()]:
        file = f"{name}_{s['w']}x{s['d']}"; os.makedirs(f"{out}/{file}", exist_ok=True); counts = []; mounts = []
        for lod in range(3):
            m = (building if name in P else backyard)(name, lod, mounts if lod == 0 else None); o = to_object(m, file + (f"_LOD{lod}" if lod else "")); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
            bpy.ops.export_scene.fbx(filepath=f"{out}/{file}/{o.name}.fbx", use_selection=True, axis_forward="-Z", axis_up="Y", bake_space_transform=True, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", object_types={"MESH"}, use_triangles=True, mesh_smooth_type="FACE", use_tspace=False, bake_anim=False, path_mode="STRIP")
            counts.append(m.tris); size = [round(max(p[k] for p in m.v) - min(p[k] for p in m.v), 1) for k in range(3)] if lod == 0 else size; bpy.data.objects.remove(o)
        json.dump({"sharedAssets": {f"*{{Model}}/_{k}Map": f"../KLYAtlas/KLYAtlas_{f}.png" for k, f in (("BaseColor", "BaseColor"), ("Normal", "Normal"), ("Mask", "MaskMap"))} | {"*{Model}/_Emissive": "../KLYAtlas/KLYAtlas_Emissive.png"}}, open(f"{out}/{file}/settings.json", "w"), indent=2); every[file] = mounts
        report.append(dict(name=file, floors=s.get("floors", 0), lod0=counts[0], lod1=counts[1], lod2=counts[2], size=size, mounts=len(mounts))); print("%-20s %d fl  %5d %5d %4d  %s  %d mounts" % (file, s.get("floors", 0), *counts, size, len(mounts)))
    os.makedirs(f"{out}/KLYAtlas", exist_ok=True); [shutil.copy(f"{HERE}/atlas/KLYAtlas_{t}.png", f"{out}/KLYAtlas/") for t in ("BaseColor", "Normal", "MaskMap", "Emissive")]; json.dump(report, open(f"{out}/../docs/triangles.json", "w"), indent=1); json.dump(every, open(f"{out}/../docs/mounts.json", "w"), indent=1)


if __name__ == "__main__": main(os.path.abspath(sys.argv[1]))
