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
B("KLYHotel02", 3, 2, 5, "p_white", [("shop_hotel", "sign_shoge"), ("shop_hotel", None), ("shop_spa", "sign_happyland")], top="deck", blade="blade_hotel", band="red", high=("board_malabanan", 3))
B("KLYHotel03", 2, 2, 4, "p_yellow", [("shop_hotel", "sign_newyork"), ("shop_adobo", "sign_adobo")], top="penthouse", blade="blade_hotel", high=("board_malabanan", 3))
B("KLYMasahe02", 1, 2, 3, "p_mint", [("shop_spa", "sign_boys")], top="iron", ads=["ad_cash"])
B("KLYMasahe03", 1, 2, 4, "p_cream", [("shop_spa", "sign_there")], top="deck", balcony=[2], ads=["ad_load"])
B("KLYMasahe04", 1, 2, 3, "p_pink", [("shop_spa", "sign_happyland")], top="penthouse", ads=["ad_load"])
B("KLYMasahe05", 1, 2, 4, "p_grey", [("shop_spa", "sign_wakasan")], top="deck", balcony=[2, 3], ads=["ad_cash"])
# Sound systems, electronics, guitars.
B("KLYTunog01", 1, 2, 3, "p_brick", [("shop_sound", "sign_raon")], top="iron", ads=["ad_load"])
B("KLYTunog02", 2, 2, 3, "p_cream", [("shop_sound", "sign_boyet"), ("shop_sound", "sign_ligaya")], top="deck", ads=["ad_wide2"])
B("KLYTunog03", 2, 2, 4, "p_blue", [("shop_sound", "sign_makati"), ("shop_music", None)], top="penthouse", balcony=[2])
B("KLYTunog04", 1, 2, 4, "p_mint", [("shop_music", "sign_andeng")], top="deck", balcony=[3], ads=["ad_cash"])
# Old Manila, in the spirit of the hotels, trading houses and customs halls around Luneta, Escolta, Binondo and Intramuros; none of them is a real one.
B("KLYLuma01", 3, 2, 6, "f_butter", [("shop_hotel", "sign_kahapon"), ("shop_hotel", None), ("shop_adobo", "sign_adobo")], top="deck", luma="belle")
B("KLYLuma06", 3, 2, 5, "aged", [("shop_adobo", "sign_adobo"), ("shop_utangnaman", "sign_utangnaman"), ("shop_music", "sign_andeng")], top="deck", luma="bank")
B("KLYLuma02", 3, 2, 3, "stone", [("shop_music", "sign_andeng"), ("shop_botika", "sign_botika"), ("shop_utang", "sign_utang")], top="deck", luma="stone")
B("KLYLuma03", 2, 2, 4, "f_white", [("shop_fastfood", "sign_fastfood"), ("shop_laba", "sign_laba")], top="deck", luma="balcon")
B("KLYLuma04", 1, 2, 3, "p_pink", [("shop_katim", "sign_katim")], top="deck", luma="balcon")
for _n, _f, _s in (("R", [("shop_botika", "sign_botika"), ("shop_sound", "sign_ligaya")], [("shop_hotel", "sign_newyork"), ("shop_spa", "sign_wakasan")]), ("L", [("shop_sound", "sign_ligaya"), ("shop_botika", "sign_botika")], [("shop_hotel", "sign_newyork"), ("shop_spa", "sign_wakasan")])):
    B("KLYLuma05" + _n, 2, 2, 5, "p_white", _f, side=_s, corner=_n.lower(), top="deck", style="pilar", board="board_typical", plate="plate_malou", tile="t_white")
# Malate, Ermita, Quiapo in the seventies and since. drive: a covered way through for cars, wide enough to reach real parking behind.
B("KLYModerno01", 3, 2, 6, "beige", [("shop_spa", "sign_there"), ("shop_convenience", "sign_convenience")], top="deck", luma="terrace", passage=0, drive=True)
B("KLYModerno02", 3, 2, 6, "p_white", [("shop_spa", "sign_boys"), ("shop_barber", "sign_barber"), ("shop_ukay", "sign_ukay")], top="deck", luma="planter")
B("KLYModerno03", 3, 2, 5, "slate", [("shop_club4", None), ("shop_sound", "sign_makati")], top="deck", luma="frame", passage=1, drive=True)
B("KLYModerno04", 2, 2, 7, "beige", [("shop_hotel", "sign_newyork")], top="deck", luma="fins", passage=1, drive=True)
B("KLYModerno05", 2, 2, 4, "p_white", [("shop_barber", "sign_barber"), ("sari2", "ad_wide3")], top="penthouse", luma="walkup")
B("KLYLuma07", 3, 2, 3, "stone", [("shop_adobo", "sign_adobo"), ("shop_laba", "sign_laba"), ("shop_nena", "sign_nena")], top="deck", luma="stone", passage=1, drive=True, half=True)   # Casa Adobe again: its last arch shared by a small shop and a driveway
BRAND = {"sign_" + n for n in ("kahapon", "raon", "boyet", "makati", "ligaya", "andeng", "anuto", "shoge", "newyork", "boys", "there", "happyland", "wakasan")} | {"sign_masahe"} | {"sign_" + n for n in ("nena", "ratsilog", "meowsilog", "sisig", "katim", "bacon", "laba", "utang", "utangnaman", "adobo", "fastfood", "convenience")}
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

# Billboards on the lower roofs, on the game's own frames: (size, art, x, y from the front, up, turn). "ad" = whatever advertiser the game picks, the rest is in build_boards.py.
# They come on a twin of the building (see build_data.py), which the mod puts up only at crossings and along wide roads. Nothing above four floors: nobody would see it from the street.
# "any" = one of our brands, drawn anew for every building. (size, art, x, y of its feet, height, turn), y and height from the edge of the roof; for "wallhuge" they are where it hangs on the front.
def _roofs():
    one = lambda art, up=0.: [("large", art, 0, 1.15, up, 0)]; big = lambda art: [("huge", art, 0, 2.0, .7, 0)]; wall = lambda art, x, y, z: [("wallhuge", art, x, y, z, 0)]
    q = dict(KLYManok01=one("any"), KLYMart01=one("ad"), KLYTunog02=one("any"), KLYHardware02=one("truth", .95), KLYHardware05=one("ad", .95), KLYHardware07=one("any", .95), KLYBodega03=big("any"), KLYBodega04=big("bridge"), KLYBodega06=big("ad"),
             KLYDisko01=[("tall", "any", -5.2, 5.15, .5, 0), ("large", "any", 7.3, 2.4, .65, 0)], KLYKTV02=[("large", "ad", -1.6, .7, 0, 0)],
             KLYUkay01=wall("any", 0, -8.8, 9.4), KLYPaupahan01=wall("ad", .6, -8.35, 10.0), KLYModerno01=wall("any", -4.6, -8.63, 10.0), KLYModerno03=wall("bridge", 4.6, -7.04, 10.0), KLYTunog03=wall("ad", 0, -8.03, 9.4))
    for n, (r, l, up) in dict(KLYEskina01=(("any", "any"), ("any", "ad"), .9), KLYEskina02=(("ratsilog", "any"), ("any", "any"), 0), KLYEskina03=(("any", "any"), ("any", "ad"), 1.7)).items(): P[n + "R"]["cornerads"], P[n + "L"]["cornerads"] = (*r, up), (*l, up)   # one along each street, at the edge, up over its crown
    for n, v in q.items(): P[n]["roofads"] = v


_roofs()
for _n in ("KLYModerno02", "KLYLuma06"): P[_n]["beams"] = .5   # concrete beams on the roof

# Roofs: one sheet for the whole roof, and what it was patched with later. Dealt out in turn, so that neighbours differ.
ROOFS = [("iron_rust", ("iron_grey", "iron_brown")), ("iron_new", ("iron_grey",)), ("iron_red", ("iron_rust", "iron_grey")), ("iron_blue", ("iron_blue", "iron_grey")), ("iron_brown", ("iron_rust", "iron_tar")), ("iron_green", ("iron_rust", "iron_new")),
         ("iron_grey", ("iron_new", "iron_rust")), ("iron_maroon", ("iron_red", "iron_maroon")), ("iron_tar", ("iron_brown", "iron_grey")), ("iron_cream", ("iron_rust", "iron_cream"))]
for _i, _n in enumerate(n for n, _s in sorted(P.items(), key=lambda q: q[0].startswith(("KLYHotel", "KLYMasahe0", "KLYTunog", "KLYLuma", "KLYModerno")) and q[0] != "KLYMasahe01") if _s["top"] != "deck"): P[_n]["roof"] = _i * 3 % len(ROOFS)
for _i, _n in enumerate(n for _q in range(1, 8) for n in (f"KLYBodega0{_q}", f"KLYHardware0{_q}")): P[_n]["roof"] = (_i * 3 + 2) % len(ROOFS)


# Somebody had money for paint this year, most did not: only the front, the way it is done here. The sides stay as they are.
for _n, _c in dict(KLYTindahan02="f_coral", KLYSilog01="f_sun", KLYManok01="f_white", KLYMart01="f_sky", KLYUkay01="f_lavender", KLYPaupahan02="f_lime", KLYVulca01="f_sky", KLYKanto01="f_coral", KLYMasahe01="f_lime", KLYHotel01="f_sky", KLYTunog02="f_lime", KLYTunog04="f_coral", KLYHotel02="f_white", KLYMasahe04="f_sun", KLYMasahe05="f_lavender", KLYHardware02="f_sun", KLYHardware05="f_sky",
                   KLYBodega03="f_white", KLYBodega06="f_coral", KLYBodega07="f_lavender", KLYEskina01L="f_sky", KLYEskina02R="f_coral", KLYEskina03R="f_white").items(): P[_n]["paint"] = _c


def sheet(s, r, odd=.14): main, others = ROOFS[s["roof"]]; return main if r.random() > odd else r.choice(others)


IRONS = ["iron_grey", "iron_rust", "iron_new", "iron_brown", "iron_red", "iron_tar", "iron_green", "iron_blue"]
WIN = ["win1", "win3", "win5", "win6", "win7", "wslide", "wsteel", "wgrill", "wslide", "wsteel", "hsash", "hsteel", "hsteel2"]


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

    def tub(self, m, x0, x1, z0, z1, depth, front, trim, floor, ground, inside=None, t=.1, ends=True):
        """An open box on the wall: a balcony with a floor to stand on, or a planter with soil in it. floor: how high it is filled, ground: with what. front=None: the caller draws the front."""
        a = self.at; i, j, d = (x0 + t, x1 - t, depth - t) if ends else (x0, x1, depth - t); inside = inside or trim
        if front: self.panel(m, x0, x1, z0, z1, front, depth)
        m.quad(a(x0, z0), a(x1, z0), a(x1, z0, depth), a(x0, z0, depth), trim); m.quad(a(i, floor, d), a(j, floor, d), a(j, floor), a(i, floor), ground)
        m.quad(a(x0, z1, depth), a(x1, z1, depth), a(x1, z1, d), a(x0, z1, d), trim); m.quad(a(j, floor, d), a(i, floor, d), a(i, z1, d), a(j, z1, d), inside)
        if ends:
            m.quad(a(x0, z0), a(x0, z0, depth), a(x0, z1, depth), a(x0, z1), trim); m.quad(a(x1, z0, depth), a(x1, z0), a(x1, z1), a(x1, z1, depth), trim)
            m.quad(a(x0, z1, d), a(i, z1, d), a(i, z1), a(x0, z1), trim); m.quad(a(j, z1, d), a(x1, z1, d), a(x1, z1), a(j, z1), trim)
            m.quad(a(i, floor, d), a(i, floor), a(i, z1), a(i, z1, d), inside); m.quad(a(j, floor), a(j, floor, d), a(j, z1, d), a(j, z1), inside)


def block(m, x0, x1, y0, y1, z0, z1, uv, top=None, faces="frbl"):
    c = {"f": ((x0, y0), (x1, y0)), "r": ((x1, y0), (x1, y1)), "b": ((x1, y1), (x0, y1)), "l": ((x0, y1), (x0, y0))}
    for f in faces: s = Side(*c[f]); s.panel(m, 0, s.len, z0, z1, uv)
    if top: m.quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), top)


def both_sides(m, a, b, c, d, uv, gap=.012):
    """A thin sheet seen from both sides, with a hair of thickness so the two never fight."""
    u, v = [b[i] - a[i] for i in range(3)], [d[i] - a[i] for i in range(3)]; n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); k = gap / (math.sqrt(sum(q * q for q in n)) or 1); w = lambda p: tuple(p[i] - n[i] * k for i in range(3))
    m.quad(a, b, c, d, uv); m.quad(w(b), w(a), w(d), w(c), [uv[1], uv[0], uv[3], uv[2]])


# Letters as strokes of a spray can, in a box one high: how wide, and where the hand goes. Below 1 it goes under the line.
PEN = {"J": (.6, [[(.1, .02), (.62, 0)], [(.42, 0), (.44, .7), (.3, .98), (.08, .9), (.02, .72)]]), "O": (.66, [[(.4, .04), (.12, .2), (.04, .6), (.2, .95), (.46, .9), (.6, .5), (.5, .12), (.3, .05)]]), "N": (.66, [[(.06, 1), (.08, .04)], [(.08, .04), (.5, .96)], [(.5, .96), (.56, 0)]]),
       "B": (.62, [[(.08, 1), (.1, .02)], [(.1, .02), (.44, .06), (.48, .3), (.14, .46)], [(.14, .46), (.52, .58), (.5, .88), (.06, .98)]]), "V": (.6, [[(.02, .04), (.26, .98)], [(.26, .98), (.58, 0)]]), "I": (.26, [[(.12, .06), (.1, .98)]]),
       "b": (.5, [[(.08, 0), (.1, 1)], [(.1, .58), (.32, .42), (.47, .7), (.32, .98), (.1, .92)]]), "o": (.52, [[(.3, .43), (.08, .56), (.08, .88), (.28, 1.), (.47, .82), (.44, .52), (.24, .44)]]), "n": (.52, [[(.08, .44), (.1, 1)], [(.1, .64), (.28, .43), (.43, .54), (.46, 1)]]),
       "j": (.36, [[(.24, .46), (.26, 1.1), (.12, 1.36), (-.08, 1.24)], [(.23, .18), (.25, .26)]]), "v": (.48, [[(.03, .46), (.21, .99)], [(.21, .99), (.45, .42)]]), "i": (.22, [[(.1, .46), (.12, 1)], [(.1, .18), (.12, .26)]])}
WHO = {"jovi": (["JON BON JOVI", "bon jovi", "Bon Jovi", "BON JOVI", "jon bon jovi"], [4, 5, 2, 2, 2])}


def scribble(m, sd, x, z, w, h, out, lod, r, who="jovi"):
    """Somebody keeps writing this name on walls. Straight onto the wall, stroke by stroke, nothing behind it; never twice the same way. x, z: lower left of the place it may take, w x h."""
    if lod == 2: return
    text = r.choices(*WHO[who])[0]; uv = rect(r.choices(["dark", "navy", "red", "blue", "teal", "wire"], [4, 2, 3, 1, 1, 2])[0]); gap = r.uniform(.06, .16); low = 1.36 if "j" in text else 1.
    units = sum(PEN[q][0] + gap if q != " " else .36 for q in text); k = min(w / units, h / low) * r.uniform(.72, 1.); wide = units * k; x0 = x + (w - wide) * r.random(); base = z + (low - 1) * k + (h - low * k) * r.random(); rise = r.uniform(-.05, .09); lean = r.uniform(-.05, .3); pen = max(.022, k * r.uniform(.06, .095)); c = x0
    for q in text:
        if q == " ": c += .36 * k; continue
        up, big = r.uniform(-.06, .06), r.uniform(.9, 1.1)
        for stroke in PEN[q][1]:
            p = [(u + r.uniform(-.02, .02), v + r.uniform(-.02, .02)) for u, v in stroke]; n = 3 if lod == 0 and len(p) > 2 else 1; line = []
            for j in range(len(p) - 1):
                for i in range(n):
                    t = i / n; f = ((-t + 2 * t ** 2 - t ** 3) / 2, (2 - 5 * t ** 2 + 3 * t ** 3) / 2, (t + 4 * t ** 2 - 3 * t ** 3) / 2, (-t ** 2 + t ** 3) / 2); line.append(tuple(sum(a * b[e] for a, b in zip(f, (p[max(0, j - 1)], p[j], p[j + 1], p[min(len(p) - 1, j + 2)]))) for e in (0, 1)))
            line.append(p[-1]); line = [(c + (u * big + (1 - v) * lean) * k, base + (1 - v * big + up) * k + rise * (c - x0)) for u, v in line]; edge = []
            for j, (u, v) in enumerate(line):
                a, b = line[max(0, j - 1)], line[min(len(line) - 1, j + 1)]; d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; g = pen * r.uniform(.42, .56); edge.append(((u - (b[1] - a[1]) / d * g, v + (b[0] - a[0]) / d * g), (u + (b[1] - a[1]) / d * g, v - (b[0] - a[0]) / d * g)))
            a, b = line[0], line[1]; d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; edge.insert(0, tuple((e[0] - (b[0] - a[0]) / d * pen * .4, e[1] - (b[1] - a[1]) / d * pen * .4) for e in edge[0]))
            for (l0, r0), (l1, r1) in zip(edge, edge[1:]): m.quad(sd.at(*r0, out), sd.at(*r1, out), sd.at(*l1, out), sd.at(*l0, out), uv)
            if lod == 0 and r.random() < .14: u, v = min(line, key=lambda e: e[1]); g = pen * .16; e = min(v - .05, r.uniform(.1, .4)); m.quad(sd.at(u - g, v - e, out), sd.at(u + g, v - e, out), sd.at(u + g, v, out), sd.at(u - g, v, out), uv)   # a run of paint
        c += (PEN[q][0] + gap) * k


FACES = json.load(open(f"{HERE}/faces.json")); SPRAY = {"post": [(0, 1, 2), (3, 4, 5)], "beard": [(3, 4, 5), (6, 7, 8)], "che": [(8,), (8,), (9,), (5,)]}   # which cans of the ten in the atlas


def face(m, sd, x, z, h, out, lod, r, who):
    """A stencilled portrait from faces.json, straight on the wall: three flat tones over each other, or one."""
    f = FACES[who]; tones = f["lods"][lod]; col = r.choice(SPRAY[who]); a = A["tag1"]
    for k, (ts, c) in enumerate(zip(tones, col)):
        uv = [(a["u0"] + (a["u1"] - a["u0"]) * (c + .5) / 10, (a["v0"] + a["v1"]) / 2)] * 3
        for t in ts: m.tri(*[sd.at(x + t[i] * h, z + t[i + 1] * h, out + .012 * k) for i in (0, 2, 4)], uv)


def graffiti(m, sd, x, z, w, h, out, lod, r, key, tall, odds=.3):
    """The name on a wall; on some walls (key decides, the same from near and far) somebody also sprayed a face beside it, `tall` high."""
    if lod == 2: return
    q = random.Random("face" + key)
    if q.random() > odds: return scribble(m, sd, x, z, w, h, out, lod, r)
    who = q.choice(sorted(FACES)); wide = FACES[who]["w"] * tall; left = q.random() < .5; face(m, sd, x if left else x + w - wide, z - .05, tall, out + .01, lod, q, who); scribble(m, sd, x + wide + .15 if left else x, z, w - wide - .15, h, out, lod, r)


def grille(m, at, u, v, z0, z1, lod, tex="dark", step=.135, collars=True, mids=True):
    """A railing you can look through: rails, upright bars, a collar on every other bar. at(x, z): the point, x along the railing. From afar fewer and thicker bars."""
    if lod == 2: return m.quad(at(u, z1 - .12), at(v, z1 - .12), at(v, z1), at(u, z1), rect(tex))
    uv = rect(tex); w = .011 if lod == 0 else .024; step = step if lod == 0 else step * 2.6; strip = lambda a, b, c, d, g: both_sides(m, at(a, c), at(b, c), at(b, d), at(a, d), uv, g)
    strip(u, v, z1 - .05, z1, .035); strip(u, v, z0 + .05, z0 + .08, .02)
    if lod == 0 and mids: strip(u, v, z1 - .2, z1 - .178, .018)
    n = max(2, round((v - u) / step))
    for k in range(n + 1):
        x = u + w + (v - u - 2 * w) * k / n; strip(x - w, x + w, z0, z1 - .05, .02)
        if lod == 0 and collars and k % 2: c = z0 + (z1 - z0) * .45; q = [at(x - .045, c), at(x, c - .07), at(x + .045, c), at(x, c + .07)]; both_sides(m, *q, uv, .03)


def balusters(m, sd, u, v, z0, z1, o, lod, tex="plaster"):
    """The same in stone: fat little columns under a rail."""
    uv = rect(tex)
    if lod == 2: return sd.panel(m, u, v, z0, z1, uv, o)
    sd.box(m, u, v, z1 - .14, z1, o + .1, uv, uv, True); back = Side(sd.at(v, 0, o - .1)[:2], sd.at(u, 0, o - .1)[:2]); back.panel(m, 0, v - u, z1 - .14, z1, uv); sd.panel(m, u, v, z0, z0 + .1, uv, o + .1)
    n = max(1, round((v - u) / (.27 if lod == 0 else .54)))
    for k in range(n):
        x = u + (v - u) * (k + .5) / n; e = .065 if lod == 0 else .1
        for a, b, p, q in ((x - e, x + e, .05, .05), (x + e, x + e, .05, -.05), (x + e, x - e, -.05, -.05), (x - e, x - e, -.05, .05)): m.quad(sd.at(a, z0 + .1, o + p), sd.at(b, z0 + .1, o + q), sd.at(b, z1 - .14, o + q), sd.at(a, z1 - .14, o + p), uv)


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


FORWARD = {"bank": .62, "terrace": .95, "planter": .95, "fins": 1.12, "frame": 1.16}   # how far the shop signs stand out where the floors above do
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
    elif style == "pilar":   # white piers all the way up on both streets, a red band and a crowned bay on the corner
        crown = lid + 1.9; [wall(0, U, c, d, paint) for c, d in zip([GROUND, *[f0(z) for z in range(2, fl + 1)]], [*[f0(z) for z in range(2, fl + 1)], lid])]
        levels = [GROUND + .15, *[f0(z) for z in range(2, fl + 1)], crown]; hs = ["hsteel", "hsteel2", "hsteel"]
        for i, (a, b) in enumerate(runs):
            n = max(2, round((b - a) / 2.45)); bw = (b - a) / n
            for z in range(1, fl):
                last = z == fl - 1; lo, hi = f0(z) + (1.25 if z == 1 else .85), f0(z) + (2.5 if not last else 2.35)
                for k in range(n):
                    u = a + bw * k; pic(u + .36, u + bw - .36, lo, hi, rect(hs[(k + z) % 3] if (k * 3 + z) % 5 else "wslide"), .05)
                    if lod == 0 and z > 1: pic(u + .34, u + bw - .34, f0(z) + .06, f0(z) + .62, rect("hpanel"), .05)
                if lod < 2: slab(a, b, lo - .14, lo, .2, "plaster"); slab(a, b, hi + .04, hi + .2, .38 if not last else .2, "plaster")   # a sill, and a thin eyebrow against the sun
                if lod == 0: [put("aircon", *pt(a + bw * (k + .5), .1), f0(z) + .3, 90 * i) for k in range(n) if z > 1 and r.random() < .2]
            if lod < 2:
                for k in range(n + 1):   # piers in two steps, a red block on each
                    u = a + bw * k
                    for c, d in zip(levels[:-1], levels[1:-1]): slab(u - .28, u + .28, c, d if d < f0(fl - 1) + .1 else f0(fl - 1) + .1, .24, "plaster") if c < f0(fl - 1) else None
                    slab(u - .11, u + .11, GROUND + .35, f0(fl - 1) - .5, .36, "plaster"); slab(u - .17, u + .17, f0(fl - 1) - .62, f0(fl - 1) + .16, .46, "terra")
                    if lod == 0: slab(u - .09, u + .09, f0(fl - 1) + .52, lid + .34, .2, "plaster")
            slab(a - .1, b + .1, f0(fl - 1) + .3, f0(fl - 1) + .52, .5, "terra"); slab(a - .1, b + .1, lid - .25, lid + .05, .34, "terra")
            if lod < 2: q = max(1, round((b - a) / 2.6)); [pic(a + (b - a) * k / q, a + (b - a) * (k + 1) / q, lid - .56, lid - .25, rect("hdent"), .16) for k in range(q)]
        for c, d in zip(levels, levels[1:]): slab(P0 - .1, P1 + .1, c, d, .3, "plaster")
        m0, m1 = P0 + arc * .27, P0 + arc * .73
        if lod < 2:   # the corner: slim fins beside a strip of glass, ledges that run round it
            for u in (P0 + .1, P0 + .4, P0 + .7, P1 - .7, P1 - .4, P1 - .1):
                for c, d in zip(levels, levels[1:-1]): slab(u - .08, u + .08, c + .25 * (c < GROUND + 1), min(d, f0(fl - 1) + .5), .5, "plaster") if c < f0(fl - 1) else None
        for z in range(1, fl):
            lo, hi = f0(z) + .7, f0(z) + (2.55 if z < fl - 1 else 2.3); pic(m0, m1, lo, hi, rect(hs[z % 3]), .36)
            if lod < 2: slab(m0 - .12, m1 + .12, lo - .16, lo, .62, "plaster"); slab(m0 - .12, m1 + .12, hi, hi + .14, .75, "terra" if z == fl - 2 else "plaster"); lod == 0 and z > 1 and pic(m0, m1, f0(z) - .28, f0(z) + .5, rect("hpanel", 2.2, .8, r), .36)
        if lod < 2:   # its crown, in steps, with a mast
            for u0, u1 in ((P0 + arc * .1, m0 - .08), (m1 + .08, P1 - arc * .1)): [slab(u0, u1, c, d, .58, "terra") for c, d in ((f0(fl - 1) + .7, f0(fl)), (f0(fl), lid + .5))]
            slab(P0 + arc * .1, P1 - arc * .1, lid + .1, lid + .5, .6, "terra"); [pic(P0 + arc * q, P0 + arc * (q + .2), lid + .72, lid + 1.32, rect("breeze"), .36) for q in (.15, .4, .65)]
            if lod == 0:
                for k in range(7): u = P0 + arc * (.08 + .14 * k); h = (.18, .3, .45, .75, .45, .3, .18)[k]; slab(u - .1, u + .1, crown + .05, crown + .05 + h, .42, "terra")
                x, y = pt(P0 + arc / 2, -.1); q = [(x - .04, y - .04), (x + .04, y - .04), (x + .04, y + .04), (x - .04, y + .04)]; [quad((*q[k], crown), (*q[(k + 1) % 4], crown), (*q[(k + 1) % 4], crown + 4), (*q[k], crown + 4), rect("steel")) for k in range(4)]
        slab(P0 - .25, P1 + .25, crown - .3, crown + .05, .6, "terra")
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
        w3 = 5.7; h = w3 * A[s["board"]]["h"] / A[s["board"]]["w"]; z = GROUND + (.72 if style == "ribbon" else 1.12 if style == "grid" else .5 if style == "pilar" else .98); slab(U - w3 - .5, U - .5, z + (FLOOR - 1.6 if style == "ribbon" else 0), z + (FLOOR - 1.6 if style == "ribbon" else 0) + h, .3, s["board"], .45 if style == "ribbon" else .62, True)
    # ── roof ──
    c = (X1 - RC, yf + RC); quad((X0, yf, top), (X1 - RC, yf, top), (X1 - RC, yb, top), (X0, yb, top), rect("concrete", 4, 4, r)); quad((X1 - RC, yf + RC, top), (X1, yf + RC, top), (X1, yb, top), (X1 - RC, yb, top), rect("concrete", 3, 4, r))
    for u, v in zip(stops, stops[1:]): tri((*c, top), (*pt(u), top), (*pt(v), top), rect("concrete", 1, 1, r))
    if lod < 2:   # the inside of the parapet, and its coping
        for a, b, h in ((0, P0, lid), (P0, P1, crown), (P1, U, lid)):
            o = .45 if style == "ribbon" else .75 if style == "grid" and (a, b) == (P0, P1) else .3 if style == "pilar" and (a, b) == (P0, P1) else 0.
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
    if "cornerads" in s:
        front, side, up = s["cornerads"]
        for art, x, y, turn in ((front, X1 - 8.9, yf + 1.31, 0), (side, X1 - 1.65, min(yf + 8.9, yb - 4.7), 90)):   # clear of the round corner
            put(f"billboard_large_{art}", x, y, top + up, turn); e, f = (1, 0) if turn == 0 else (0, 1)
            at = lambda u, v: (x + u * e - v * f, y + u * f + v * e)   # along the board, and back from it
            for u in (-3.75, 0, 3.75) if up and lod < 2 else ():   # beams under its feet
                q = [at(u - .2, -.45), at(u + .2, -.45), at(u + .2, 2.9), at(u - .2, 2.9)]; [quad((*q[i], top), (*q[(i + 1) % 4], top), (*q[(i + 1) % 4], top + up), (*q[i], top + up), rect("concrete", 3, .8, r)) for i in range(4)]; quad(*((*c, top + up) for c in q), rect("concrete", 3, .4, r))


def luma(m, s, lod, fr, full, top, r, mount):
    """The front of an old Manila building from the first floor up. fr: its Side, full: its width."""
    kind, fl = s["luma"], s["floors"]; f0 = lambda z: GROUND + FLOOR * (z - 1); white = rect("plaster"); near = lod < 2
    def wall(a, b, z0, z1, mat, o=0.):
        n = min(12, max(1, round((b - a) / max(2., A[mat]["w"])))) if lod == 0 else 2 if b - a > 9 and near else 1; zs = sorted({z0, z1, *[f0(k) for k in range(1, fl + 1) if near and z0 + .5 < f0(k) < z1 - .5]})   # floor by floor: these walls are not quite flat
        for c, d in zip(zs, zs[1:]): [fr.panel(m, a + (b - a) * q / n, a + (b - a) * (q + 1) / n, c, d, rect(mat, (b - a) / n, d - c, r), o) for q in range(n)]
    def ledge(a, b, z, h=.2, d=.3, o=0., mat="plaster"):
        if old and mat == "plaster": mat = "aged"
        if near: fr.box(m, a, b, z, z + h, o + d, rect(mat), rect(mat), True)
        else: fr.panel(m, a, b, z, z + h, rect(mat), o + d * .5)
    old = kind in ("bank", "belle"); white = rect("aged", 1.2, 1.0, random.Random(3)) if old else white; lime = lambda w, h: rect("aged", w, h, r) if old else white
    def arch(c, z, R, o=0., fan="hsun", t=.24, d=.2, n=8, key=True, hh=None):
        """A half-round light in a moulded arch that stands out from the wall: glass at the back, the reveal, the profile, its outer edge, a keystone."""
        n = n if lod == 0 else 6 if near else 4; hh = hh or R; uv = rect(fan); (u0, v0), (u1, v1) = uv[0], uv[2]; ang = [math.pi * q / n for q in range(n + 1)]; hr = rect("harch"); e = o + .06
        at = lambda a, g, out: fr.at(c + (R + g) * math.cos(a), z + (hh + g) * math.sin(a), out)
        for q, (a, b) in enumerate(zip(ang, ang[1:])):
            m.tri(fr.at(c, z, e), at(a, 0, e), at(b, 0, e), [((u0 + u1) / 2, v0)] + [(u0 + (u1 - u0) * (1 + math.cos(x)) / 2, v0 + (v1 - v0) * math.sin(x)) for x in (a, b)])
            if not near: m.quad(at(a, 0, o + d), at(a, t, o + d), at(b, t, o + d), at(b, 0, o + d), white); continue
            a0, a1 = hr[0][0] + (hr[1][0] - hr[0][0]) * (q % 4) / 4, hr[0][0] + (hr[1][0] - hr[0][0]) * (q % 4 + 1) / 4; m.quad(at(a, 0, o + d * .75), at(a, t, o + d), at(b, t, o + d), at(b, 0, o + d * .75), [(a0, hr[0][1]), (a0, hr[2][1]), (a1, hr[2][1]), (a1, hr[0][1])])
            if lod == 0: m.quad(at(a, 0, o + d * .75), at(b, 0, o + d * .75), at(b, 0, e), at(a, 0, e), lime(.3, .2)); m.quad(at(a, t, o), at(b, t, o), at(b, t, o + d), at(a, t, o + d), lime(.3, .2))
        if key and lod == 0: k = min(.2, R * .16 + .05); fr.box(m, c - k, c + k, z + hh - .05, z + hh + t + .1, o + d + .1, rect("hkey"), lime(.3, .3), True)
    def cornice(a, b, z, o=0., d=.7, h=.34, dent=.4, drip=True):
        """A ledge the way they were run: the ledge itself, black with rain; a row of little blocks under it; a plain band under those."""
        if not near: fr.panel(m, a, b, z - dent, z + h, rect("hcorn", b - a, 9), o + d * .6); return
        n = max(1, round((b - a) / 4.6)) if lod == 0 else max(1, round((b - a) / 9)); x = [a + (b - a) * q / n for q in range(n + 1)]; top_ = lime(4, .6); under = rect("concrete", 4, .5, r)
        for u, v in zip(x, x[1:]):
            q = lambda z0, z1, o0, o1, uv: m.quad(fr.at(u, z0, o + o0), fr.at(v, z0, o + o0), fr.at(v, z1, o + o1), fr.at(u, z1, o + o1), uv)
            q(z, z + h, d * .86, d, rect("hcorn") if old else rect("plaster")); q(z + h, z + h + .04, d, 0, rect("concrete", 4, .5, r)); q(z, z, d * .42, d * .86, under) if lod == 0 else None; q(z - dent, z, d * .3, d * .42, rect("hdent"))
            if lod == 0: q(z - dent - .1, z - dent, .06, d * .3, top_)
            if kind == "bank" and drip and lod == 0: q(z - dent - 1.0, z - dent - .1, .015, .02, rect("agedrain", v - u, 9))
        for e, f in ((a, 0), (b, 1)): p = [fr.at(e, z - dent, o), fr.at(e, z - dent, o + d * .4), fr.at(e, z + h, o + d), fr.at(e, z + h, o)]; m.quad(*(p[::-1] if f else p), lime(.6, .6))
    def pier(c, z0, z1, w=.72, d=.34, o=0., cap=True):
        """A pilaster: a stepped foot, a shaft in courses, a carved capital under a slab."""
        if not near: fr.panel(m, c - w / 2, c + w / 2, z0, z1, rect("hpil"), o + d); return
        fr.box(m, c - w / 2, c + w / 2, z0, z1, o + d, rect("hpil"), lime(.4, 3))
        if lod: return
        fr.box(m, c - w / 2 - .12, c + w / 2 + .12, z0, z0 + .5, o + d + .12, lime(1, .5), lime(.5, .5)); fr.box(m, c - w / 2 - .06, c + w / 2 + .06, z0 + .5, z0 + .62, o + d + .06, lime(1, .2), lime(.4, .2))
        if cap: fr.panel(m, c - w / 2 - .05, c + w / 2 + .05, z1 - .62, z1 - .1, rect("hcap"), o + d + .04, .14); p = [fr.at(c, 0, 0)]; [m.quad(*(q if f else q[::-1]), lime(.4, .5)) for f, e in ((1, -1), (0, 1)) for q in [[fr.at(c + e * (w / 2 + .05), z1 - .62, o), fr.at(c + e * (w / 2 + .05), z1 - .62, o + d + .04), fr.at(c + e * (w / 2 + .05), z1 - .1, o + d + .18), fr.at(c + e * (w / 2 + .05), z1 - .1, o)]]]
        fr.box(m, c - w / 2 - .16, c + w / 2 + .16, z1 - .1, z1 + .04, o + d + .22, lime(1, .2), lime(.4, .2), True)
    def colonette(c, z0, z1, R=.12, o=0.):
        """The little round column between two arches."""
        if not near: return
        p = [(c + R * math.cos(q), o + .06 + R * math.sin(q)) for q in (math.pi * k / 4 for k in range(5))][::-1]
        for (x, y), (x2, y2) in (zip(p, p[1:]) if lod == 0 else [(p[0], p[-1])]): e = 0 if lod == 0 else .16; m.quad(fr.at(x, z0, y + e), fr.at(x2, z0, y2 + e), fr.at(x2, z1, y2 + e), fr.at(x, z1, y + e), lime(.1, z1 - z0))
        if lod == 0: fr.box(m, c - R - .07, c + R + .07, z1 - .22, z1, o + .26, rect("hcap"), lime(.2, .2), True); fr.box(m, c - R - .06, c + R + .06, z0, z0 + .14, o + .24, lime(.3, .15), lime(.2, .2))
    def window(c, z, w, h, o=0., arch_=False, gable=False, tex="wtall"):
        fr.panel(m, c - w / 2, c + w / 2, z, z + h, rect(tex), o + .06)
        if near:   # architraves with some depth, a sill on two corbels
            for q in (-1, 1): a = c + q * (w / 2 + .09); fr.box(m, a - .09, a + .09, z, z + h, o + .15, white, white) if lod == 0 else fr.panel(m, a - .09, a + .09, z, z + h, white, o + .12)
            fr.box(m, c - w / 2 - .26, c + w / 2 + .26, z - .13, z, o + .24, white, white, True)
        if arch_: arch(c, z + h, w / 2, o, "hsun" if int(c * 3 + z) % 2 else "hsun2", .2, .16, 6, hh=min(w / 2, .62)); lod == 0 and [fr.box(m, c + q * (w / 2 + .1) - .13, c + q * (w / 2 + .1) + .13, z + h - .1, z + h + .03, o + .22, white, white, True) for q in (-1, 1)]
        elif near: fr.box(m, c - w / 2 - .2, c + w / 2 + .2, z + h, z + h + .16, o + .16, white, white); ledge(c - w / 2 - .3, c + w / 2 + .3, z + h + .16, .1, .28, o)
        if gable and near: a, b, d = fr.at(c - w / 2 - .3, z + h + .26, o + .2), fr.at(c + w / 2 + .3, z + h + .26, o + .2), fr.at(c, z + h + .62, o + .2); m.tri(a, b, d, white[:3])
    def balcony(c, z, w, o=0., d=.55):
        if not near: grille(m, lambda x, h: fr.at(x, h, o + .3), c - w / 2, c + w / 2, z, z + .85, 2); return
        fr.box(m, c - w / 2 - .05, c + w / 2 + .05, z - .16, z, o + d + .05, white, white, True)
        grille(m, lambda x, h: fr.at(x, h, o + d), c - w / 2, c + w / 2, z, z + .9, lod); [grille(m, lambda x, h, e=e: fr.at(e, h, o + x), 0, d, z, z + .9, lod, collars=False) for e in (c - w / 2, c + w / 2)]
        t = random.Random(f"{s['seed']}b{c:.1f}{z:.1f}")
        if t.random() < .45: [mount("pot", *fr.at(c + e * (w / 2 - .32) + t.uniform(-.06, .06), 0, o + d - .27)[:2], z, t.randrange(360)) for e in ((-1, 1) if t.random() < .4 else (t.choice([-1, 1]),))]
        if lod == 0: [fr.box(m, c + e - .07, c + e + .07, z - .5, z - .16, o + .22, white, white, True) for e in (-w * .36, w * .36)]
    def pots(u, v, z, o, h=.62):   # somebody's plants along the edge: the game's own, sunk so far that the leaves look over it
        t = random.Random(f"{s['seed']}{u:.1f}{z:.1f}"); n = max(1, round((v - u) / 1.15)); [mount("pot", *fr.at(u + (v - u) * (k + .5) / n + t.uniform(-.2, .2), 0, o - .06)[:2], z - t.uniform(.42, .56), t.randrange(360)) for k in range(n) if t.random() < .72]
    def planted(u, v, z, o):   # growing out of the soil: the game's own potted plants, pot and all under ground
        t = random.Random(f"{s['seed']}g{u:.1f}{z:.1f}"); n = max(2, round((v - u) / .52)); [mount("pot", *fr.at(u + (v - u) * (k + .5) / n + t.uniform(-.12, .12), 0, o + t.uniform(-.07, .07))[:2], z - t.uniform(.46, .58), t.randrange(360)) for k in range(n) if t.random() < .82]
    def railing(u, v, z, o, h=.3, mat="steel"):   # a pipe rail
        if lod: return
        for a, b in ((z + h - .05, z + h), (z + h * .5 - .03, z + h * .5)): fr.box(m, u, v, a, b, o, rect(mat), rect(mat), True) if False else both_sides(m, fr.at(u, a, o), fr.at(v, a, o), fr.at(v, b, o), fr.at(u, b, o), rect(mat), .04)
        n = max(1, round((v - u) / 1.4)); [both_sides(m, fr.at(e - .025, z, o), fr.at(e + .025, z, o), fr.at(e + .025, z + h, o), fr.at(e - .025, z + h, o), rect(mat), .04) for e in [u + .03 + (v - u - .06) * k / n for k in range(n + 1)]]
    wet = lambda u, v, z, o, tag: washing(m, lambda x, h: fr.at(x, h, o), u, v, z, random.Random(f"{s['seed']}{tag}"), True) if lod == 0 else None
    if kind == "belle":   # pavilions with mansards at both ends, balconies all over
        P = full * .24; o1 = .35; mat = s["paint"]
        for a, b, o in ((0, P, o1), (P, full - P, 0.), (full - P, full, o1)): wall(a, b, GROUND, f0(5), mat, o)
        for e, f in ((0, 0), (P, 1), (full - P, 0), (full, 1)): q = [fr.at(e, GROUND), fr.at(e, GROUND, o1), fr.at(e, f0(5), o1), fr.at(e, f0(5))]; m.quad(*(q[::-1] if f else q), rect(mat, .4, 3, r))
        Q = full - 2 * P; bay = Q / 3; mids = [P + bay * (k + .5) for k in range(3)]; ends = (P / 2, full - P / 2); sash = lambda c, z, w, h, o, k=0: fr.panel(m, c - w / 2, c + w / 2, z, z + h, rect("hsash" if k % 3 else "hsash2"), o + .06)
        for c, o in [(c, o1) for c in ends] + [(c, 0.) for c in mids]:   # over the signs a low floor, then two floors of french windows
            w = 1.5; sash(c, f0(1) + 1.2, w, 1.15, o, int(c)); near and (fr.box(m, c - w / 2 - .24, c + w / 2 + .24, f0(1) + 1.05, f0(1) + 1.2, o + .22, white, white, True), fr.box(m, c - w / 2 - .2, c + w / 2 + .2, f0(1) + 2.35, f0(1) + 2.5, o + .16, white, white))
            if lod == 0: [fr.box(m, c + q * (w / 2 + .08) - .08, c + q * (w / 2 + .08) + .08, f0(1) + 1.2, f0(1) + 2.35, o + .13, white, white) for q in (-1, 1)]; fr.box(m, c - .13, c + .13, f0(1) + 2.3, f0(1) + 2.66, o + .26, rect("hkey"), white, True)
            window(c, f0(2) + .1, 1.3, 2.05, o, gable=True); balcony(c, f0(2) + .08, 2.2, o); window(c, f0(3) + .1, 1.3, 1.85, o, arch_=True); balcony(c, f0(3) + .08, 2.2, o)
        ledge(0, P, f0(2) - .14, .16, .16, o1); ledge(P, full - P, f0(2) - .14, .16, .16); ledge(full - P, full, f0(2) - .14, .16, .16, o1)
        for k in range(4): e = P + bay * k; e = min(max(e, P + .3), full - P - .3); pier(e, f0(2) + .02, f0(4) - .38, .56, .26)
        for a in (.27, P - .27, full - P + .27, full - .27): pier(a, GROUND + 1.1, f0(4) - .38, .5, .14, o1, cap=False); lod == 0 and fr.panel(m, a - .3, a + .3, f0(4) - 1.0, f0(4) - .42, rect("hcap"), o1 + .2)
        if lod == 0: [fr.box(m, e - .07, e + .07, f0(2) + 1.5, f0(2) + 1.85, .42, rect("lamp"), rect("dark")) for e in (P + bay, P + 2 * bay)]
        cornice(0, P, f0(4) - .02, o1, .8, .3, .36); cornice(P, full - P, f0(4) - .02, 0, .9, .3, .36); cornice(full - P, full, f0(4) - .02, o1, .8, .3, .36)
        def row(c, o, n, step, R, z=f0(4) + .62, h=1.05):   # small arches side by side on little columns, one sill for all
            for k in range(n): a = c + step * (k - (n - 1) / 2); sash(a, z, 2 * R, h, o, k + int(c)); arch(a, z + h, R, o, "hsun" if (k + int(c)) % 3 else "hsun2", .2, .18, 8, True); near and fr.box(m, a - R - .02, a + R + .02, z + h - .05, z + h + .05, o + .13, white, white)
            [colonette(c + step * (k - n / 2), z, z + h + .04, .11, o) for k in range(n + 1)]; near and fr.box(m, c - step * n / 2 - .2, c + step * n / 2 + .2, z - .16, z, o + .3, white, white, True)
        for c in ends: row(c, o1, 3, 1.42, .52)
        for c in mids: row(c, 0., 2, 1.62, .6)
        for k in range(4): e = min(max(P + bay * k, P + .25), full - P - .25); pier(e, f0(4) + .3, f0(5) - .36, .44, .2, cap=False)
        cornice(0, P, f0(5) - .08, o1, .6, .24, .3); cornice(P, full - P, f0(5) - .08, 0, .8, .24, .3); cornice(full - P, full, f0(5) - .08, o1, .6, .24, .3)
        z0, z1 = f0(5) + .1, top + 1.3   # fifth floor
        wall(P, full - P, z0, top + .75, mat, -.5); near and Side((fr.at(full - P, 0, -.62)[:2]), (fr.at(P, 0, -.62)[:2])).panel(m, 0, full - 2 * P, top, top + .75, rect("concrete", 4, .8, r)); 
        for k, c in enumerate(mids): [fr.panel(m, c + e * .98 - .86, c + e * .98 + .86, z0 + .7, z0 + 2.3, rect("hsteel" if (k + e) % 3 else "hsteel2"), -.43) for e in (-1, 1)]; near and fr.box(m, c - 1.92, c + 1.92, z0 + .56, z0 + .7, -.24, white, white, True); near and fr.box(m, c - 1.92, c + 1.92, z0 + 2.3, z0 + 2.44, -.32, white, white, True); near and fr.box(m, c - .09, c + .09, z0 + .7, z0 + 2.3, -.34, white, white)
        for k in range(4): e = min(max(P + bay * k, P + .2), full - P - .2); near and fr.box(m, e - .2, e + .2, z0, top + .14, -.26, rect("hpil"), white)
        cornice(P, full - P, top + .42, -.5, .5, .3, .3)
        a, b, d = fr.at(full / 2 - 1.8, top + .7, -.1), fr.at(full / 2 + 1.8, top + .7, -.1), fr.at(full / 2, top + 1.45, -.1); near and both_sides(m, a, b, d, d, white)
        for a, b in ((0, P), (full - P, full)):
            i = .55; D = 4.6; lo = [fr.at(a, z0, o1), fr.at(b, z0, o1), fr.at(b, z0, o1 - D), fr.at(a, z0, o1 - D)]; hi = [fr.at(a + i, z1, o1 - i), fr.at(b - i, z1, o1 - i), fr.at(b - i, z1, o1 - D + i), fr.at(a + i, z1, o1 - D + i)]
            cut = 2 if lod == 0 else 1; mixp = lambda p, q, t: tuple(u + (v - u) * t for u, v in zip(p, q)); spot = lambda k, u, v: mixp(mixp(lo[k], lo[(k + 1) % 4], u), mixp(hi[k], hi[(k + 1) % 4], u), v)
            for k in range(4): [m.quad(spot(k, u / cut, v / cut), spot(k, (u + 1) / cut, v / cut), spot(k, (u + 1) / cut, (v + 1) / cut), spot(k, u / cut, (v + 1) / cut), rect("shingle")) for u in range(cut) for v in range(cut)]
            m.quad(*hi, rect("concrete", 3, 3, r)); c = (a + b) / 2
            if near: fr.box(m, c - .85, c + .85, z0, z0 + 2.0, o1 + .05, rect(mat, 1.7, 2, r), white); fr.box(m, a + i - .15, b - i + .15, z1 - .02, z1 + .2, o1 - i + .15, white, white)
            window(c, z0 + .15, 1.0, 1.35, o1 + .06, arch_=True)
            if lod == 0: x, y, _ = fr.at(c, 0, o1 - D / 2); block(m, x - .3, x + .3, y - .3, y + .3, z1, z1 + .55, rect("dark"), rect("dark")); block(m, x - .03, x + .03, y - .03, y + .03, z1 + .55, z1 + 2.4, rect("steel"))
        for c in (P / 2, full / 2, full - P / 2): mount("light_facade", *fr.at(c, 0, 1.6)[:2], f0(2) + 1)
    elif kind == "bank":   # great arches, pairs of small ones on little columns, a floor of steel windows, a ledge with dentils over each
        n = 5; w = full / n; z1, z2, z3, top_ = 8.95, 12.35, top - .1, top + 1.25; edge = [min(max(w * q, .4), full - .4) for q in range(n + 1)]; wall(0, full, GROUND, z3, "aged")
        for q in range(n):
            c = w * (q + .5); R = 1.62; z = 6.5; fr.panel(m, c - R, c + R, z - 1.28, z, rect("hgrid"), .06); arch(c, z, R, 0, "hfan", .4, .3, 12)
            if near: [fr.box(m, c + e * (R + .2) - .2, c + e * (R + .2) + .2, z - 1.28, z - .02, .2, lime(.4, 1.3), lime(.3, 1.3)) for e in (-1, 1)]; fr.box(m, c - R - .4, c + R + .4, z - 1.46, z - 1.28, .3, lime(4, .2), lime(.3, .2), True)
            if lod == 0: [fr.box(m, c + e * (R + .2) - .27, c + e * (R + .2) + .27, z - .3 + .14 * k, z - .16 + .14 * k, .27 + .08 * k, lime(.5, .15), lime(.3, .15), True) for e in (-1, 1) for k in (0, 1)]
            for e in (-1, 1):   # two and two
                a = c + e * .98; zz = 10.98; fr.panel(m, a - .72, a + .72, 9.72, zz, rect("hsash" if (q * 2 + e) % 3 else "hsash2"), .06); arch(a, zz + .1, .72, 0, "hsun" if (q + e) % 3 else "hsun2", .22, .2, 8, False, .66); near and fr.box(m, a - .74, a + .74, zz, zz + .1, .14, lime(1.4, .1), lime(.2, .1))
                b = c + e * 1.84; near and fr.box(m, b - .08, b + .08, 9.72, zz + .1, .18, lime(.2, 1.3), lime(.2, 1.3))
            colonette(c, 9.72, 11.1); near and fr.box(m, c - 2.0, c + 2.0, 9.55, 9.72, .3, lime(4, .2), lime(.2, .2), True)
            for e in (-1, 1) if lod < 2 else (0,): a = c + e * .96; k = .84 if e else 1.8; fr.panel(m, a - k, a + k, 12.98, 14.72, rect("hsteel" if (q + e) % 3 else "hsteel2"), .06); near and fr.box(m, a - k - .06, a + k + .06, 14.72, 14.84, .16, lime(1.8, .1), lime(.2, .1)); near and fr.box(m, a - k - .08, a + k + .08, 12.84, 12.98, .22, lime(1.8, .1), lime(.2, .1), True)
            if near: fr.box(m, c - .1, c + .1, 12.98, 14.72, .16, lime(.2, 1.7), lime(.2, 1.7))
        for e in edge:
            pier(e, GROUND + .9, z1 - .42); pier(e, z1 + .4, z2 - .42, .6, .28); pier(e, z2 + .4, z3 - .42, .5, .22, cap=False)
            if lod == 0: fr.box(m, e - .17, e + .17, z3 - 1.0, z3 - .62, .3, rect("hkey"), lime(.3, .3), True); fr.box(m, e - .36, e + .36, z3 + .3, top_ + .25, .22, lime(.7, 1), lime(.4, 1)); fr.box(m, e - .44, e + .44, top_ + .25, top_ + .37, .32, rect("concrete", .9, .2, r), rect("concrete", .9, .2, r), True)
        cornice(0, full, z1, 0, .85); cornice(0, full, z2, 0, .85); cornice(0, full, z3, 0, 1.1, .4, .46); wall(0, full, z3 + .4, top_, "aged", .04)
        for a, b in zip(edge, edge[1:]): fr.panel(m, a + .3, b - .3, z3 + .5, top_ - .06, rect("hpanel"), .07)
        ledge(0, full, top_, .14, .2, mat="hcorn"); [mount("light_facade", *fr.at(c, 0, 1.5)[:2], 5.2) for c in (w * .5, full / 2, full - w * .5)]
    elif kind == "stone":   # adobe stone and white plaster, iron balconies, a balustrade on top
        P = full * .3; o1 = .25
        for a, b, o, up in ((0, P, 0., "plaster"), (P, full - P, o1, "stone"), (full - P, full, 0., "plaster")):
            wall(a, b, GROUND, f0(2), "stone", o); (wall(a, b, f0(2), top, "stone", o) if up == "stone" else wall(a, b, f0(2), top, "p_white", o))
        for e, f in ((P, 0), (full - P, 1)): q = [fr.at(e, GROUND), fr.at(e, GROUND, o1), fr.at(e, top, o1), fr.at(e, top)]; m.quad(*(q[::-1] if f else q), white)
        for a, b in ((0, P), (full - P, full)):
            for k in range(2):
                c = a + (b - a) * (k + .5) / 2
                if near:   # white surrounds with toothed edges
                    fr.panel(m, c - 1.05, c + 1.05, GROUND + .75, GROUND + 2.75, white, .04)
                    if lod == 0: [fr.panel(m, c + q * 1.2 - .16, c + q * 1.2 + .16, GROUND + .95 + .62 * j, GROUND + 1.25 + .62 * j, white, .04) for q in (-1, 1) for j in range(3)]
                fr.panel(m, c - .7, c + .7, GROUND + 1.0, GROUND + 2.5, rect("wgrill"), .09); window(c, f0(2) + .15, 1.1, 1.85, gable=True); balcony(c, f0(2) + .1, 1.7)
        for k in range(3): c = P + (full - 2 * P) * (k + .5) / 3; fr.panel(m, c - .75, c + .75, GROUND + .9, GROUND + 2.45, rect("wsteel"), o1 + .08); window(c, f0(2) + .15, 1.25, 1.55, o1, arch_=True); balcony(c, f0(2) + .1, 1.9, o1)
        if near:
            for k in range(4): e = P + (full - 2 * P) * k / 3; e = min(max(e, P + .25), full - P - .25); pier(e, f0(2) + .14, top - .42, .46, .2, o1)
        cornice(0, full, f0(2) - .1, 0, .72, .22, .26)
        if lod == 0: [fr.box(m, e - .11, e + .11, f0(2) - .62, f0(2) - .12, .5 + (o1 if P < e < full - P else 0), white, white, True) for e in [P + .3 + (full - 2 * P - .6) * k / 8 for k in range(9)]]
        cornice(0, full, top - .05, 0, .8, .3, .36); wall(P, full - P, top + .25, top + 1.5, "p_white", .2); [(balusters(m, fr, a + .16, b - .16, top + .25, top + 1.1, .22, lod), near and [fr.box(m, x - .2, x + .2, top + .25, top + 1.22, .36, white, white, True) for x in (a + .2, b - .2)]) for a, b in ((0, P / 2), (P / 2, P), (full - P, full - P / 2), (full - P / 2, full))]; ledge(P, full - P, top + 1.45, .16, .2, .2)
        [mount("light_facade", *fr.at(c, 0, 1.4)[:2], GROUND + 2.2) for c in (P / 2, full / 2, full - P / 2)]
    elif kind == "terrace":   # long concrete balconies, each a little further out than the one below
        wall(0, full, GROUND, top, "p_grey")
        for z in range(1, fl + 1):
            o = .55 + .16 * z; zz = f0(z) - .2; h = 1.15 if z < fl else 1.0; n = max(1, round(full / 4.2)) if lod == 0 else 1; cm = "concrete"; e = min(.0, .25 - .05 * z)
            if near:
                [fr.panel(m, full * k / n, full * (k + 1) / n, zz, zz + h, rect(cm, full / n, h, r), o) for k in range(n)]; a = fr.at; [rect(cm, 4, .8, r), rect(cm, .8, 1, r), rect(cm, .8, 1, r)]; t2 = random.Random(f"{s['seed']}walk{z}"); fr.tub(m, 0, full, zz, zz + h, o, None, rect(cm, 3, .3, t2), f0(z) + .02, rect(cm, 4, 1, t2), rect(cm, 4, .9, t2), .13); lod == 0 and fr.panel(m, 0, full, zz + .5, zz + .56, rect("dark"), o + .035)
            else: fr.panel(m, 0, full, zz, zz + h, rect(cm, 4, h, r), o)
            if z == fl: continue
            n = round(full / 2.7); w = full / n
            for k in range(n):
                roll = r.random(); fr.panel(m, w * k + .08, w * (k + 1) - .08, f0(z) + .95, f0(z) + 2.45, rect("wslide" if roll < .5 else "wsteel" if roll < .8 else "cage"), .04)
                if lod == 0 and r.random() < .22: c = w * (k + .5); fr.box(m, c - .55, c + .55, zz + .28, zz + .85, o + .05, rect("breeze"), rect("trim")); r.random() < .5 and mount("aircon", *fr.at(c, 0, o - .77)[:2], f0(z) + .02)
                t = random.Random(f"{s['seed']}t{z}{k}").random(); u, v = w * k + .1, w * (k + 1) - .1
                if near and k % 2 == 0: fr.panel(m, w * k + .2, w * k + 1.1, f0(z) + .02, f0(z) + 2.1, rect("door4"), .06)   # the way out
                if t < .34: [mount("pot", *fr.at(u + .3 + (v - u - .6) * (q + .5) / 3, 0, o - .4)[:2], f0(z) + .02, 70 * q) for q in range(3)]
                elif t < .56: wet(u, v, f0(z) + 2.35, o - .25, f"t{z}{k}")
                if near and k and k % 2 == 0: a = fr.at; both_sides(m, a(w * k, f0(z), 0), a(w * k, f0(z), o - .06), a(w * k, f0(z) + 2.72, o - .06), a(w * k, f0(z) + 2.72, 0), rect("concrete", o, 2.7, r), .14)   # the wall between two flats
                if lod == 0 and t > .86: a = fr.at; q = rect(["iron_green", "iron_blue", "iron_rust"][k % 3] if "iron_blue" in A else "iron_green", w, .9, r); m.quad(a(u, f0(z) + 2.3, o + .5), a(v, f0(z) + 2.3, o + .5), a(v, f0(z) + 2.75, o - .1), a(u, f0(z) + 2.75, o - .1), q); m.quad(a(v, f0(z) + 2.27, o + .5), a(u, f0(z) + 2.27, o + .5), a(u, f0(z) + 2.72, o - .1), a(v, f0(z) + 2.72, o - .1), rect("dark"))
            railing(.05, full - .05, zz + h, o - .06, .26)
        [mount("light_facade", *fr.at(c, 0, 2.2)[:2], GROUND + .6) for c in (full * .4, full * .8)]
    elif kind == "planter":   # white boxes under every window, green between them, a stair behind green fins
        T0, T1 = full * .22, full * .22 + 2.6; wall(0, full, GROUND, top, "p_white")
        for z in range(1, fl):
            for a, b in ((0, T0), (T1, full)):
                n = max(1, round((b - a) / 3.6)); w = (b - a) / n; fr.panel(m, a + .05, b - .05, f0(z) + 1.05, f0(z) + 2.3, rect("dark"), .02)
                for k in range(n):
                    u, v = a + w * k + .3, a + w * (k + 1) - .3
                    t = random.Random(f"{s['seed']}p{z}{k}{a:.0f}").random(); bare = t < .22   # no soil in this one: the aircon stands in it
                    if near:   # a trough with a rim, soil a hand below it, and a drain hole or two
                        fr.tub(m, u, v, f0(z) + .15, f0(z) + 1.0, .7, rect("p_white", v - u, .85, r), rect("plaster"), f0(z) + (.55 if bare else .86), rect("concrete" if bare else "soil", v - u, .55, random.Random(f"{s['seed']}soil{z}{k}{a:.0f}")), rect("aged", v - u, .3, random.Random(f"{s['seed']}rim{z}{k}{a:.0f}")), .09)
                        if lod == 0: [fr.panel(m, c - .03, c + .03, f0(z) + .24, f0(z) + .3, rect("dark"), .705) for c in (u + .4, v - .4)]
                    else: fr.panel(m, u, v, f0(z) + .15, f0(z) + 1.0, rect("p_white", v - u, .85, r), .5)
                    fr.panel(m, u + .1, v - .1, f0(z) + 1.1, f0(z) + 2.25, rect("wslide" if r.random() < .6 else "cage"), .04)
                    if bare: mount("aircon", *fr.at((u + v) / 2, 0, .03)[:2], f0(z) + .67)
                    elif t < .9: planted(u + .1, v - .1, f0(z) + .86, .33)
                    else: wet(u, v, f0(z) + 2.35, .75, f"p{z}{k}")
                if near: [fr.box(m, max(a, a + w * k - .22), min(b, a + w * k + .22), f0(z) - .1, f0(z) + 2.4, .3, rect("jade"), rect("jade")) for k in range(n + 1)]; fr.box(m, a, b, f0(z) + 2.45, f0(z) + 2.6, .85, rect("concrete", 4, .2, r), rect("concrete", 4, .8, r), True)
        fr.panel(m, T0, T1, GROUND, top + .9, rect("jade"), .2); [fr.panel(m, T0 + .3, T1 - .3, f0(z) + .5, f0(z) + 2.5, rect("breeze" if z % 2 else "hsteel2"), .22) for z in range(1, fl)]
        if near: [fr.box(m, e - .09, e + .09, GROUND, top + 1.2, .75, rect("jade"), rect("jade")) for e in [T0 + (T1 - T0) * k / 5 for k in range(6)]]
        fr.box(m, 0, full, top - .25, top + 1.05, .25, rect("jade"), rect("jade"), True) if near else fr.panel(m, 0, full, top - .25, top + 1.05, rect("jade"), .15)
        [mount("light_facade", *fr.at(c, 0, 1.6)[:2], GROUND + 1.9) for c in (full * .25, full * .7)]
    elif kind == "frame":   # a grey grid with balconies in its shade, a yellow block beside it
        Y = full * .33; wall(Y, full, GROUND, top, "slate", -.0); n = 4; w = (full - Y) / n; q = .75
        for z in range(1, fl):
            for k in range(n):
                u, v = Y + w * k, Y + w * (k + 1); fr.panel(m, u, v, f0(z) + .1, f0(z) + 2.8, rect("dark"), .02); fr.panel(m, u + .5, v - .5, f0(z) + .15, f0(z) + 2.35, rect("wslide"), .04)
                t = random.Random(f"{s['seed']}f{z}{k}").random()
                if near: fr.tub(m, u, v, f0(z) + .1, f0(z) + .72, q - .1, rect("concrete", w, .6, r), rect("steel"), f0(z) + .15, rect("concrete", w, .6, random.Random(f"{s['seed']}grid{z}{k}")), rect("concrete", w, .5, random.Random(f"{s['seed']}grid{z}{k}")), .09); fr.panel(m, u + .32, u + 1.12, f0(z) + .15, f0(z) + 2.25, rect("door4" if t < .5 else "door1"), .05)
                railing(u + .28, v - .28, f0(z) + .72, q - .14, .34)
                if t < .4: [mount("pot", *fr.at(u + .45 + (v - u - .9) * p, 0, q - .4)[:2], f0(z) + .15, 80 * i) for i, p in enumerate((.35, .75, 1.0))]
                elif t < .75: wet(u + .3, v - .3, f0(z) + 2.35, q - .3, f"f{z}{k}")
                if lod == 0 and t > .55: mount("aircon", *fr.at(v - .9, 0, .1)[:2], f0(z) + 2.0)
        if near:
            for k in range(n + 1): e = min(max(Y + w * k, Y + .28), full - .28); fr.box(m, e - .28, e + .28, GROUND, top + .9, q, rect("slate"), rect("slate"))
            for z in range(1, fl + 1): fr.box(m, Y, full, f0(z) - .22, f0(z) + (.14 if z < fl else .9), q - .04, rect("slate"), rect("slate"), True)
        else: [fr.panel(m, Y + w * k - .25, Y + w * k + .25, GROUND, top + .9, rect("slate"), .5) for k in range(1, n)]; fr.panel(m, Y, full, top - .2, top + .9, rect("slate"), .5)
        [fr.box(m, 0, Y, z0, z1, 1.05, rect("mustard"), rect("mustard"), True) for z0, z1 in zip([f0(z) for z in range(1, fl)], [*[f0(z) for z in range(2, fl)], top - .6])] if near else fr.panel(m, 0, Y, GROUND, top + 1.4, rect("mustard"), .8)
        if near:
            fr.box(m, 0, Y, top - .45, top + 1.5, 1.05, rect("mustard"), rect("mustard")); fr.box(m, -.0, Y + .5, top - .62, top - .42, 1.7, rect("slate"), rect("slate"), True); fr.box(m, 0, Y + .5, top + 1.45, top + 1.65, 1.6, rect("slate"), rect("slate"), True); [(fr.panel(m, Y * .58, Y * .84, f0(z) + .2, f0(z) + 2.75, rect("hsteel" if z % 2 else "hsteel2"), 1.1), lod == 0 and fr.box(m, Y * .56, Y * .86, f0(z) + 2.78, f0(z) + 2.95, 1.35, rect("slate"), rect("slate"), True)) for z in range(1, fl)]; fr.panel(m, Y * .15, Y * .7, top + .1, top + 1.0, rect("wslide"), 1.07)
            if lod == 0:   # joints between the panels
                for k in range(1, 6): [fr.panel(m, Y * k / 6 - .015, Y * k / 6 + .015, f0(z), min(f0(z + 1), top - .62), rect("dark"), 1.07) for z in range(1, fl)]
                for z in range(1, 2 * (fl - 1)): fr.panel(m, 0, Y, GROUND + 1.5 * z - .015, GROUND + 1.5 * z + .015, rect("dark"), 1.06)
        [mount("light_facade", *fr.at(c, 0, 1.9)[:2], GROUND + 1.6) for c in (Y / 2, full * .7)]
    elif kind == "fins":   # an office slab from top to bottom: fins, green panels, a crown of tall plates
        wall(0, full, GROUND, top, "beige"); n = round(full / 1.95); w = full / n; topz = fl - 1
        for z in range(1, fl):
            fr.panel(m, 0, full, f0(z) + .05, f0(z) + .85, rect("jade"), .12); names = ["wsteel", "wslide", "cage", "wsteel"]
            for k in range(0, n, 2): fr.panel(m, w * k + .1, min(full, w * (k + 2)) - .1, f0(z) + .95, f0(z) + 2.75, rect(names[int(r.random() * 4)]), .04)
            if lod == 0: [mount("aircon", *fr.at(w * (k + .5), 0, .1)[:2], f0(z) + 1.0) for k in range(n) if r.random() < .18]
            if near: fr.box(m, 0, full, f0(z) + .85, f0(z) + .95, .5, rect("concrete", 4, .1, r), rect("concrete", 4, .5, r), True); fr.box(m, 0, full, f0(z) + 2.72, f0(z) + 2.82, .56, rect("beige"), rect("concrete", 4, .5, r), True)   # a shelf under the windows, a shade over them
            if lod == 0:
                for k in range(n):
                    t = random.Random(f"{s['seed']}n{z}{k}").random()
                    if t < .26: pots(w * k + .2, w * (k + 1) - .2, f0(z) + .95, .38, .55)
                    elif t < .42: wet(w * k + .15, w * (k + 1) - .15, f0(z) + 2.45, .4, f"n{z}{k}")
                    elif t < .62: fr.panel(m, w * k + .2, w * (k + 1) - .2, f0(z) + .16, f0(z) + .74, rect("breeze"), .14)
        if near: [fr.box(m, max(0, w * k - .1), min(full, w * k + .1), GROUND + .3, top + .2, .62, rect("beige"), rect("beige")) for k in range(n + 1)]
        crown = 2.3
        if lod == 0: [fr.box(m, w * k + .3 + (w - .6) * q / 2 - .05, w * k + .3 + (w - .6) * q / 2 + .05, top + .25, top + crown - .25, .7, rect("beige"), rect("beige")) for k in range(n) for q in range(3)]; [both_sides(m, fr.at(.05, z, .7), fr.at(.05, z, 1.9), fr.at(.05, z + 1.2, 1.9), fr.at(.05, z + 1.2, .7), rect("blade_hotel"), .12) for z in (f0(2) + .4,)]
        if near: [fr.box(m, w * k + .04, w * (k + 1) - .04, top - .1, top + crown, .62, rect("beige"), rect("beige"), True) for k in range(n)]; a = fr.at; m.quad(a(full, top), a(0, top), a(0, top + crown), a(full, top + crown), rect("concrete", 4, 2, r))
        else: fr.panel(m, 0, full, top - .1, top + crown, rect("beige"), .5)
        fr.box(m, 0, full, GROUND + .05, GROUND + .35, 1.0, rect("jade"), rect("jade"), True) if near else None
        [mount("light_facade", *fr.at(c, 0, 1.6)[:2], GROUND + 2.0) for c in (full * .25, full * .75)]
    elif kind == "walkup":   # four floors without a lift, red awnings, everything behind bars
        mat = s["paint"]; wall(0, full, GROUND, top, mat); n = 3; w = full / n
        for z in range(1, fl):
            for k in range(n):
                c = w * (k + .5); box = z > 1 and (z + k) % 3 == 0; o = .85 if box else 0.; fr.panel(m, c - w * .38, c + w * .38, f0(z) + 1.0, f0(z) + 2.45, rect("cage"), o + .05)
                if box and near: fr.box(m, c - w * .4, c + w * .4, f0(z) - .1, f0(z) + 1.0, o, rect(mat, w * .8, 1.1, r), rect("plaster"), True); [arch(c + d, f0(z) + .45, .31, o, "hsun", .08, .05, 4, False) for d in (-.55, .55)]; [m.quad(*(q[::-1] if e > 0 else q), rect("cage")) for e in (-1, 1) for q in [[fr.at(c + e * w * .38, f0(z) + 1, 0), fr.at(c + e * w * .38, f0(z) + 1, o), fr.at(c + e * w * .38, f0(z) + 2.45, o), fr.at(c + e * w * .38, f0(z) + 2.45, 0)]]]
                if near:
                    u, v, zt = c - w * .44, c + w * .44, f0(z) + 2.5; a = fr.at; m.quad(a(u, zt, o + .75), a(v, zt, o + .75), a(v, zt + .4, o), a(u, zt + .4, o), rect("tile", v - u, .8, r)); m.quad(a(v, zt - .03, o + .75), a(u, zt - .03, o + .75), a(u, zt - .03, 0), a(v, zt - .03, 0), rect("terra")); fr.box(m, c - w * .42, c + w * .42, f0(z) + .85, f0(z) + 1.0, .22, rect("terra"), rect("terra"), True) if not box else None
                    if lod == 0 and not box and r.random() < .4: mount("aircon", *fr.at(c - .5, 0, .1)[:2], f0(z) + 1.6)
        if near: [fr.box(m, w * k - .11, w * k + .11, GROUND + 1.0, top - .4, .2, rect("terra"), rect("terra")) for k in range(1, n)]
        [mount("light_facade", *fr.at(c, 0, 1.4)[:2], GROUND + 1.8) for c in (full * .3, full * .75)]
    else:   # white walls, a balcony for everybody, small arches in pairs under a tiled eave
        mat = s["paint"]; wall(0, full, GROUND, top, mat); n = max(2, round(full / 3.9)); bw = full / n; last = fl - 1
        for z in range(1, fl):
            for k in range(n):
                c = bw * (k + .5)
                if z == last: [window(c + d, f0(z) + .85, .68, .95, arch_=True) for d in (-.46, .46)]
                elif z == 1: window(c, f0(z) + 1.2, 1.25, 1.2)
                else: window(c, f0(z) + .1, 1.25, 2.15); balcony(c, f0(z) + .08, 1.8, d=.45)
                if lod == 0 and z < last and r.random() < .3: mount("aircon", *fr.at(c + 1.15, 0, .1)[:2], f0(z) + 1.6)
        ledge(0, full, f0(last) + .35, .16, .18); ledge(0, full, GROUND + .95, .12, .12)
        d, z1 = 1.05, top + .95; a = fr.at; m.quad(a(0, top - .1, d), a(full, top - .1, d), a(full, z1, -.35), a(0, z1, -.35), rect("tile", full, 1.5, r) if full > 9 else rect("tile")); near and m.quad(a(full, top - .16, d), a(0, top - .16, d), a(0, top + .5, 0), a(full, top + .5, 0), rect("p_grey", 4, 1, r))
        if near: [m.tri(*(q if e else q[::-1]), white[:3]) for e in (0, 1) for q in [[a(full * e, top - .1, d), a(full * e, top - .1, -.35), a(full * e, z1, -.35)]]]
        if lod == 0: [fr.box(m, e - .06, e + .06, top - .5, top - .15, .7, rect("iron_brown", .1, .3, r), rect("dark"), True) for e in [.2 + (full - .4) * k / (2 * n) for k in range(2 * n + 1)]]
        if full > 9:   # a curved gable with nothing in it
            c = bw * .5; fr.panel(m, 0, bw, top, top + 1.3, rect(mat, bw, 1.3, r), .12); [m.tri(a(c, top + 1.3, .12), a(c + 1.5 * math.cos(math.pi * k / 6), top + 1.3 + .9 * math.sin(math.pi * k / 6), .12), a(c + 1.5 * math.cos(math.pi * (k + 1) / 6), top + 1.3 + .9 * math.sin(math.pi * (k + 1) / 6), .12), rect(mat, 1, 1, r)[:3]) for k in range(6)]
        [mount("light_facade", *fr.at(bw * (k + .5), 0, 1.4)[:2], GROUND + 2.0) for k in range(0, n, 2)]


def moulding(m, fr, c, w, zs, h, p, q, t=.17, d=.1):
    """The profile around the arch of a shop."""
    g = lambda v: (c + (v[0] - c) * (1 + t / w), zs + (v[1] - zs) * (1 + t / h)); a, b = g(p), g(q); k = rect("harch"); m.quad(fr.at(*p, d * .7), fr.at(*a, d), fr.at(*b, d), fr.at(*q, d * .7), [k[0], k[3], (k[0][0] + .3 * (k[1][0] - k[0][0]), k[2][1]), (k[0][0] + .3 * (k[1][0] - k[0][0]), k[0][1])]); m.quad(fr.at(*a, 0), fr.at(*b, 0), fr.at(*b, d), fr.at(*a, d), rect("aged", .5, .2)); m.quad(fr.at(*p, d * .7), fr.at(*q, d * .7), fr.at(*q, 0), fr.at(*p, 0), rect("aged", .5, .2))


def gateway(m, fr, a, b, over, lod, mount):
    """Half an arch for the cars: yellow bollards against scrapes, one leaf of the old gate folded back, a lantern, a parking sign on a bracket."""
    for e in (a + .16, b - .16): x, y, _ = fr.at(e, 0, -.45); block(m, x - .11, x + .11, y - .11, y + .11, 0, .95, rect("mustard"), rect("dark")); lod == 0 and block(m, x - .115, x + .115, y - .115, y + .115, .45, .65, rect("dark"))
    for x in (a + .06, b - .06): d = over + .1; both_sides(m, fr.at(x, .05, -d), fr.at(x, .05, -d - 1.8), fr.at(x, 2.85, -d - 1.8), fr.at(x, 2.85, -d), rect("door3"), .08)
    x = b + .02; c = (a + b) / 2; fr.box(m, c - .52, c + .52, GROUND - .32, GROUND + .72, .2, rect("blade_parking"), rect("dark"), True)
    if lod == 0: fr.box(m, x - .13, x + .09, 1.95, 2.35, .3, rect("lamp"), rect("lamp"), True); fr.box(m, x - .16, x + .12, 2.35, 2.42, .34, rect("dark"), rect("dark"), True)
    mount("light_facade", *fr.at((a + b) / 2, 0, .8)[:2], 3.0)


def arcade(m, s, lod, fr, full, bays, x0, r):
    """Arches between the posts of the covered walk."""
    mat = s["paint"]
    for a, b, _ in bays:
        a, b = a - x0 + .17, b - x0 - .17; c, w, zs, h = (a + b) / 2, (b - a) / 2, 2.35, GROUND - .5 - 2.35; n = 8 if lod == 0 else 4; p = [(c + w * math.cos(math.pi * k / n), zs + h * math.sin(math.pi * k / n)) for k in range(n + 1)]
        for (x, z), (x2, z2) in zip(p, p[1:]): m.quad(fr.at(x2, z2, .0), fr.at(x, z, .0), fr.at(x, GROUND, .0), fr.at(x2, GROUND, .0), rect(mat, max(.05, x - x2), .8, r)); lod == 0 and s["luma"] != "bank" and moulding(m, fr, c, w, zs, h, (x, z), (x2, z2)); lod == 0 and m.quad(fr.at(x2, z2, -.3), fr.at(x, z, -.3), fr.at(x, z, .0), fr.at(x2, z2, .0), rect("plaster"))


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


RELIC = {"belle": "f_butter", "bank": "p_grey", "stone": "p_white", "balcon": "p_white"}   # these were built properly on all sides; what the back was painted last


def relic(m, sd, u0, u1, z0, z1, z, q, lod, r, paint, balcony, seen):
    """One bay of an old back wall. The opening was an arched window once. Some still are; the rest got what the money was enough for."""
    full, near = lod == 0, lod < 2; c = (u0 + u1) / 2 + r.uniform(-.25, .25); R = min(.8, (u1 - u0) / 2 - .5); w = 2 * R; sill = z0 + (.1 if balcony else .75 if z else 1.0); hs = 1.15 + (.65 if balcony else 0); zs = sill + hs; hh = min(.7, z1 - .22 - zs); n = 6 if full else 4; ang = [math.pi * k / n for k in range(n + 1)]; stone = lambda a=.4, b=.4: rect("aged", a, b, r)
    at = lambda a, g, o: sd.at(c + (R + g) * math.cos(a), zs + (hh + g) * math.sin(a), o)
    def half(tex, o=.05):   # fills the round part
        uv = rect(tex); (a0, b0), (a1, b1) = uv[0], uv[2]; [m.tri(sd.at(c, zs, o), at(a, 0, o), at(b, 0, o), [((a0 + a1) / 2, b0)] + [(a0 + (a1 - a0) * (1 + math.cos(x)) / 2, b0 + (b1 - b0) * math.sin(x)) for x in (a, b)]) for a, b in zip(ang, ang[1:])]
    def mould(keep):   # what is left of the profile
        k = rect("harch")
        for i, (a, b) in enumerate(zip(ang, ang[1:])):
            if not keep(i): continue
            m.quad(at(a, 0, .1), at(a, .2, .15), at(b, .2, .15), at(b, 0, .1), [k[0], k[3], (k[0][0] + .25 * (k[1][0] - k[0][0]), k[2][1]), (k[0][0] + .25 * (k[1][0] - k[0][0]), k[0][1])]); full and m.quad(at(a, .2, 0), at(b, .2, 0), at(b, .2, .15), at(a, .2, .15), stone())
    def patch(a, b, lo, hi, mat, o=.025): sd.panel(m, a, b, lo, hi, rect(mat, b - a, hi - lo, r), o)
    fate = r.choices(["whole", "blocked", "slider", "torn", "tin", "tarp"], [3, 3, 3, 2, 2, 1])[0]
    if balcony and fate in ("blocked", "tin"): fate = "slider"
    if fate == "tarp": fate = "whole" if seen else fate; seen.append(1)   # one leak per building
    low = lambda tex, o=.05: sd.panel(m, c - R, c + R, sill, zs, rect(tex), o)
    if fate == "whole": half(r.choice(["hsun", "hsun2"])); low(r.choice(["hsash", "hsash2", "wtall"])); near and mould(lambda i: True)
    elif fate == "blocked":   # hollow blocks up to the crown, a small cheap window left in them
        half("block", .03); low("block", .03); near and mould(lambda i: r.random() < .8); wn = r.choice(["win1", "win5", "win6", "wgrill"]); k = min(1.1, w - .3); patch(c - k / 2 - .1, c + k / 2 + .1, sill + .1, sill + 1.2, "concrete", .045); sd.panel(m, c - k / 2, c + k / 2, sill + .2, sill + 1.1, rect(wn), .06)
        if full and r.random() < .6: sd.box(m, c - .33, c + .33, zs + .1, zs + .5, .22, rect("steel"), rect("steel"), True)   # and a hole for the aircon
    elif fate == "slider":   # an aluminium slider in the lower part, plywood or tin above
        half(r.choice(["door3", "iron_grey", "hsun2", "concrete"])); low("wslide" if r.random() < .6 else "wgrill"); near and mould(lambda i: i not in (1, 2) if n == 6 else True); near and sd.box(m, c - R - .05, c + R + .05, zs - .04, zs + .05, .1, rect("trim"), rect("trim"))
    elif fate == "torn":   # knocked out for something bigger, made good with cement; half an arch is still there
        a, b = max(u0 + .1, c - 1.35), min(u1 - .1, c + 1.35); patch(a, b, sill - .3, min(z1 - .1, zs + .75), "concrete"); near and mould(lambda i: i < n // 2); wn = r.choice(["win3", "win6", "wslide", "wsteel"]); k = min(2.1, b - a - .4); sd.panel(m, (a + b - k) / 2, (a + b + k) / 2, sill + .05, sill + 1.35, rect(wn), .17 if near else .06)
        if near: sd.box(m, (a + b - k) / 2 - .05, (a + b + k) / 2 + .05, sill - .05, sill + .05, .24, rect("concrete", k, .1, r), rect("concrete", .2, .1, r), True)
    elif fate == "tin":   # shut for good with whatever sheet was left over
        near and mould(lambda i: r.random() < .85); half("dark", .03); low("dark", .03)
        for k in range(2 if near else 1): x = c - R - .12 + (R + .05) * k; sd.panel(m, x, x + R + .2, sill - .15 + r.uniform(0, .2), zs + hh * r.uniform(.5, .8), rect(r.choice(IRONS), R + .2, 1.8, r), .13 + .02 * k, .02)
    else: half("hsun"); low("hsash2"); near and mould(lambda i: True); near and both_sides(m, sd.at(c - R - .1, sill + .1, .3), sd.at(c + R + .15, sill - .1, .34), sd.at(c + R + .1, zs + hh * .8, .08), sd.at(c - R - .1, zs + hh * .85, .08), rect("blue"))   # a tarpaulin for the leak
    if not near: return
    if not balcony and fate not in ("torn",): sd.box(m, c - R - .2, c + R + .2, sill - .14, sill, .2, stone(w, .15), stone(), True)
    if full and fate in ("whole", "slider", "tarp") and not balcony: [sd.box(m, c + e * (R + .1) - .1, c + e * (R + .1) + .1, sill, zs, .12, rect("hpil"), stone()) for e in (-1, 1) if fate == "whole" or r.random() < .6]
    if fate == "whole" and full: sd.box(m, c - .13, c + .13, zs + hh - .05, zs + hh + .32, .24, rect("hkey"), stone(), True)
    # cement where the plaster fell, blocks showing through, a sheet over the worst of it
    free = [(u0 + .05, c - R - .4), (c + R + .4, u1 - .05)]
    for a, b in free:
        if b - a > .35 and r.random() < .55: h = r.uniform(.5, 1.7); lo = r.uniform(z0 + .1, max(z0 + .2, z1 - h - .4)); patch(a, b, lo, lo + h, r.choice(["concrete", "block", "concrete", "iron_rust"]))
    if r.random() < .3: h = r.uniform(.35, .6); patch(max(u0 + .05, c - 1.3), min(u1 - .05, c + r.uniform(.2, 1.4)), sill - .75, sill - .2, r.choice(["block", "concrete"]))


def relic_whole(m, sd, full, top, floors, cuts, off, well, porch, ban, lod, r):
    """What runs along the whole of it: broken ledges, corner stones, props, pipes and wires."""
    if lod == 2: return
    fine = lod == 0; stone = lambda a=.4, b=.4: rect("aged", a, b, r); lines = [GROUND + FLOOR * k for k in range(floors)]; clear = lambda q: not (well and well[0] == q) and not off[q]
    for k, z in enumerate(lines):
        big = k in (floors - 1, floors - 3); h, d = (.26, .42) if big else (.16, .2)
        for q in range(len(cuts) - 1):
            a, b = cuts[q], cuts[q + 1]
            if q in porch and z < top: continue
            parts = [(a, well[1]), (well[2], b)] if well and well[0] == q else [(a, b)] if not off[q] or z >= top else []
            for u, v in parts:
                if r.random() < (.72 if big else .6):   # still there, perhaps not all of it
                    if v - u > 2.5 and r.random() < .4: cut = r.uniform(.45, .8); u, v = (u, u + (v - u) * cut) if r.random() < .5 else (v - (v - u) * cut, v)
                    sd.box(m, u, v, z - .02, z + h, d, rect("hcorn", v - u, 1, r), stone(1, .3), True)
                    if big and fine: sd.panel(m, u, v, z - .34, z - .02, rect("hdent", min(2.6, v - u), 1), .12)
                else:   # fell down: a scar of cement, and bits of iron
                    sd.panel(m, u, v, z - .1, z + h + .1, rect("concrete", v - u, .5, r), .03)
                    if fine: [sd.box(m, x, x + .03, z + .04, z + .07, r.uniform(.12, .3), rect("iron_rust", .1, .1, r), rect("iron_rust", .1, .1, r)) for x in [u + (v - u) * (i + .5) / 3 for i in range(3)]]
    for e in (.3, full - .3):   # corner stones, storey by storey, some made good in cement
        for k in range(floors):
            if off[0 if e < 1 else -1] and k: continue
            z0, z1 = (0 if k == 0 else lines[k - 1]), lines[k] - .02; gone = r.random() < .3
            if gone: sd.panel(m, e - .28, e + .28, z0, z1, rect("concrete", .6, 3, r), .02)
            else: sd.box(m, e - .28, e + .28, z0 + (.2 if k else 0), z1, .12, rect("hpil"), stone(.2, 3))
    if not fine: return
    ok = [q for q in range(len(cuts) - 1) if clear(q) and q not in porch]
    for q in r.sample(ok, min(3, len(ok))):   # pipes: orange, blue and grey, whatever the shop had, across anything in their way
        x = cuts[q] + r.uniform(.15, .4); tex = r.choice(["p_grey", "terra", "trim", "p_grey"]); zt = r.choice(lines[1:-1]) + 1.0; sd.box(m, x, x + .1, .1, zt, .14, rect(tex), rect(tex)); sd.box(m, x, x + r.uniform(.8, 2.4), zt - .1, zt, .16, rect(tex), rect(tex), True); sd.box(m, x + .2, x + .26, .1, top - 1.5, .1, rect("steel"), rect("steel"))
    if not ok: return
    q = r.choice(ok); u = (cuts[q] + cuts[q + 1]) / 2   # two timbers hold up a wall that began to lean
    for e in (-1.1, 1.1):
        a, b, c, d = sd.at(u + e - .1, 0, 1.3), sd.at(u + e + .1, 0, 1.3), sd.at(u + e + .1, 4.6, .06), sd.at(u + e - .1, 4.6, .06); both_sides(m, a, b, c, d, rect("door3"), .14)
        p, k = sd.at(u + e, -.1, 1.3), sd.at(u + e, 0, .06); both_sides(m, sd.at(u + e, 0, 1.36), sd.at(u + e, .16, 1.36), sd.at(u + e, 4.75, .05), sd.at(u + e, 4.55, .05), rect("door3"), .18)
    sd.box(m, u - 1.5, u + 1.5, 4.45, 4.65, .16, rect("door3"), rect("door3"), True)
    for z in (GROUND + .5, GROUND + FLOOR + .35):   # bundles of wire, sagging from nail to nail
        x = [full * k / 5 for k in range(6)]
        for u, v in zip(x, x[1:]):
            mid = (u + v) / 2; dz = r.uniform(.12, .35); [m.quad(sd.at(a, za, .2), sd.at(b, zb, .2), sd.at(b, zb + .045, .2), sd.at(a, za + .045, .2), rect("wire")) for a, za, b, zb in ((u, z, mid, z - dz), (mid, z - dz, v, z))]


def building(name, lod, mounts=None):
    if P[name].get("solo"): return SOLO[P[name]["solo"]](name, lod, mounts)
    s = P[name]; m = Mesh(); rnd = lambda tag: random.Random(f"{s['seed']}:{tag}"); paint = s["paint"]; W, D = s["w"] * CELL, s["d"] * CELL; ll, lr = s.get("lean", (0, 0)); mount = (lambda kind, x, y, z, turn=0: mounts.append(dict(kind=kind, x=round(x, 2), y=round(y, 2), z=round(z, 2), turn=turn))) if mounts is not None else (lambda *a, **k: None)
    x0, x1, yf, yb = -W / 2 + .02 - ll, W / 2 - .02 + lr, -D / 2 + .15 + s["set"], D / 2 - .15 - s["short"]; over = 1.0; yg = yf + over; top = GROUND + FLOOR * (s["floors"] - 1); X0, X1, cn = x0, x1, s.get("corner"); x0, x1 = x0 + (cn == "l"), x1 - (cn == "r"); full = x1 - x0; two = lambda a, b, c, d, uv: both_sides(m, a, b, c, d, uv)
    # ── ground ──
    r = rnd("ground")
    if lod < 2: flat(m, X0, X1, -D / 2, D / 2, .06, "concrete", r); [Side(a, b).panel(m, 0, W, -.6, .06, rect("concrete", 3, .6, r)) for a, b in (((-W / 2, -D / 2), (W / 2, -D / 2)), ((W / 2, D / 2), (-W / 2, D / 2)))]
    spans, gap = [(X0 + RC * (cn == "l"), X1 - RC * (cn == "r"))], None
    if "passage" in s: pw = 3.7 if "drive" in s else 1.8; g = x0 + .25 + s["passage"] * (full - .5 - pw); gap = (g, g + pw); spans = [q for q in ((x0, gap[0]), (gap[1], x1)) if q[1] - q[0] > .6]
    wide = [q for q in spans]; tot = sum(b - a for a, b in wide); shops = list(s["shops"]); bays = []
    if len(wide) == 1: a, b = wide[0]; bays = [(a + (b - a) * k / len(shops), a + (b - a) * (k + 1) / len(shops), sh) for k, sh in enumerate(shops)]
    if "half" in s: T = full / len(shops); bays = [(x0 + T * k, min(gap[0], x0 + T * (k + 1)), sh) for k, sh in enumerate(shops)]
    elif len(wide) > 1:
        n0 = min(len(shops) - 1, max(1, round(len(shops) * (wide[0][1] - wide[0][0]) / tot)))
        for (a, b), some in ((wide[0], shops[:n0]), (wide[1], shops[n0:])): bays += [(a + (b - a) * k / len(some), a + (b - a) * (k + 1) / len(some), sh) for k, sh in enumerate(some)]
    front = Side((x0, yg), (x1, yg)); "drive" in s and mount("drive", (gap[0] + gap[1]) / 2, 0, 0)
    for k, (a, b, (shop, sign)) in enumerate(bays):
        r = rnd(f"bay{k}"); w = b - a; door = lod < 2 and k == len(bays) - 1 and w > 5.2; tile = r.choice(["t_white", "t_green", "t_maroon", paint, paint]); fx = a - x0; sw = w - .5 - (1.3 if door else 0)
        big = shop in BIG
        if big: door = False; sw = w - .5
        front.panel(m, fx, fx + w, -.4, GROUND, rect("p_white" if "fascia" in s else tile, w, GROUND, r)); n = 1 if shop.startswith("shop") or shop.startswith("sari") else max(1, round(sw / 3.8))
        if big:   # real frames, a middle pillar with the menu, everything lit from inside
            n = max(1, int(sw / BIG[shop])); pil = 1.3 if n > 1 else 0; pw = min(BIG[shop] * 1.08, (sw - pil * (n - 1)) / n); e0 = fx + (w - pw * n - pil * (n - 1)) / 2; hh = 3.3; tr = rect("steel")
            for q in range(n):
                e = e0 + q * (pw + pil); uv = rect(shop); cut = min(1, pw / BIG[shop] * 1.12); cut = cut if cut < .8 else 1; uv = [(uv[0][0] + (u_ - uv[0][0]) * cut, v_) for u_, v_ in uv]; uv = [uv[1], uv[0], uv[3], uv[2]] if q % 2 or (k and bays[k - 1][2][0] == shop) else uv; front.panel(m, e, e + pw, .1, hh, uv, .03)
                if lod < 2:
                    front.box(m, e - .1, e + pw + .1, hh - .04, hh + .12, .28, tr, tr, True); front.box(m, e - .12, e, .06, hh, .22, tr, tr); front.box(m, e + pw, e + pw + .12, .06, hh, .22, tr, tr); front.box(m, e, e + pw, .06, .14, .1, tr, tr)
                if q and lod < 2: front.box(m, e - pil + .12, e - .12, .06, hh + .12, .2, rect(s.get("fascia", "p_white")), rect(s.get("fascia", "p_white"))); front.panel(m, e - pil / 2 - .5, e - pil / 2 + .5, 1.0, 2.4, rect("poster_manok"), .24)
            if shop == "shop_convenience" and lod < 2:   # ice for sale, gas tanks in a row
                X, Y = a + .45, yg - .75; block(m, X, X + 1.0, Y, Y + .7, .06, 1.25, rect("trim"), rect("trim")); Side((X, Y), (X + 1, Y)).panel(m, .2, .8, .45, 1.05, rect("label_ice"), .01)
                if lod == 0:
                    for q in range(3): cylinder(m, b - 1.35 + .38 * q, yg - .35, .16, .06, .72, rect("tank"))
        for q in range(0 if big else n): e = fx + .25 + sw * q / n; front.panel(m, e + .05, e + sw / n - .05, .08, 3.0, rect(shop), .05); shop.startswith("shut_") and rnd(f"shut{k}").random() < .7 and q == n - 1 and scribble(m, front, e + .25, .6, sw / n - .5, 1.5, .075, lod, rnd(f"spray{k}"))
        if door: front.panel(m, fx + w - 1.35, fx + w - .35, .08, 2.3, rect("door4"), .05)
        if sign:
            h = .95; sx0, sx1 = a - x0 + .2, b - x0 - .2
            if sign.startswith("ad_"): h = 1.15; sx1 = min(sx1, sx0 + h * A[sign]["w"] / A[sign]["h"] * 1.35)
            else: want = h * A[sign]["w"] / A[sign]["h"] * 1.3; mid = (sx0 + sx1) / 2; sx0, sx1 = max(sx0, mid - want / 2), min(sx1, mid + want / 2)
            if sign in BRAND: mid = (a + b) / 2 - x0; w2 = min(b - a - .3, 6.9); sx0, sx1, h = mid - w2 / 2, mid + w2 / 2, w2 / 5.5   # never stretched
            up = Side((x0, yf), (x1, yf)); trim = rect("dark")
            if big and s.get("fascia"): up.box(m, 0, full, GROUND - .42, GROUND - .1 + h, .14, rect(s["fascia"]), rect(s["fascia"]), True) if lod < 2 else up.panel(m, 0, full, GROUND - .42, GROUND - .1 + h, rect(s["fascia"]), .06)
            if lod < 2: up.box(m, sx0, sx1, GROUND - .3, GROUND - .3 + h, FORWARD.get(s.get("luma"), .42 if big else .18), rect(sign), rect(s.get("fascia", "navy")) if "blade" in s and sign in ("sign_convenience", "sign_fastfood") else trim, True)
            else: up.panel(m, sx0, sx1, GROUND - .3, GROUND - .3 + h, rect(sign), FORWARD.get(s.get("luma"), .12))
        night = not shop.startswith("shut")   # closed shops stay dark
        if night:
            mount("light_shop", (a + b) / 2, yf - .5, 3.4); sign and mount("light_facade", (a + b) / 2, yf - 1.1, GROUND + 1.6)
            if lod == 0 and sign:   # lamps on arms over the sign
                p = Side((x0, yf), (x1, yf)); zl = GROUND + (1.05 if sign in BRAND else .85)
                for e in ((a + b) / 2 - x0 - w * .22, (a + b) / 2 - x0 + w * .22): p.box(m, e - .02, e + .02, zl, zl + .04, .8, rect("steel"), rect("steel")); m.quad(p.at(e - .16, zl - .03, .85), p.at(e + .16, zl - .03, .85), p.at(e + .16, zl + .08, .62), p.at(e - .16, zl + .08, .62), rect("steel")); m.quad(p.at(e - .16, zl + .06, .62), p.at(e + .16, zl + .06, .62), p.at(e + .16, zl - .05, .85), p.at(e - .16, zl - .05, .85), rect("lamp"))
        if night and lod < 2:
            u, v = a + .3, b - .3; m.quad((u, yf + .1, GROUND - .02), (u, yg - .05, GROUND - .02), (v, yg - .05, GROUND - .02), (v, yf + .1, GROUND - .02), rect("soffit")); m.quad((u, yf + .3, .07), (v, yf + .3, .07), (v, yg - .03, .07), (u, yg - .03, .07), [rect("pave")[k] for k in (0, 1, 2, 3)])
            for q in range(max(1, round(w / 4))): c = a + w * (q + .5) / max(1, round(w / 4)); block(m, c - .6, c + .6, yf + .5, yf + .58, GROUND - .12, GROUND - .03, rect("lamp"), faces="frbl"); m.quad((c - .6, yf + .5, GROUND - .12), (c - .6, yf + .58, GROUND - .12), (c + .6, yf + .58, GROUND - .12), (c + .6, yf + .5, GROUND - .12), rect("lamp"))
        if lod == 0 and "fascia" not in s and "blade" not in s and "luma" not in s and r.random() < .3:   # awning over the pavement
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
        if "half" in s: pass   # it has a sign on a bracket
        elif "drive" in s: c = (g0 + g1) / 2; up = Side((x0, yf), (x1, yf)); up.box(m, c - x0 - .55, c - x0 + .55, 2.98, 4.08, FORWARD.get(s.get("luma"), .2), rect("blade_parking"), rect("steel"), True)
        else: two((g0 + .1, yf - .1, 2.45), (g1 - .1, yf - .1, 2.45), (g1 - .1, yf - .1, 2.95), (g0 + .1, yf - .1, 2.95), rect("yellow")) if lod == 0 else None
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
    seen = []; was = RELIC.get(s.get("luma"))   # the back of a building that was grand once
    if was: off = [o if o and q == next((k for k in range(nb) if off[k]), -1) else 0. for q, o in enumerate(off)]   # one room pushed out, no more
    dv = min(1.5, room + .25)
    tj = rnd("jovi"); spots = [e for e in (.3, full - 4.9) if full > 5.1 and not (gap and e < ban[1] + .1 and e + 4.6 > ban[0] - .1) and not (well and e < well[2] + .05 and e + 4.6 > well[1] - .05)]; jovi = tj.choice(spots) if lod < 2 and spots and tj.random() < .75 else None
    for z in range(s["floors"]):   # raw, patched, doors to the alley
        z0, z1 = (0 if z == 0 else GROUND + FLOOR * (z - 1)), GROUND + FLOOR * z
        if lod == 2: back.panel(m, 0, full, z0 - (.4 if z == 0 else 0), z1, rect("concrete", full, z1 - z0, r)); continue
        for q in range(nb):
            o = off[q] if z else 0.; mat = r.choice(rough + ["block", "iron_rust", paint if paint[0] == "p" else "concrete"]); mat = mat if not was or o and z else r.choices(["aged", was, "concrete", "block"], [6, 3, 1, 1])[0]; segs = [(cuts[q], cuts[q + 1], z0)]
            if z == 0 and gap and meets(q, *ban): segs = [(u, v, 0) for u, v in ((cuts[q], max(cuts[q], ban[0])), (min(cuts[q + 1], ban[1]), cuts[q + 1])) if v - u > .02] + [(max(cuts[q], ban[0]), min(cuts[q + 1], ban[1]), 3.0)]
            if well and well[0] == q: segs = [(cuts[q], well[1], z0), (well[2], cuts[q + 1], z0)]
            for u, v, zz in segs: back.panel(m, u, v, zz - (.4 if zz == 0 else 0), z1, rect(mat, v - u, z1 - zz, r), o)
            if hall(q) and z == 0 or well and well[0] == q: continue
            if z == 0 and jovi is not None and meets(q, jovi, jovi + 4.6): continue
            if was and not (o and z) and not (z == 0 and q in free and r.random() < .3):
                relic(m, back, cuts[q], cuts[q + 1], z0, z1, z, q, lod, rnd(f"relic{z}{q}"), was, q in porch and vz[q][0] <= z < vz[q][1], seen)
                if lod == 0 and z and q not in porch:
                    k = rnd(f"home{z}{q}").random()
                    if k > .72: washing(m, lambda u, v: back.at(u, v, .5), cuts[q] + .2, cuts[q + 1] - .2, z0 + .8, rnd(f"wash{z}{q}"))
                    elif k > .4: mount("aircon", *back.at(cuts[q] + .45, 0, .1)[:2], z0 + .5, 180)
                continue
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
            u, v = cuts[q] + .12, cuts[q + 1] - .12; v0, v1 = vz[q]; ztop = GROUND + FLOOR * (v1 - 1); t2 = rnd(f"porch{q}"); solid = t2.random() < .45; rail = t2.choice([paint, "p_white", "block"]) if solid else "balus" if was else "wgrill"; dp = dv * t2.uniform(.8, 1)
            for z in range(v0, v1):
                z0 = GROUND + FLOOR * (z - 1); back.box(m, u, v, z0 - .14, z0 + .02, dp, rect("concrete", v - u, .16, t2), rect("concrete", 1.5, 1.2, t2), True); g0, g1 = z0 + .02, z0 + .95; uv = rect(rail, v - u, .9, t2) if solid else rect(rail)
                if solid:
                    two(a(u, g0, dp - .04), a(v, g0, dp - .04), a(v, g1, dp - .04), a(u, g1, dp - .04), uv); side = rect(rail, dp, .9, t2)
                    two(a(u + .02, g0), a(u + .02, g0, dp - .04), a(u + .02, g1, dp - .04), a(u + .02, g1), side); two(a(v - .02, g0, dp - .04), a(v - .02, g0), a(v - .02, g1), a(v - .02, g1, dp - .04), side)
                else:
                    ink = "dark" if was else "trim"; grille(m, lambda x, h: a(x, h, dp - .04), u, v, g0, g1, lod, ink, collars=bool(was)); [grille(m, lambda x, h, e=e: a(e, h, x), 0, dp - .04, g0, g1, lod, ink, collars=False, step=.18) for e in (u + .02, v - .02)]
                if lod == 0:
                    if t2.random() < .6: back.box(m, (u + v) / 2 - .09, (u + v) / 2 + .09, z0 + 2.45, z0 + 2.6, .14, rect("lamp"), rect("lamp"), True)
                    if t2.random() < .75: washing(m, lambda x, h: back.at(x, h, dp - .15), u + .1, v - .1, z0 + 2.15, rnd(f"line{z}{q}"), True)
                    if t2.random() < .5:
                        n = t2.choice([1, 2, 2, 3]); [mount("pot", *a(u + .45 + (v - u - .9) * (k + t2.uniform(.2, .8)) / n, 0, dp - .36)[:2], z0 + (.4 if solid else .02), t2.randrange(360)) for k in range(n)]
            for e in (u, v - .14): block(m, *(sorted((a(e, 0)[0], a(e + .14, 0)[0]))), yb + dp - .2, yb + dp - .06, -.3, ztop - .33, rect("trim"))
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
    if was: relic_whole(m, back, full, top, s["floors"], cuts, off, well, porch, ban if gap else None, lod, rnd("relic"))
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
    if mounts is not None: worn(name, mounts, x0, x1, yf, yb, top, not cn and not s.get("club") and "neon" not in s and not s.get("glass") and "luma" not in s, jovi)
    if cn:
        if jovi is not None: graffiti(m, back, jovi, .4, 4.6, 1.3, .045, lod, rnd("scribble"), name + "back", 2.5)
        eskina(m, s, lod, X0, X1, yf, yb, over, top, rnd("eskina"), mount); return finish(m, name, mounts)
    fr = Side((x0, yf), (x1, yf)); r = rnd("front"); nb = max(2, round(full / 3.9)); bw = full / nb; style = r.choice(["ledge", "pier", "plain"]); picks = [r.choice(WIN) for _ in range(3)]
    if "luma" in s: luma(m, s, lod, fr, full, top, r, mount); lod < 2 and s["luma"] in ("belle", "stone", "balcon") and arcade(m, s, lod, fr, full, bays if "half" not in s else [*bays[:-1], (bays[-1][0], x1, None)], x0, rnd("arcade"))
    if "half" in s and lod < 2: gateway(m, fr, gap[0] - x0, gap[1] - x0, yg - yf, lod, mount)
    b0, b1, zb0, zb1, out = 0, 0, 1, s["floors"], .55   # a run of bays that stands out from the front
    if lod < 2 and s["bay"] > .3 and "luma" not in s and not s.get("glass") and "neon" not in s:
        t = rnd("push"); c = max(1, round(nb * t.uniform(.4, .6))); b0 = t.choice([0, nb - c]); b1 = b0 + c; zb0 = 1 if s["floors"] < 4 else t.choice([1, 2]); zb1 = s["floors"] - (1 if s["floors"] > 3 and t.random() < .4 else 0); out = t.uniform(.4, .75)
        e, g, z0, z1 = bw * b0 + .02, bw * b1 - .02, GROUND + FLOOR * (zb0 - 1) + (1.05 if zb0 == 1 else 0), GROUND + FLOOR * (zb1 - 1); a = fr.at; sidew = rect(paint, out, 3, t)
        m.quad(a(e, z0), a(e, z0, out), a(e, z1, out), a(e, z1), sidew); m.quad(a(g, z0, out), a(g, z0), a(g, z1), a(g, z1, out), sidew); m.quad(a(e, z0), a(g, z0), a(g, z0, out), a(e, z0, out), rect("p_grey", g - e, out, t)); m.quad(a(e, z1, out), a(g, z1, out), a(g, z1 + .12), a(e, z1 + .12), rect("concrete", g - e, out, t))
    pushed = lambda z, q: out if b0 <= q < b1 and zb0 <= z < zb1 else 0.
    plain = fr
    tenants = rnd("tenants"); offices = tenants.sample(["ten_malabanan", "ten_tatay", "ten_notaryo", "ten_japan", "ten_caregiver", "ten_nursing"], tenants.choice([0, 1, 1, 2, 3] if full > 9 else [0, 0, 1, 1]))   # who rents upstairs
    doors = {}
    if lod < 2 and not s.get("club") and not s.get("glass"):
        cells = [(z, q) for z in range(1, s["floors"]) for q in range(nb) if z not in s.get("balcony", ()) and not ("neon" in s and z == 1)]; tenants.shuffle(cells); doors = {c: o for c, o in zip(cells, offices) if not ("high" in s and o.replace("ten_", "board_") == s["high"][0])}   # with the long board up, the small plate goes
    for z in range(1, s["floors"] if "luma" not in s else 0):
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
                kind_ = r.choice([paint, "p_white", "wgrill"]); face = rect(kind_, bw - .2, 1, r); u, v, t2 = e + .1, e + bw - .1, rnd(f"balcony{z}{q}"); tiles = t2.choice(["concrete", "concrete", "t_maroon", "t_green"]); ground = rect(tiles, bw - .4, .75, t2)
                if kind_ == "wgrill":   # a slab and a steel railing
                    fr.box(m, u, v, z0 - .1, z0 + .04, .85, rect("trim"), rect("trim"), True); fr.panel(m, u + .06, v - .06, z0 + .041, z0 + .042, ground, .8, -.8)
                    grille(m, lambda x, h, k=fr: k.at(x, h, .8), u + .03, v - .03, z0 + .04, z0 + .95, lod); [grille(m, lambda x, h, e=e2, k=fr: k.at(e, h, x), 0, .7, z0 + .04, z0 + .95, lod, collars=False) for e2 in (u + .03, v - .03)]
                else: fr.tub(m, u, v, z0 - .1, z0 + .92, .85, face, rect("trim"), z0 + .04, ground, rect(kind_, bw - .4, .85, t2))
                if lod == 0 and r.random() < .5: ([mount("pot", *fr.at(e + .6 + 1.05 * k, 0, .55)[:2], z0 + .04, 90 * k + 40) for k in range(2)] if r.random() < .4 else washing(m, lambda u, v, k=fr: k.at(u, v, .7), e + .15, e + bw - .15, z0 + 2.2, rnd(f"front{z}{q}"), True))
            else:
                fr.panel(m, c, c + ww, z0 + 1.0, z0 + 1.0 + wh, rect(wn), .05)
                if (z, q) in doors: mid = c + ww / 2; fr.panel(m, mid - .8, mid + .8, z0 + 1.42, z0 + 1.95, rect(doors[z, q]), .1)
                if lod == 0 and roll < .3 and not ("high" in s and z == s["high"][1] - 1): fr.box(m, c - .15, c + ww + .15, z0 + 1.05 + wh, z0 + 1.2 + wh, .55, rect("trim"), rect("trim"), True)
                elif lod == 0 and roll < .6 and z > (2 if any(x.startswith("ad_wide") for x in s.get("ads", ())) else 1): mount("aircon", *fr.at(c + ww / 2, 0, .1)[:2], z0 + .35)
        fr = plain
        if lod < 2 and style == "ledge" and b1 == b0: fr.box(m, 0, full, z0 - .1, z0 + .12, .16, rect("trim"), rect("trim"), True)
    if lod < 2 and style == "pier" and b1 == b0 and "luma" not in s:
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
    if "high" in s:   # a firm with the money for a long board between two upper floors, on the flat part of the front
        sign, z = s["high"]; w = 5.6; h = w * A[sign]["h"] / A[sign]["w"]; z = GROUND + FLOOR * (z - 1) - .2; spans = [(0, bw * b0), (bw * b1, full)] if b1 > b0 else [(0, full)]; a, b = max(spans, key=lambda q: q[1] - q[0]); e = a + .7 if b - a > w + 1.4 else (a + b - w) / 2
        fr.box(m, e, e + w, z, z + h, .2, rect(sign), rect("steel"), True) if lod < 2 else fr.panel(m, e, e + w, z, z + h, rect(sign), .12)
        if mounts is not None: mounts[:] = [q for q in mounts if q["kind"].startswith("light") or not (q["y"] < yf + .6 and x0 + e - .6 < q["x"] < x0 + e + w + .6 and z - 1.0 < q["z"] < z + h + .2)]   # nothing in front of it
    # ── top ──
    r = rnd("top"); kind = s["top"]
    if kind in ("deck", "penthouse"):
        ph = 1.0
        if wx: flat(m, x0, wx[0], yf, yb, top, "concrete", r); flat(m, wx[1], x1, yf, yb, top, "concrete", r); flat(m, wx[0], wx[1], yf, wx[2], top, "concrete", r)
        else: flat(m, x0, x1, yf, yb, top, "concrete", r)
        edge = [((x0, yf), (x1, yf), paint), ((x1, yf), (x1, yb), "concrete"), *([((x1, yb), (x0, yb), "block")] if not wx else [((x1, yb), (wx[1], yb), "aged" if was else "block"), ((wx[1], yb), (wx[1], wx[2]), "block"), ((wx[1], wx[2]), (wx[0], wx[2]), "block"), ((wx[0], wx[2]), (wx[0], yb), "block"), ((wx[0], yb), (x0, yb), "aged" if was else "block")]), ((x0, yb), (x0, yf), "concrete")]
        for a, b, mat in edge:
            sd = Side(a, b); n = max(1, round(sd.len / 4)) if lod == 0 else 1
            own = s.get("luma") == "belle" and a[1] == b[1] == yf   # that front brings its own top
            for q in range(0 if own else n): sd.panel(m, sd.len * q / n, sd.len * (q + 1) / n, top, top + ph, rect(mat, sd.len / n, ph, r))
            if lod < 2: own or sd.panel(m, 0, sd.len, top + ph, top + ph + .001, rect("trim"), 0, -.15); q = Side(b, a); own or q.panel(m, .15, q.len - .15, top, top + ph, rect("concrete", 3, 1, r), .15)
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
    if "beams" in s:
        for bx in (-3.75, 0, 3.75): block(m, bx - .2, bx + .2, yf + .65, yf + 4.1, top, top + s["beams"], rect("concrete", 3, .5, r), rect("concrete", 3, .4, r)) if lod < 2 else None
    if mounts is not None:
        for size, art, bx, by, up, turn in s.get("roofads", ()): mounts.append(dict(kind=f"billboard_{size}_{art}", x=round(bx, 2), y=round(by if size == "wallhuge" else yf + by, 2), z=round(up if size == "wallhuge" else top + up, 2), turn=turn))
    if lod == 0:   # the tangle of cables along the front, close view only
        for q in range(3):
            z = GROUND + .95 + .16 * q; a, b, c = (x0, yf - .3, z), (0, yf - .34, z - .25 - .1 * q), (x1, yf - .3, z + .05)
            for u, v in ((a, b), (b, c)): two(u, v, (v[0], v[1], v[2] + .035), (u[0], u[1], u[2] + .035), rect("wire"))
    if lod < 2:   # JON BON JOVI was here. Nobody knows who writes it.
        t = rnd("jovi"); th = 1.3; tw = 4.6; tag = lambda sd, x, z, o, tall=2.5, odds=.3: graffiti(m, sd, x, z, tw, th, o, lod, random.Random(f"{name}{x:.1f}{z:.1f}"), f"{name}{x:.1f}{z:.1f}", tall, odds)
        if jovi is not None: tag(back, jovi, .45, .045)
        for lean, a, b in ((ll, (x0, yb), (x0, yf)), (lr, (x1, yf), (x1, yb))):
            if lean: sd = Side(a, b); tag(sd, 5.3, .45, .045)
        if gap: tag(Side((gap[0], yg), (gap[0], yb)), 3.2, .6, .045)
        if s["floors"] > 3 and not (ll or lr) and t.random() < .7: sd = Side((x1, yf), (x1, yb)) if t.random() < .5 else Side((x0, yb), (x0, yf)); tag(sd, 4, top - 1.9, .03, 1.3, 0)   # high up, where nobody could reach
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
# money went; bits = a lean-to or two and the rest left open; cars = real parking, for the buildings with a driveway: the bays themselves are the game's own
Y = {}
for _k, (_w, _d, _kind) in enumerate([(1, 1, "wall"), (1, 1, "steps"), (1, 1, "bits"), (2, 1, "wall"), (2, 1, "steps"), (2, 1, "bits"), (3, 1, "wall"), (3, 1, "steps"),
                                      (1, 2, "wall"), (1, 2, "wing"), (1, 2, "steps"), (1, 2, "bits"), (2, 2, "row"), (2, 2, "wing"), (2, 2, "steps"), (2, 2, "bits"), (3, 2, "row"), (3, 2, "steps"), (3, 2, "wing"),
                                      (1, 3, "wing"), (1, 3, "steps"), (1, 3, "row"), (2, 3, "row"), (2, 3, "steps"), (2, 3, "wing"), (3, 3, "steps"), (3, 3, "row"),
                                      (1, 1, "wall"), (2, 1, "steps"), (3, 1, "bits"), (1, 2, "wall"), (2, 2, "cars"), (2, 2, "cars"), (3, 2, "cars"), (1, 3, "steps"), (2, 3, "wing"), (3, 3, "steps")], 1): Y[f"KLYLikod{_k:02}"] = dict(w=_w, d=_d, kind=_kind, seed=5000 + 53 * _k)
RAW = ["block", "block", "concrete", "p_grey", "iron_rust", "iron_brown", "p_mint", "p_pink", "p_cream", "f_sky", "f_lime"]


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
        t = random.Random(f"{s['seed']}{x:.1f}{y:.1f}"); n = max(1, round(w / 1.05)); [mount("pot_big", x + w * (k + .5) / n + t.uniform(-.12, .12), y + t.uniform(-.15, .15), .07, t.randrange(360)) for k in range(n)]
    def jovi(a, b, out, x=None):   # that name again, on the same wall as the other tags
        sd = Side(a, b)
        if lod < 2 and sd.len > 5: e = (sd.len - 4.6) * (plan.uniform(.1, .9) if x is None else x); graffiti(m, sd, e, .3, 4.6, 1.35, out + .02, lod, plan, f"{s['seed']}{a[0]:.0f}{b[1]:.0f}", 1.7, .22)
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
                grille(m, lambda x, h: sd.at(x, h, 1.05), 0, sd.len, z0, z0 + .92, lod, "trim", .17, False)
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
    elif kind == "cars":   # walls around and lamps. The mod lays the gravel on the ground, the bays on it are the game's own: build_data.py says where
        mat = plan.choice(["block", "iron_rust", "concrete"]); fence((X1, Y0), (X1, Y1), 2.1, "block"); fence((X0, Y1), (X0, Y0), 2.1, plan.choice(["block", "concrete"])); fence((X1, Y1), (X0, Y1), 2.3, mat); jovi((X1, Y1), (X0, Y1), .02); jovi((X0, Y1), (X0, Y0), .02)
        if int(name[-1]) % 2:   # tin over the back row
            a, b, y0, y1 = X0 + .15, X1 - .15, Y1 - 6.0, Y1 - .15; k = max(1, round((b - a) / 3)); main = plan.choice(IRONS)
            for q in range(k if lod == 0 else 1):
                u, v = (a + (b - a) * q / k, a + (b - a) * (q + 1) / k) if lod == 0 else (a, b); m.quad((u, y0, 3.0), (v, y0, 3.0), (v, y1, 2.6), (u, y1, 2.6), rect(main if q % 3 else plan.choice(IRONS), v - u, 5.8, r))
            if lod < 2: m.quad((b, y0, 2.96), (a, y0, 2.96), (a, y1, 2.56), (b, y1, 2.56), rect("dark")); [block(m, x - .06, x + .06, yy - .06, yy + .06, 0, zz, rect("steel")) for x in (a + .08, b - .08) for yy, zz in ((y0 + .1, 2.95), (y1 - .2, 2.6))]
        if lod < 2: [(block(m, x - .06, x + .06, Y0 + 7.8 - .06, Y0 + 7.8 + .06, 0, 4.2, rect("steel")), block(m, x - .3 * e if e > 0 else x, x if e > 0 else x + .3, Y0 + 7.6, Y0 + 8.0, 4.1, 4.2, rect("lamp"), rect("steel"))) for x, e in ((X0 + .25, -1), (X1 - .25, 1))]
        mount("light_alley", X0 + 1.4, Y0 + 7.8, 3.9); mount("light_shop", X1 - 1.4, Y0 + 7.8, 3.9)
        if s["w"] > 3:   # two posts in the middle as well, against the back wall
            for x in (-8, 8): lod < 2 and (block(m, x - .06, x + .06, Y1 - .3, Y1 - .18, 0, 4.6, rect("steel")), block(m, x - .35, x + .35, Y1 - .8, Y1 - .3, 4.5, 4.6, rect("lamp"), rect("steel"))); mount("light_shop", x, Y1 - 1.6, 4.2)
        worn_("tag", (X0 + X1) / 2, Y1, 1.3, 180, W, 5.2); worn_("tag", X1, Y0 + D / 2, 1.2, 90, 10.2, 5.2); worn_("tag", X0, Y0 + D / 2, 1.2, -90, 10.2, 5.2); worn_("vine", X1 - 1.6, Y1, 0, 180, 2.2, 5.2)
    elif kind == "court": court(m, s, lod, X0, X1, Y0, Y1, r, plan, wall, fence, pad, shack, line, drums, green, jovi, worn_, mount)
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


def court(m, s, lod, X0, X1, Y0, Y1, r, plan, wall, fence, pad, shack, line, drums, green, jovi, worn_, mount):
    """What an old hotel kept behind its front: a wing of rooms with open galleries, a block for the staff across the end, a stair tower, the kitchens, all around a yard."""
    near, full = lod < 2, lod == 0; stone = lambda w=1, h=1: rect("aged", w, h, r); conc = lambda w=2, h=2: rect("concrete", w, h, r); G, F = 3.7, 3.05; pad(X0, X1, Y0, Y1); Y1 -= .7   # room for the washing over the edge
    def rail(sd, a, b, z, o, tex="dark"): grille(m, lambda x, h: sd.at(x, h, o), a, b, z, z + .95, lod, tex, .17, tex == "dark")
    def opening(sd, c, z, tex, w, h, trim=True, o=.0):
        sd.panel(m, c - w / 2, c + w / 2, z, z + h, rect(tex), o + .05)
        if trim and full: sd.box(m, c - w / 2 - .16, c + w / 2 + .16, z + h, z + h + .14, o + .14, stone(w, .2), stone(.2, .2), True); z % 1 < .001 or sd.box(m, c - w / 2 - .14, c + w / 2 + .14, z - .1, z, o + .16, stone(w, .2), stone(.2, .2), True)
    def pipe(x, y, z0, z1, q=.06, tex="p_grey"): full and block(m, x - q, x + q, y - q, y + q, z0, z1, rect(tex, .2, 3, r))
    cream = "aged"; at = lambda sd, e, z, o: sd.at(e, z, o)
    # ── the long wing on the left, galleries to the yard ──
    xa, xb, ya, yb, n = X0, X0 + 6.3, Y0 + .05, Y0 + 16.4, 4; top = G + F * (n - 1); gal = 1.55; L = yb - ya
    side = Side((xb, ya), (xb, yb)); outer = Side((xa, yb), (xa, ya)); wall((xb, ya), (xb, yb), -.3, G, cream); wall((xa, yb), (xa, ya), -.4, G, "block"); wall((xb, yb), (xa, yb), -.3, top, "concrete")
    for z in range(1, n): zz = G + F * (z - 1); wall((xb, ya), (xb, yb), zz, zz + F, "f_butter" if z % 2 else "p_cream"); wall((xa, yb), (xa, ya), zz, zz + F, ["concrete", "p_cream", "concrete"][z - 1])
    rooms = 5; b = L / rooms
    for z in range(n):
        zz = 0 if z == 0 else G + F * (z - 1)
        if z:   # the gallery: slab, rail, posts, washing over the rail
            if near: side.box(m, 0, L, zz - .2, zz + .02, gal, stone(4, .3), conc(4, 1), True); rail(side, 0, L, zz + .02, gal - .05)
            else: side.panel(m, 0, L, zz - .2, zz + .05, stone(4, .3), gal); rail(side, 0, L, zz + .02, gal)
        for k in range(rooms):
            c = b * (k + .5)
            if near: side.panel(m, c - 1.15, c - .25, zz + .04, zz + 2.1, rect(["door1", "door3", "door4"][(k + z) % 3]), .04); full and side.panel(m, c - 1.15, c - .25, zz + 2.1, zz + 2.55, rect("hsun" if (k + z) % 2 else "hsun2"), .04)
            w = 1.3; z and near and side.panel(m, c + .05, c + .05 + w, zz + .85, zz + 2.4, rect("hsash" if (k * 2 + z) % 3 else "wslide"), .04); not z and near and side.panel(m, c + .05, c + 1.45, .9, 2.5, rect("wgrill"), .04)
            if near and (k + z) % 5 != 4: outer.panel(m, L - c - .7, L - c + .7, zz + 1.0, zz + 2.35, rect(["wsteel", "hsteel", "wgrill", "wslide"][(k * 3 + z) % 4]), .05); full and outer.box(m, L - c - .8, L - c + .8, zz + .86, zz + 1.0, .12, stone(1.6, .2), stone(.2, .2), True)
            if (k * 3 + z) % 4 in (0, 1): t = random.Random(f"pot{z}{k}"); [mount("pot_big" if z == 0 else "pot", xb + (gal - .32 if z else .5) + t.uniform(-.05, .05), ya + b * k + e + t.uniform(-.2, .2), zz + .03 if z else .07, t.randrange(360)) for e in ((.55, 1.35) if t.random() < .5 else (.6,))]
            if z and (k * 2 + z) % 3 == 0: mount("aircon", xa, ya + c + 1.0, zz + .9, -90)
            if z and (k + z) % 2 == 0: mount("aircon", xb, ya + c + 1.2, zz + 2.3, 90) if (k + z) % 4 == 0 else (full and washing(m, lambda u, v: (xb + gal - .3, ya + u, v), b * k + .2, b * (k + 1) - .2, zz + 1.95, random.Random(f"{s['seed']}g{z}{k}"), True))
    if near:   # stone piers below, with arches between them, thinner posts above, a carved head on each
        for k in range(rooms + 1):
            c = min(max(b * k, .2), L - .2); x, y, _ = side.at(c, 0, gal - .16); block(m, x - .2, x + .2, y - .2, y + .2, 0, G - .2, rect("hpil"), stone()); block(m, x - .09, x + .09, y - .09, y + .09, G, top + .1, stone(.2, 3), stone()); full and block(m, x - .27, x + .27, y - .27, y + .27, G - .62, G - .2, rect("hcap"), stone())
        for k in range(rooms):   # spandrels of the arches
            a0, a1 = b * k + .4, b * (k + 1) - .4; c, w = (a0 + a1) / 2, (a1 - a0) / 2; e = 8 if full else 4; p = [(c + w * math.cos(math.pi * q / e), 2.3 + 1.0 * math.sin(math.pi * q / e)) for q in range(e + 1)]
            for (x, z), (x2, z2) in zip(p, p[1:]): both_sides(m, side.at(x2, z2, gal), side.at(x, z, gal), side.at(x, G - .2, gal), side.at(x2, G - .2, gal), stone(.5, 1), .2); full and m.quad(side.at(x, z, gal), side.at(x2, z2, gal), side.at(x2, z2, gal - .2), side.at(x, z, gal - .2), stone(.5, .2))
    # its roof: clay tiles, the ridge along the wing, hipped at the far end
    e0, e1, y0, y1, zt, rz = X0, xb + gal + .35, ya, yb + .4, top + .1, top + 2.3; mid = (e0 + e1) / 2; k = 5 if full else 1; ye = y1 - 3.0
    for q in range(k): u, v = y0 + (ye - y0) * q / k, y0 + (ye - y0) * (q + 1) / k; m.quad((e1, u, zt), (e1, v, zt), (mid, v, rz), (mid, u, rz), rect("tile")); m.quad((e0, v, zt), (e0, u, zt), (mid, u, rz), (mid, v, rz), rect("tile"))
    t = rect("tile"); m.tri((e1, ye, zt), (e1, y1, zt), (mid, ye, rz), [t[0], t[1], t[3]]); m.tri((e0, y1, zt), (e0, ye, zt), (mid, ye, rz), [t[0], t[1], t[2]]); m.tri((e1, y1, zt), (e0, y1, zt), (mid, ye, rz), [t[0], t[1], t[2]])
    if near: m.quad((e0, y0, zt - .03), (e0, y1, zt - .03), (e1, y1, zt - .03), (e1, y0, zt - .03), rect("dark")); block(m, mid - .12, mid + .12, y0, ye, rz - .06, rz + .1, rect("tile", .3, 3, r), rect("tile", .3, 3, r)); m.tri((e0, y0, zt), (e1, y0, zt), (mid, y0, rz), [q for q in stone(3, 2)[:3]])
    if full:   # two little dormers to let the heat out
        for y in (y0 + 3.4, y0 + 9.0): x = mid + 1.3; block(m, x, x + 1.35, y - .5, y + .5, zt + .5, rz - .15, stone(1, 1), rect("steel")); Side((x + 1.35, y - .5), (x + 1.35, y + .5)).panel(m, .12, .88, zt + .8, rz - .3, rect("breeze"), .02)
    # ── the staff block across the end ──
    a, c0, d0, f = X0, X0 + 15.2, yb + .02, 3; h = G - .4 + 2.95 * (f - 1); rear = Side((c0, Y1), (a, Y1)); fro = Side((a, d0), (c0, d0)); fz = lambda z: 0 if z == 0 else G - .4 + 2.95 * (z - 1); w_ = c0 - a
    for z in range(f):
        lo, hi = fz(z) - (.4 if z == 0 else 0), fz(z + 1); wall((a + 6.3, d0), (c0, d0), lo, hi, ["block", "p_mint", "p_cream"][z]); wall((c0, d0), (c0, Y1), lo, hi, ["concrete", "block", "p_cream"][z]); wall((c0, Y1), (a, Y1), lo, hi, ["block", "concrete", "iron_rust"][z]); wall((a, Y1), (a, d0), lo, hi, ["block", "concrete", "block"][z])
        nb = 5; bw = w_ / nb
        for k in range(nb):
            c = bw * (k + .5)
            if near: zz = fz(z); rear.panel(m, c - .8, c + .8, zz + 1.0, zz + 2.3, rect(["wslide", "wgrill", "cage", "wsteel", "win6"][(k * 2 + z) % 5]), .05) if (k, z) != (1, 0) else rear.panel(m, c - .5, c + .5, .05, 2.1, rect("door3"), .05)
            if z and (k + z) % 2: mount("aircon", *rear.at(c + 1.15, 0, .0)[:2], fz(z) + .9, 180)
            if z and full and (k + z) % 2 == 0:   # washing on poles pushed out of the window, a bit of tin over it
                washing(m, lambda u, v: rear.at(u, v, .7), c - 1.3, c + 1.3, fz(z) + 1.0, random.Random(f"{s['seed']}r{z}{k}"), True); [both_sides(m, rear.at(c + q, fz(z) + 1.0, 0), rear.at(c + q, fz(z) + 1.0, .75), rear.at(c + q, fz(z) + 1.05, .75), rear.at(c + q, fz(z) + 1.05, 0), rect("steel")) for q in (-1.3, 1.3)]; m.quad(rear.at(c - 1, fz(z) + 2.4, .7), rear.at(c + 1, fz(z) + 2.4, .7), rear.at(c + 1, fz(z) + 2.75, 0), rear.at(c - 1, fz(z) + 2.75, 0), rect(IRON_[(k + z) % 3], 2, .8, r))
        if z and near:   # the walk on the yard side
            fro.box(m, 9.6, w_, fz(z) - .16, fz(z), 1.1, conc(4, .2), conc(4, 1), True); rail(fro, 9.6, w_, fz(z), 1.05, "trim"); [fro.panel(m, u, u + .9, fz(z) + .02, fz(z) + 2.05, rect("door3" if u > 12 else "door1"), .04) for u in (10.1, 12.9)]; fro.panel(m, 11.2, 12.6, fz(z) + 1, fz(z) + 2.2, rect("win3"), .04)
    if near: [fro.panel(m, u, u + .95, .05, 2.05, rect("door4"), .04) for u in (10.3, 13.4)]; x, y, _ = fro.at(w_ - .2, 0, 1.0); block(m, x - .08, x + .08, y - .08, y + .08, 0, fz(2), rect("steel"))
    flat(m, a, c0, d0, Y1, h, "concrete", r); ph = .95   # roof deck: sheets out to dry, tanks, what is left of a next floor
    for p, q, mt in (((c0, d0), (c0, Y1), "block"), ((c0, Y1), (a, Y1), "concrete"), ((a, Y1), (a, d0), "block"), ((a, d0), (c0, d0), "p_cream")): wall(p, q, h, h + ph, mt); near and wall(q, p, h, h + ph, "concrete", out=.12); sd = Side(p, q); near and m.quad(sd.at(0, h + ph), sd.at(sd.len, h + ph), sd.at(sd.len, h + ph, -.12), sd.at(0, h + ph, -.12), conc(3, .2))
    if full:
        g = random.Random(s["seed"])
        for j, y in enumerate((d0 + 1.2, d0 + 2.5, d0 + 3.8)):   # hotel sheets
            x = a + 7.6; both_sides(m, (a + 7.3, y, h + 2.05), (c0 - .5, y, h + 2.05), (c0 - .5, y, h + 2.08), (a + 7.3, y, h + 2.08), rect("wire")); [block(m, q - .04, q + .04, y - .04, y + .04, h, h + 2.15, rect("steel")) for q in (a + 7.3, c0 - .5)]
            while x < c0 - 2.4: w = g.uniform(1.4, 1.9); dl = g.uniform(1.35, 1.7); both_sides(m, (x, y, h + 2.05 - dl), (x + w, y, h + 2.05 - dl * g.uniform(.94, 1.04)), (x + w, y, h + 2.05), (x, y, h + 2.05), rect("c_white" if g.random() < .8 else "c_stripe")); x += w + g.choice([.05, .1, .9])
        for x in (a + .5, a + 3.4, a + 6.4, c0 - .4): block(m, x - .15, x + .15, Y1 - .55, Y1 - .25, h, h + 1.7, conc(.3, 1.7), rect("dark"))
    for x in (a + 1.4, a + 3.0): mount("water_tank", x, Y1 - 1.7, h)
    mount("hvac", a + 5.2, Y1 - 1.8, h); mount("hvac", a + 5.2, d0 + 1.4, h); mount("solar", a + 2.4, d0 + 1.6, h)
    # ── stair tower in the corner ──
    x0, x1, y0, y1, ht = X0 + 6.35 + gal + .05, X0 + 11.0, yb - 3.6, yb + .02, h + 5.2
    for p, q in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))): wall(p, q, -.3, ht, "aged")
    flat(m, x0, x1, y0, y1, ht, "concrete", r); sd = Side((x1, y0), (x1, y1)); fd = Side((x0, y0), (x1, y0)); lw = x1 - x0
    if near:
        block(m, x0 - .22, x1 + .22, y0 - .22, y1 + .22, ht - .1, ht + .16, rect("hcorn", 4, 1), conc(3, 3)); fd.panel(m, lw / 2 - .55, lw / 2 + .55, .05, 2.2, rect("door4"), .04)
        for z in range(4): zz = 3.2 + 2.95 * z; [sd.panel(m, .5 + 1.05 * q, 1.5 + 1.05 * q, zz, zz + .55 + .55 * (z % 2), rect("breeze"), .04) for q in range(2)]; fd.panel(m, lw / 2 - .6, lw / 2 + .6, zz - .5, zz + 1.0, rect("breeze" if z % 2 else "hsash"), .04); full and fd.box(m, lw / 2 - .75, lw / 2 + .75, zz + 1.0, zz + 1.12, .4, conc(1.5, .2), conc(.4, .2), True)
    mount("water_tank", (x0 + x1) / 2, (y0 + y1) / 2 + .3, ht + .16); mount("antenna", x0 + .5, y0 + .5, ht + .16)
    # ── the kitchens on the right, staff rooms on top, ducts up the wall ──
    k0, k1, l0, l1 = X1 - 6.6, X1, Y0 + 1.7, Y0 + 9.6; hk = 3.5
    for p, q, mt in (((k0, l0), (k1, l0), "block"), ((k1, l0), (k1, l1), "concrete"), ((k1, l1), (k0, l1), "p_cream"), ((k0, l1), (k0, l0), "t_white")): wall(p, q, -.4, hk, mt)
    flat(m, k0, k1, l0, l1, hk, "concrete", r); kd = Side((k0, l1), (k0, l0)); kb = Side((k1, l1), (k0, l1))
    if near:
        block(m, k0 - .3, k1, l0 - .2, l1 + .2, hk - .02, hk + .2, conc(4, .3), conc(5, 5)); kd.panel(m, .6, 1.6, .05, 2.1, rect("door4"), .04); kd.panel(m, 2.2, 4.7, 1.0, 2.5, rect("wslide"), .04); kd.panel(m, 5.3, 6.9, 1.0, 2.5, rect("breeze"), .04); m.quad(kd.at(.3, 2.6, 1.5), kd.at(7.4, 2.6, 1.5), kd.at(7.4, 3.2, 0), kd.at(.3, 3.2, 0), rect("iron_green")); m.quad(kd.at(7.4, 2.57, 1.5), kd.at(.3, 2.57, 1.5), kd.at(.3, 3.17, 0), kd.at(7.4, 3.17, 0), rect("dark")); [kb.panel(m, u, u + 1.5, 1.2, 2.4, rect("wgrill"), .04) for u in (.7, 3.6)]
        for j, (dx, dy, up) in enumerate(((1.0, .9, 11.5), (2.1, .9, 9.2), (3.4, 1.1, 6.6))):   # square tin ducts with cowls
            q = .3 - .04 * j; x, y = k0 + dx, l0 + dy; block(m, x - q, x + q, y - q, y + q, hk, up, rect("iron_new" if "iron_new" in A else "steel", .6, 3, r), rect("dark")); full and (block(m, x - q - .12, x + q + .12, y - q - .12, y + q + .12, up + .15, up + .35, rect("steel"), rect("steel")), [block(m, x - q - .04, x + q + .04, y - q - .04, y + q + .04, z, z + .08, rect("steel"), rect("steel")) for z in (hk + 1.6, hk + 3.4) if z < up])
        if full: x = k0 + 1.0; block(m, x + .3, k0 + 5.2, l0 + .65, l0 + 1.1, hk + .5, hk + .95, rect("steel"), rect("steel")); [block(m, x, x + .1, l0 + .7, l0 + .8, hk, hk + .5, rect("steel")) for x in (k0 + 4, k0 + 5.1)]
    def up(x, y, z): return (x, y, z)
    zb = hk + .2; sh = Mesh(); keep = m.v, m.f, m.uv; shift = len(m.v); shack(k0 + 2.0, k1 - .05, l0 + 2.6, l1 - .2, 2.6, 1, "l", "f", ["p_mint"])   # staff rooms: built like the shacks, lifted onto the roof
    m.v[shift:] = [(x, y, max(z, 0) + zb) for x, y, z in m.v[shift:]]
    if full: washing(m, lambda u, v: (u, l1 + .05, v), k0 + .2, k1 - .5, zb + .9, random.Random(f"{s['seed']}k"), True)
    mount("hvac", k0 + 5.0, l0 + 1.5, zb); mount("aircon", k0 + 2.0, l0 + 5.4, zb + 1.5, -90)
    # ── the yard ──
    fence((X1, l1), (X1, Y1), 2.6, "block"); fence((X1, Y1), (c0, Y1), 2.6, "concrete", True); shack(X1 - 4.6, X1 - .25, Y1 - 4.4, Y1 - .3, 2.8, 1, "f", "f", ["iron_rust"]); jovi((X1, Y1), (c0, Y1), .02, 1.0); drums(X1 - 5.6, Y1 - 1.4, 3); drums(k0 - .5, l0 + 5.8, 2)
    if near:   # a round basin that has not run since the war, planted up; beds against the walls; a tin roof from the hotel to the stairs
        cx, cy = 2.0, Y0 + 8.2; cylinder(m, cx, cy, 1.35, 0, .55, stone(2, .5), 10 if full else 6); cylinder(m, cx, cy, .32, .5, 1.5, stone(.5, 1), 6); cylinder(m, cx, cy, .62, 1.4, 1.6, stone(1, .3), 8); m.quad((cx - .85, cy - .85, .57), (cx + .85, cy - .85, .57), (cx + .85, cy + .85, .57), (cx - .85, cy + .85, .57), rect("dark")); [mount("pot_big", cx + .82 * math.cos(q), cy + .82 * math.sin(q), .3, int(q * 50)) for q in (.3, 1.9, 3.4, 5.0)]
        for x in (-.9,): p0, p1 = Y0 + .1, y0 - .1; g_ = 3 if full else 1; [(m.quad((x - .9, p0 + (p1 - p0) * q / g_, 2.75), (x + .9, p0 + (p1 - p0) * q / g_, 2.95), (x + .9, p0 + (p1 - p0) * (q + 1) / g_, 2.95), (x - .9, p0 + (p1 - p0) * (q + 1) / g_, 2.75), rect("iron_green" if q % 2 else "iron_grey"))) for q in range(g_)]; m.quad((x + .9, p0, 2.92), (x - .9, p0, 2.72), (x - .9, p1, 2.72), (x + .9, p1, 2.92), rect("dark")); full and [block(m, x + e - .05, x + e + .05, y - .05, y + .05, 0, 2.85, rect("steel")) for e in (-.8, .8) for y in (p0 + .3, (p0 + p1) / 2, p1 - .3)]
        for x, y in ((k0 - 1.0, l1 + 1.2), (X1 - 2.6, l1 + .8), (4.5, yb - 1.6)): green(x, y, 1.8); full and block(m, x, x + 1.8, y - .25, y + .25, 0, .35, stone(1.8, .4), rect("dark"))
        for x, y in ((k0 - .9, Y0 + 4.4), (5.0, yb - .6)): block(m, x - .06, x + .06, y - .06, y + .06, 0, 3.6, rect("steel")); block(m, x - .16, x + .16, y - .16, y + .16, 3.6, 4.0, rect("lamp"), rect("steel"))
    ed = Side((c0, d0), (c0, Y1))
    for z in range(f):
        for k, u in enumerate((1.3, 4.2)):
            near and ed.panel(m, u - .65, u + .65, fz(z) + 1.0, fz(z) + 2.2, rect([["cage", "wgrill"], ["wslide", "hsteel2"], ["win6", "wsteel"]][z][k]), .05); (z + k) % 2 and mount("aircon", *ed.at(u + 1.0, 0)[:2], fz(z) + 1.0, 90)
    if near:
        both_sides(m, ed.at(.2, 5.4, .05), ed.at(1.2, 5.4, .05), ed.at(1.2, 8.6, .05), ed.at(.2, 8.6, .05), rect("vine")) if "vine" in A else None
        bx, by = c0 + 1.0, d0 + .4; m.quad((c0, by, 2.9), (c0, by + 5.6, 2.9), (c0 + 2.2, by + 5.6, 2.5), (c0 + 2.2, by, 2.5), rect("iron_rust")) if False else m.quad((c0 + 2.2, by, 2.5), (c0 + 2.2, by + 5.0, 2.5), (c0, by + 5.0, 2.95), (c0, by, 2.95), rect("iron_rust")); m.quad((c0, by, 2.92), (c0, by + 5.0, 2.92), (c0 + 2.2, by + 5.0, 2.47), (c0 + 2.2, by, 2.47), rect("dark"))
        if full:
            [block(m, c0 + 2.08, c0 + 2.16, y - .04, y + .04, 0, 2.5, rect("steel")) for y in (by + .1, by + 2.5, by + 4.9)]; g = random.Random(5)   # crates and beer cases under it
            for q in range(9): x, y, z = c0 + .55 + .62 * (q % 3 == 2), by + .5 + .75 * (q // 2), .42 * (q % 2); block(m, x - .3, x + .3, y - .3, y + .3, z, z + .4, rect(g.choice(["blue", "door3", "iron_rust", "mustard", "door1"]), .6, .4, g), rect("dark"))
            block(m, 6.0, 7.3, Y1 - 6.8, Y1 - 5.9, .05, .8, rect("block", 1.3, .8, r), rect("concrete", 1.3, .9, r)); washing(m, lambda u, v: (X1 - .9, u, v), l1 + .6, Y1 - 5.0, 2.1, random.Random("yardline"), True); washing(m, lambda u, v: (X1 - 2.2, u, v), l1 + .6, Y1 - 5.0, 2.1, random.Random("yardline2"), True); [block(m, x - .04, x + .04, y - .04, y + .04, 0, 2.2, rect("trim")) for x in (X1 - .9, X1 - 2.2) for y in (l1 + .6, Y1 - 5.0)]
    drums(6.6, l1 + 3.6, 3); mount("water_tank", X1 - 5.6, Y1 - 5.6, .07); mount("trash_bags", c0 + 2.9, d0 + 1.0, .07, 45); mount("dumpster", c0 + 3.4, d0 + 2.6, .07, 90)
    if full:   # lines right across the yard, from the galleries to the kitchen roof
        for j, (y, z) in enumerate(((Y0 + 4.2, 7.4), (Y0 + 6.3, 6.9), (Y0 + 8.6, 7.6))): washing(m, lambda u, v: (u, y, v), xb + gal, k0 + 2.0, z, random.Random(f"{s['seed']}y{j}"), True)
        for y, zz in ((ya + 5.2, top), (ya + 11.7, top)): pipe(xa + .02 + .08, y, 0, zz); pipe(xa + .3, y, 0, zz, .04)
        for x in (a + 2.9, a + 9.3): block(m, x - .06, x + .06, Y1 - .02, Y1 + .1, 0, h, rect("p_grey", .2, 3, r)); block(m, x + .15, x + .23, Y1 - .02, Y1 + .06, 0, h - 1.5, rect("steel"))
    mount("dumpster", k0 - 1.6, l0 + 1.0, .07, 90); mount("trash_bags", k0 - 1.3, l0 + 2.7, .07, 20); mount("trash_bags", k0 - 1.0, l0 + 3.5, .07, 80)
    mount("fire_escape", *rear.at(w_ * .5, 0)[:2], G - .4, 180); mount("light_alley", 1.0, Y0 + 5.0, 3.4); mount("light_alley", k0 - .9, Y0 + 4.4, 3.5); mount("light_alley", 5.0, yb - .8, 3.5); mount("light_alley", *rear.at(w_ * .3, 0, .6)[:2], 2.7)
    worn_("tag", (X0 + c0) / 2 - 2, Y1, 1.4, 180, 10.2, 5.2); worn_("damp", X0, Y0 + 6, 6.0, -90, 10.2, 5.2); worn_("tag", X0, Y0 + 14, 1.6, -90, 8.2, 4.2); worn_("tag", X1, l1 + 4, 1.2, 90, 8.2, 4.2); worn_("vine", X0, Y0 + 9.5, top - 3, -90, 2.2, 5.2); worn_("vine", x1, yb - 1.8, ht - 3, 90, 2.2, 5.2)


IRON_ = ("iron_rust", "iron_green", "iron_grey")
Y["KLYLikod38"] = dict(w=3, d=3, kind="court", seed=7300)   # belongs to the Gran Hotel


def gap(name, lod, mounts=None):
    """An open driveway beside a building, one cell wide: a slab, a gate post on either side, a sign, the wall of whoever is next door."""
    m = Mesh(); r = random.Random("gap" + name); X0, X1, Y0, Y1 = -3.98, 3.98, -8.0, 8.0; lod < 2 and flat(m, X0, X1, Y0, Y1, .06, "concrete", r); Side((X0, Y0), (X1, Y0)).panel(m, 0, 7.96, -.6, .06, rect("concrete", 3, .6, r))
    if lod == 2: m.quad((X0, Y0, .06), (X1, Y0, .06), (X1, Y1, .06), (X0, Y1, .06), rect("concrete"))
    side = 1 if name.endswith("R") else -1; x = X1 if side > 0 else X0; a, b = ((x, Y1), (x, Y0 + .3)) if side > 0 else ((x, Y0 + .3), (x, Y1)); n = 4 if lod == 0 else 1   # a low wall on the open side, seen from the driveway and from next door
    for p, q, o in ((a, b, 0.), (b, a, .14)): sd = Side(p, q); [sd.panel(m, sd.len * k / n, sd.len * (k + 1) / n, -.4, 2.2, rect("block", 3.9, 2.2, r), o) for k in range(n)]
    if lod < 2:
        m.quad((min(x, x - .14 * side), Y0 + .3, 2.2), (max(x, x - .14 * side), Y0 + .3, 2.2), (max(x, x - .14 * side), Y1, 2.2), (min(x, x - .14 * side), Y1, 2.2), rect("concrete", 3, .15, r))
        for q in (X0 + .3, X1 - .3): block(m, q - .22, q + .22, Y0 + .35, Y0 + .79, -.3, 2.7, rect("mustard"), rect("concrete", .4, .4, r)); block(m, q - .23, q + .23, Y0 + .34, Y0 + .8, 1.0, 1.35, rect("dark"))
        q = X0 + .3 if side < 0 else X1 - .3; block(m, q - .05, q + .05, Y0 + .5, Y0 + .6, 2.7, 3.5, rect("steel")); f = Side((q - .6, Y0 + .5), (q + .6, Y0 + .5)); f.box(m, 0, 1.2, 3.4, 4.6, .12, rect("blade_parking"), rect("steel"), True); Side((q + .6, Y0 + .5), (q - .6, Y0 + .5)).panel(m, 0, 1.2, 3.4, 4.6, rect("blade_parking"))
        sd = Side(a, b); graffiti(m, sd, 6, .4, 4.6, 1.3, .03, lod, r, name, 1.7, .5)
    if mounts is not None: mounts += [dict(kind="light_shop", x=0., y=-6.5, z=3.6, turn=0), dict(kind="decal_tag", x=round(x, 2), y=1.5, z=2.0, turn=-90 if side > 0 else 90, w=10.2, h=5.2)]
    return m


# ── Discovery ──
# The unique building of the set, six cells wide: a white club with a screen across its front that says "Discovery", then "Some like it hot". Drawn on its own, because it shares little with the
# row houses: the walls are on the atlas, everything that shines is on a sheet of its own (draw_discovery.py), in several meshes, because the game can switch a whole mesh on and off, no less.
# N: burns all night, the name on the ledge among it. A to M: the thirteen letters of the line on the face of the ledge, through which a light runs without end. P and Q: its bulbs, which take turns.
N_ = json.load(open(f"{HERE}/neon/neon.json")); nrect = lambda n: [(N_[n]["u0"], N_[n]["v0"]), (N_[n]["u1"], N_[n]["v0"]), (N_[n]["u1"], N_[n]["v1"]), (N_[n]["u0"], N_[n]["v1"])]
B("KLYDisko03", 6, 2, 3, "p_white", [], top="deck", club=True, solo="discovery", unique=True, drive=True, passage=0, ads=[], set=.15, short=.3, tall=1., skew=0., bow=0., bay=0.)
P["KLYDisko03"]["roofads"] = [("huge", "movie", x, 2.7, .5, 0) for x in (-15.7, 0, 15.7)]   # "movie": one of Karatula's hand-painted film posters, whichever
RUN = "ABCDEFGHIJKLM"
X = {f"KLYDisko03{k}": dict(w=6, d=2, sheet="KLYNeon") for k in "NPQ" + RUN}
DX0, DX1, DYF, DYB, DTOP = -23.98, 23.98, -7.85, 7.7, GROUND + 2 * FLOOR; GATE = (.3, 4.1); DOOR = 23.98; LEDGE = (12.9, 35.06, 4.45, 6.55, 1.35);   # from, to, bottom, top, how far out
POSTS = [4.1 + 43.4 * k / 11 for k in range(12)]; FINS = [.55 + 1.72 * k for k in range(8)] + [47.41 - 1.72 * k for k in range(8)]


def discovery(name, lod, mounts=None):
    s = P[name]; m = Mesh(); r = random.Random("disco"); near = lod < 2; x0, x1, yf, yb, top = DX0, DX1, DYF, DYB, DTOP; W = x1 - x0; yg = yf + 1.; ph = 1.; wh = "f_white"
    mount = lambda k, x, y, z, turn=0: mounts.append(dict(kind=k, x=round(x, 2), y=round(y, 2), z=round(z, 2), turn=turn)) if mounts is not None else None
    fr, gr, ri, ba, le = Side((x0, yf), (x1, yf)), Side((x0, yg), (x1, yg)), Side((x1, yf), (x1, yb)), Side((x1, yb), (x0, yb)), Side((x0, yb), (x0, yf))
    def wall(sd, a, b, z0, z1, mat=wh, o=0.):
        n = max(1, round((b - a) / 4)) if lod == 0 else 1; [sd.panel(m, a + (b - a) * q / n, a + (b - a) * (q + 1) / n, z0, z1, rect(mat, (b - a) / n, z1 - z0, r), o) for q in range(n)]
    if near: flat(m, x0, x1, -8, 8, .06, "concrete", r); [Side(a, b).panel(m, 0, 48, -.6, .06, rect("concrete", 3, .6, r)) for a, b in (((-24, -8), (24, -8)), ((24, 8), (-24, 8)))]
    g0, g1 = GATE
    wall(gr, g1, W, -.4, GROUND); wall(gr, 0, g0, -.4, GROUND); wall(gr, g0, g1, 3.1, GROUND)
    for z in range(2): wall(fr, 0, W, GROUND + FLOOR * z, GROUND + FLOOR * (z + 1))
    for sd, c, d in ((ri, 1., ri.len), (le, 0., le.len - 1.)):
        wall(sd, c, d, -.4, GROUND)
        for z in range(2): wall(sd, 0, sd.len, GROUND + FLOOR * z, GROUND + FLOOR * (z + 1))
    wall(ba, 0, W - g1, -.4, GROUND); wall(ba, W - g0, W, -.4, GROUND); wall(ba, W - g1, W - g0, 3.1, GROUND)
    for z in range(2): wall(ba, 0, W, GROUND + FLOOR * z, GROUND + FLOOR * (z + 1))
    m.quad((x0, yf, GROUND), (x0, yg, GROUND), (x1, yg, GROUND), (x1, yf, GROUND), rect("trim"))
    # the way through to the parking
    if near:
        for a, b in (((x0 + g0, yg), (x0 + g0, yb)), ((x0 + g1, yb), (x0 + g1, yg))): wall(Side(a, b), 0, yb - yg, 0, 3.1)
        m.quad((x0 + g0, yg, 3.1), (x0 + g0, yb, 3.1), (x0 + g1, yb, 3.1), (x0 + g1, yg, 3.1), rect("trim")); c = (g0 + g1) / 2
        for y in (-4, 0, 4): block(m, x0 + c - .7, x0 + c + .7, y - .06, y + .06, 3.0, 3.09, rect("lamp")); m.quad((x0 + c - .7, y - .06, 3.), (x0 + c - .7, y + .06, 3.), (x0 + c + .7, y + .06, 3.), (x0 + c + .7, y - .06, 3.), rect("lamp"))
        for q in (g0 - .02, g1 - .1): [gr.panel(m, q, q + .12, .1 + .5 * k, .6 + .5 * k, rect("yellow" if k % 2 else "dark"), .03) for k in range(3)] if lod == 0 else None
    else: gr.panel(m, g0, g1, 0, 3.1, rect("dark")); ba.panel(m, W - g1, W - g0, 0, 3.1, rect("dark"))
    mount("drive", x0 + (g0 + g1) / 2, 0, 0)
    # the street side: posts, white fins, a rounded-off ledge between floors
    if near:
        for q in [0., *POSTS]:
            q = min(q, W - .4)
            if abs(q + .2 - DOOR) > 3.6: block(m, x0 + q, x0 + q + .4, yf + .02, yf + .42, -.4, GROUND, rect(wh, .4, 3, r))
        for q in FINS: fr.box(m, q - .14, q + .14, GROUND + .5, top + ph + .15, .5, rect("trim"), rect(wh, .4, 3, r), True)
        for sd, a, b in ((fr, 0, W), (ba, 0, W)): sd.box(m, a, b, top - .1, top + .12, .16, rect("trim"), rect("trim"), True)
        a, b, z0, z1, d = LEDGE; fr.box(m, a, b, z0, z1, d, rect("dark"), rect("trim"), True); [fr.box(m, q - .1, q + .1, z0 - .7, z0, d - .25, rect("steel"), rect("steel"), True) for q in (a + 1.2, (a + b) / 2 - 3.6, (a + b) / 2 + 3.6, b - 1.2)]   # the ledge the letters stand on, on brackets
        fr.box(m, g1, W, GROUND - .32, GROUND + .42, 1.15, rect("dark"), rect("trim"), True)   # the canopy
        up = Side((x0, yf), (x1, yf)); up.box(m, (g0 + g1) / 2 - .6, (g0 + g1) / 2 + .6, 3.3, 4.5, .5, rect("blade_parking"), rect("steel"), True)
    else: fr.panel(m, LEDGE[0], LEDGE[1], LEDGE[2], LEDGE[3], rect("dark"), .3)
    # the back: a door for those who park, a door for the staff, stairs, aircons
    if near:
        e = W / 2; ba.box(m, e - 2.6, e + 2.6, 3.15, 3.4, .3, rect("trim"), rect("trim"), True)
        ba.panel(m, 6, 7, .08, 2.2, rect("door4"), .04); ba.panel(m, 40, 41, .08, 2.2, rect("door4"), .04)
        for q in (3.4, 9.5, 35.5, 42.): ba.panel(m, q, q + A["wslide"]["w"], GROUND + 1.0, GROUND + 1.0 + A["wslide"]["h"], rect("wslide_lit"), .04); ba.panel(m, q, q + A["wslide"]["w"], GROUND + FLOOR + 1.0, GROUND + FLOOR + 1.0 + A["wslide"]["h"], rect("wslide_lit"), .04)
    for q in (12.5, 14.5, 33., 45.3):
        for z in (0, 1): mount("aircon", *ba.at(q, 0, .1)[:2], GROUND + FLOOR * z + 1.2, 180)
    # the roof: a parapet, a stair head and machines behind the billboards
    flat(m, x0, x1, yf, yb, top, "concrete", r)
    for sd in (fr, ri, ba, le):
        wall(sd, 0, sd.len, top, top + ph)
        if near: q = Side((sd.at(sd.len, 0)[0], sd.at(sd.len, 0)[1]), sd.o); sd.panel(m, 0, sd.len, top + ph, top + ph + .001, rect("trim"), 0, -.15); q.panel(m, .15, q.len - .15, top, top + ph, rect(wh, 3, 1, r), .15)
    block(m, -22, -18.6, yb - 4.4, yb - .6, top, top + 2.6, rect(wh, 3.4, 2.6, r), rect("concrete", 2.8, 3.5, r)); near and Side((-18.6, yb - 4.4), (-18.6, yb - .6)).panel(m, .8, 1.8, top + .02, top + 2.1, rect("door3"), .04)
    if near:   # beams for the billboards to stand on
        for x in (-15.7, 0, 15.7): [block(m, x + e * 3.6 - .2, x + e * 3.6 + .2, yf + .7, yf + 4.6, top, top + .5, rect('concrete', 3, .5, r), rect('concrete', 3, .4, r)) for e in (-1, 1)]
    for x in (-9.4, -6.4, 6.4, 9.4): mount("hvac", x, yb - 2.2, top)
    mount("water_tank", 20.2, yb - 1.6, top); mount("water_tank", 22.2, yb - 1.6, top); mount("antenna", -21, yb - 1.6, top + 2.6); mount("solar", 20.6, yb - 2, top); mount("solar", -13.4, yb - 2, top)
    # light: under the canopy, up the fins, the screen on the street (pink with one message, red with the other), the way in, the back
    for q in (8, 16.5, 24, 31.5, 40): mount("light_shop", x0 + q, yf - .4, 3.2)
    for q in (1.4, 5.7, 10., 38., 42.3, 46.6): mount("light_white", x0 + q, yf - 1.7, GROUND + 2.2)
    mount("light_neon_pink", -4.5, yf - 2.6, 8.); mount("light_neon_red", 6.5, yf - 2.6, 7.6)
    mount("light_alley", x0 + (g0 + g1) / 2, 0, 2.6); mount("light_white", 0, yb + 1.6, 4.4); mount("light_white", 14, yb + 1.4, 5.2)
    if mounts is not None:
        for size, art, bx, by, up, turn in s["roofads"]: mounts.append(dict(kind=f"billboard_{size}_{art}", x=bx, y=round(yf + by, 2), z=round(top + up, 2), turn=turn))
    return m


def typed(text, font, fine):
    """A word set in one of our fonts as a solid, one deep, lying in x and y from 0 to 1 wide: its points, its faces (points, which way they look: 1 front, -1 back, 0 side), how high it is."""
    if (text, font, fine) not in _LET:
        cu = bpy.data.curves.new("t", "FONT"); cu.body = text; cu.font = bpy.data.fonts.load(f"{HERE}/brands/fonts/{font}.ttf"); cu.extrude = .5; cu.resolution_u = 3 if fine else 1; cu.fill_mode = "BOTH"; cu.space_character = 1.12
        ob = bpy.data.objects.new("t", cu); bpy.context.scene.collection.objects.link(ob); me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); v = [tuple(p.co) for p in me.vertices]; x0 = min(p[0] for p in v); w = max(p[0] for p in v) - x0; y0 = min(p[1] for p in v)
        _LET[text, font, fine] = [((x - x0) / w, (y - y0) / w, z) for x, y, z in v], [(tuple(p.vertices), round(p.normal[2])) for p in me.polygons], (max(p[1] for p in v) - y0) / w; bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
    return _LET[text, font, fine]


_LET = {}; LOGO = json.load(open(f"{HERE}/neon/logotype.json"))
def letters(group, fine):
    """A part of the Discovery lettering (trace_logo.py) as a solid, one deep, lying in x and y: its points, its faces (points, which way they look: 1 front, -1 back, 0 side)."""
    if (group, fine) not in _LET:
        cu = bpy.data.curves.new("t", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = .5
        for shape in LOGO[group][0 if fine else 1]:
            for ring in shape: sp = cu.splines.new("POLY"); sp.points.add(len(ring) - 1); sp.use_cyclic_u = True; [setattr(q, "co", (x, y, 0, 1)) for q, (x, y) in zip(sp.points, ring)]
        ob = bpy.data.objects.new("t", cu); bpy.context.scene.collection.objects.link(ob); me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        _LET[group, fine] = [tuple(p.co) for p in me.vertices], [(tuple(p.vertices), round(p.normal[2])) for p in me.polygons]; bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
    return _LET[group, fine]


def neon(name, lod, mounts=None):
    """What shines on Discovery: see above."""
    m = Mesh(); k = name[-1]; near = lod < 2; W = DX1 - DX0; fr, gr, ba = Side((DX0, DYF), (DX1, DYF)), Side((DX0, DYF + 1), (DX1, DYF + 1)), Side((DX1, DYB), (DX0, DYB)); ri, le = Side((DX1, DYF), (DX1, DYB)), Side((DX0, DYB), (DX0, DYF)); top = DTOP + 1.
    a, b, z0, z1, d = LEDGE; wide = b - a - 1.3; x = a + .65   # the lettering is as wide as the ledge: the name stands on it, the four words under it are on its face
    def solid(group, base, out, deep, face, side):
        vs, fs = letters(group, lod == 0); f, sd = nrect(face), nrect(side); cf, cs = [((f[0][0] + f[2][0]) / 2, (f[0][1] + f[2][1]) / 2)], [((sd[0][0] + sd[2][0]) / 2, (sd[0][1] + sd[2][1]) / 2)]
        for idx, nz in fs:
            if nz < 0 or lod == 2 and nz == 0: continue   # nobody sees their backs; from far away only their faces
            q = [fr.at(x + vs[i][0] * wide, base + vs[i][1] * wide, out + vs[i][2] * deep) for i in idx]; uv = cf if nz else cs
            for i in range(1, len(q) - 1):
                u, v = [q[i][e] - q[0][e] for e in range(3)], [q[i + 1][e] - q[0][e] for e in range(3)]
                if (u[1] * v[2] - u[2] * v[1]) ** 2 + (u[2] * v[0] - u[0] * v[2]) ** 2 + (u[0] * v[1] - u[1] * v[0]) ** 2 > 1e-9: m.tri(q[0], q[i], q[i + 1], uv * 3)   # slivers left by the tracing are dropped
    low = min(p[1] for s in LOGO["l0"][0] for p in s[0]); tall = max(p[1] for s in LOGO["l0"][0] for p in s[0]) - low; zw = (z0 + z1) / 2 - (low + tall / 2) * wide
    if k in RUN: solid(f"l{RUN.index(k)}", zw, d + .09, .16, "facered", "sidered"); return m   # one letter of the marquee
    if k in "PQ":   # every other bulb along its upper and lower edge
        ub = nrect("bulbs"); du = (ub[1][0] - ub[0][0]) * 32 / 1400; n = round((b - a) / .36) if near else 12; s = (b - a) / n; o = "PQ".index(k)
        for q in range(n):
            if q % 2 != o: continue
            uv = [(ub[0][0] + du * o, ub[0][1]), (ub[0][0] + du * (o + 1), ub[0][1]), (ub[0][0] + du * (o + 1), ub[2][1]), (ub[0][0] + du * o, ub[2][1])]; w = min(s, .3) if near else s
            for z in (z0 + .05, z1 - .23): fr.panel(m, a + s * q + (s - w) / 2, a + s * q + (s + w) / 2, z, z + .18, uv, d + .03)
        return m
    solid("disco", z1 + .12, .75, .5, "facepink", "sidepink"); solid("very", z1 + .12, .75, .5, "facevery", "sidevery")   # a shade apart, so that both words in the name can be read
    if near: [fr.box(m, x + wide * e - .06, x + wide * e + .06, z1, z1 + .14, .9, nrect("sidepink"), nrect("sidepink")) for e in (.03, .2, .36, .52, .68, .84, .97)]   # the rail they stand on
    pink, red = nrect("pink"), nrect("red"); side = lambda uv: [uv[1], uv[2], uv[3], uv[0]]   # a tube lying down
    c = DOOR; w = 3.3 * 1400 / 722; gr.panel(m, c - w / 2, c + w / 2, .08, 3.38, nrect("door"), .06)
    for j, (p, q) in enumerate(zip(POSTS, POSTS[1:])):   # glass between the posts, posters beside the door
        mid = (p + q + .4) / 2
        if abs(mid - c) < w / 2 + 2.6: continue
        gr.panel(m, mid - 1.35, mid + 1.35, .5, 3.3, nrect("glass"), .05)
    if near:
        for e, uv in ((c - w / 2 - 1., "post1"), (c + w / 2 + 1., "post2")): gr.panel(m, e - .7, e + .7, .9, .9 + 1.4 * 400 / 268, nrect(uv), .07)
    ub = nrect("bulbs"); L = W - GATE[1]; n = 3 if lod == 0 else 1; [fr.panel(m, GATE[1] + L * q / n, GATE[1] + L * (q + 1) / n, z, z + .3, ub, 1.17 if near else .2) for q in range(n) for z in ((GROUND - .28, GROUND + .1) if near else (GROUND,))]
    if near: y0, y1 = DYF - 1.1, DYF + .9; n = 6 if lod == 0 else 2; [m.quad((DX0 + GATE[1] + L * q / n, y0, GROUND - .34), (DX0 + GATE[1] + L * q / n, y1, GROUND - .34), (DX0 + GATE[1] + L * (q + 1) / n, y1, GROUND - .34), (DX0 + GATE[1] + L * (q + 1) / n, y0, GROUND - .34), nrect("wash")) for q in range(n)]   # its underside is lit
    F = sorted(FINS)   # the white wall between the fins, lit from below, and a tube down every fin, pink and red by turns
    for p, q in [(0., F[0]), *zip(F, F[1:]), (F[-1], W)]:
        p, q = (max(0, p - .02), min(W, q + .02)); lo = GROUND + (.42 if near and p > GATE[1] - 1.8 else 0); fr.panel(m, p, q, lo, top, nrect("wash"), .03)
    for j, q in enumerate(F):
        uv = red if j % 2 else pink
        if near: fr.box(m, q - .07, q + .07, GROUND + .7, top + .4, .58, uv, uv)
        else: fr.panel(m, q - .1, q + .1, GROUND + .5, top + .4, uv, .5)
    for sd, uv in ((ri, pink), (le, pink), (ba, red)):   # one line round the edge of the roof
        if near: sd.box(m, .1, sd.len - .1, top - .16, top - .04, .1, side(uv), side(uv), True)
    if near:   # the back door, and KTV down the corner over the street
        e = W / 2; w2 = 2.7 * 1400 / 722; ba.panel(m, e - w2 / 2, e + w2 / 2, .08, 2.78, nrect("door"), .05); ba.panel(m, e - w2 / 2 - 2, e - w2 / 2 - .6, .8, .8 + 1.4 * 400 / 268, nrect("post2"), .05); ba.box(m, e - 2.6, e + 2.6, 3.2, 3.34, .36, side(pink), side(pink), True)
        for q in (12.2, 16.6, 30., 38.): ba.panel(m, q, q + 1.6, 3.9, 9.6, nrect("wash"), .03)
        o0, o1, z0, z1 = .15, 1.4, 5.2, 5.2 + 1.25 * 400 / 150; x = DX1 - .28; y0, y1 = DYF - o1, DYF - o0; uv = nrect("ktv"); m.quad((x + .14, y0, z0), (x + .14, y1, z0), (x + .14, y1, z1), (x + .14, y0, z1), uv); m.quad((x - .14, y1, z0), (x - .14, y0, z0), (x - .14, y0, z1), (x - .14, y1, z1), uv); t = side(red); m.quad((x - .14, y0, z0), (x + .14, y0, z0), (x + .14, y0, z1), (x - .14, y0, z1), red); m.quad((x - .14, y1, z1), (x - .14, y0, z1), (x + .14, y0, z1), (x + .14, y1, z1), t); m.quad((x - .14, y0, z0), (x - .14, y1, z0), (x + .14, y1, z0), (x + .14, y0, z0), t)
    return m



# ── Fernando's ──
# The supermarket of the set, the second unique building: six cells wide on a lot of six by six. From the street: a lane and one row of cars (the game's own bays, on ground the mod lays),
# a covered walk, the shop, and behind it a loading dock open to the back of the lot. Nothing leads round the building: whoever places it has to give the dock an alley.
# Large billboards stand in a row along the whole front of the roof. The sign is Jon's (trace_sign.py), solid and lit, on the sheet of Discovery.
B("KLYMart02", 6, 6, 2, "f_white", [], top="deck", solo="fernandos", unique=True, ads=[], set=0., short=0., tall=1., skew=0., bow=0., bay=0.)
P["KLYMart02"]["roofads"] = [("large", "any", x, 1.9, 0, 0) for x in (-19.1, -9.55, 0, 9.55, 19.1)]
X["KLYMart02N"] = dict(w=6, d=6, sheet="KLYNeon"); FSIGN = json.load(open(f"{HERE}/neon/fernandos.json"))
FX0, FX1, FYF, FYB, FTOP, FWALK = -23.98, 23.98, -9., 15., 8.4, 2.3   # the shop: its walls, how high, how wide the covered walk in front
FCOLS = [-23.7 + 47.4 * k / 8 for k in range(9)]; FDOCK = (-15., 15., 2.6, 1.2)   # the posts of the walk; the dock: from, to, how deep, how high


def fernandos(name, lod, mounts=None):
    s = P[name]; m = Mesh(); r = random.Random("fernando"); near = lod < 2; x0, x1, yf, yb, top = FX0, FX1, FYF, FYB, FTOP; W = x1 - x0; wh = "f_white"; blue = "navy"
    mount = lambda k, x, y, z, turn=0: mounts.append(dict(kind=k, x=round(x, 2), y=round(y, 2), z=round(z, 2), turn=turn)) if mounts is not None else None
    fr, ri, ba, le = Side((x0, yf), (x1, yf)), Side((x1, yf), (x1, yb)), Side((x1, yb), (x0, yb)), Side((x0, yb), (x0, yf))
    def wall(sd, a, b, z0, z1, mat=wh, o=0.):
        n = max(1, round((b - a) / 5)) if lod == 0 else 1; [sd.panel(m, a + (b - a) * q / n, a + (b - a) * (q + 1) / n, z0, z1, rect(mat, (b - a) / n, z1 - z0, r), o) for q in range(n)]
    if near: flat(m, -24, 24, yf - FWALK - .2, 24, .06, "concrete", r); Side((-24, yf - FWALK - .2), (24, yf - FWALK - .2)).panel(m, 0, 48, -.5, .06, rect("concrete", 3, .5, r)); Side((24, 24), (-24, 24)).panel(m, 0, 48, -.5, .06, rect("concrete", 3, .5, r))
    else: m.quad((-24, yf - FWALK, .06), (24, yf - FWALK, .06), (24, 24, .06), (-24, 24, .06), rect("concrete"))
    cz = 3.7   # the underside of the canopy
    # the front: glass from post to post, the doors in the middle, a white band above for the sign
    wall(fr, 0, W, -.3, .25, blue); wall(fr, 0, W, cz, top)
    n = 8; bw = W / n
    for q in range(n):
        a = bw * q + .35; b = bw * (q + 1) - .35; uv = rect("shop_convenience"); uv = [uv[1], uv[0], uv[3], uv[2]] if q % 2 else uv
        if q in (3, 4): fr.panel(m, a, b, .25, cz, rect("dark"), -.02); near and [fr.panel(m, a + .5 + 2.3 * k, a + .5 + 2.3 * k + 1.9, .25, 2.9, rect("door4") if False else rect("shop_fastfood", 1.9, 2.6, random.Random(k + q)), .0) for k in range(2)]
        else: fr.panel(m, a, b, .25, 3.35, uv); fr.panel(m, a, b, 3.35, cz, rect(blue))
        if near: fr.box(m, bw * q - .35, bw * q + .35, .25, cz, .12, rect(wh, .7, 3, r), rect(wh, .3, 3, r))
    if near: fr.box(m, W - .35, W, .25, cz, .12, rect(wh, .7, 3, r), rect(wh, .3, 3, r))
    wall(fr, 0, W, cz, cz + .02)
    # the covered walk: a flat canopy on posts, blue along its edge, lamps under it
    y0 = yf - FWALK
    if near:
        m.quad((x0, y0, cz), (x0, yf, cz), (x1, yf, cz), (x1, y0, cz), rect("soffit")); m.quad((x0, y0, cz + .45), (x1, y0, cz + .45), (x1, yf, cz + .45), (x0, yf, cz + .45), rect("concrete", 3, 2, r))
        Side((x0, y0), (x1, y0)).panel(m, 0, W, cz, cz + .45, rect(blue)); Side((x1, y0), (x1, yf)).panel(m, 0, FWALK, cz, cz + .45, rect(blue)); Side((x0, yf), (x0, y0)).panel(m, 0, FWALK, cz, cz + .45, rect(blue))
        for x in FCOLS: block(m, x - .16, x + .16, y0 + .1, y0 + .42, .06, cz, rect(wh, .3, 3, r))
        for q in range(n): cx = x0 + bw * (q + .5); block(m, cx - .9, cx + .9, yf - 1.3, yf - 1.2, cz - .1, cz - .02, rect("lamp")); m.quad((cx - .9, yf - 1.3, cz - .1), (cx - .9, yf - 1.2, cz - .1), (cx + .9, yf - 1.2, cz - .1), (cx + .9, yf - 1.3, cz - .1), rect("lamp"))
        for cx in (-9.5, 9.5):   # trolleys wait in two pens
            for yy in (y0 + .5, y0 + 1.6): two = both_sides(m, (cx - 1.6, yy, .9), (cx + 1.6, yy, .9), (cx + 1.6, yy, .98), (cx - 1.6, yy, .98), rect("steel")); [block(m, cx + e * 1.6 - .03, cx + e * 1.6 + .03, yy - .03, yy + .03, .06, .95, rect("steel")) for e in (-1, 1)]
        for x in (-18., -6., 6., 18.):   # lamp posts at the edge of the walk, an arm out over the cars
            block(m, x - .08, x + .08, y0 - .18, y0 - .02, .06, 7.2, rect("steel")); block(m, x - .12, x + .12, y0 - 2.4, y0 - .1, 7.1, 7.22, rect("steel")); block(m, x - .22, x + .22, y0 - 2.6, y0 - 1.7, 7.0, 7.1, rect("lamp")); m.quad((x - .22, y0 - 2.6, 7.), (x - .22, y0 - 1.7, 7.), (x + .22, y0 - 1.7, 7.), (x + .22, y0 - 2.6, 7.), rect("lamp"))
    else: Side((x0, y0), (x1, y0)).panel(m, 0, W, cz, cz + .45, rect(blue)); m.quad((x0, y0, cz + .45), (x1, y0, cz + .45), (x1, yf, cz + .45), (x0, yf, cz + .45), rect("concrete"))
    for x in (-18., -6., 6., 18.): mount("light_white", x, y0 - 2.2, 6.6)
    if near:
        for z in (cz + .75, cz + 1.0, top - .5): fr.box(m, 0, W, z, z + .12, .08, rect(blue), rect(blue), True)   # blue lines along the white band
        fr.box(m, 0, W, top + .65, top + .9, .12, rect(blue), rect(blue), True)
    # the sides and the back
    for sd in (ri, le): wall(sd, 0, sd.len, -.3, 4.2, "concrete"); wall(sd, 0, sd.len, 4.2, top)
    d0, d1, dd, dh = FDOCK
    wall(ba, 0, W, -.3, 4.2, "block"); wall(ba, 0, W, 4.2, top, "concrete")
    block(m, d0, d1, yb, yb + dd, -.3, dh, rect("concrete", 4, 1.2, r), rect("concrete", 4, 2.6, r), faces="rbl")   # the dock, as high as the floor of a truck
    for k in range(4): a = W / 2 - 13.4 + 7.1 * k; ba.panel(m, a, a + 4.2, dh, dh + 2.9, rect(("shut_grey", "shut_blue", "shut_grey", "shut_green")[k]), .04); near and [ba.box(m, a + e, a + e + .25, dh - .5, dh - .1, dd + .12, rect("dark"), rect("dark"), True) for e in (.3, 3.65)]
    if near:
        m.quad((d0 - .6, yb, dh + 3.5), (d0 - .6, yb + dd + .8, dh + 3.2), (d1 + .6, yb + dd + .8, dh + 3.2), (d1 + .6, yb, dh + 3.5), rect("iron_grey", 4, 3, r)); m.quad((d0 - .6, yb + dd + .8, dh + 3.17), (d0 - .6, yb, dh + 3.47), (d1 + .6, yb, dh + 3.47), (d1 + .6, yb + dd + .8, dh + 3.17), rect("dark"))
        for x in (d0 - .3, 0, d1 + .3): block(m, x - .06, x + .06, yb + dd + .6, yb + dd + .72, .06, dh + 3.2, rect("steel"))
        for e, x in ((1, d1), (-1, d0)): [block(m, x + e * .32 * k - (.32 if e < 0 else 0), x + e * .32 * k + (.32 if e > 0 else 0), yb + .3, yb + 1.5, -.3, dh - .24 * (k + 1), rect("concrete", .3, 1, r), rect("concrete", .3, 1.2, r)) for k in range(4)]   # steps at both ends
        ba.panel(m, 3, 4, .08, 2.2, rect("door4"), .04); ba.panel(m, W - 4.2, W - 3.2, .08, 2.2, rect("door3"), .04)
        for a, b in (((-24, yb), (-24, 24)), ((24, 24), (24, yb))): sd = Side(a, b); [sd.panel(m, 0, sd.len, -.3, 2.2, rect("block", 4, 2.2, r), o) for o in (0,)]; Side(b, a).panel(m, 0, sd.len, -.3, 2.2, rect("block", 4, 2.2, r), .14)   # walls to the neighbours; the back stays open
    mount("dumpster", -21, yb + 2.2, .06, 90); mount("dumpster", -21, yb + 5, .06, 90); mount("trash_bags", 21.5, yb + 1.6, .06); mount("junk_pile", 21, yb + 5.5, .06)
    for x in (-9, 9): mount("light_alley", x, yb + dd + 1.2, 4.2)
    for q in (.8, 3.2): [mount("aircon", *ba.at(W / 2 + e * (19.5 + q), 0, .1)[:2], 5.4, 180) for e in (-1, 1)]
    # the roof: a low wall round it, machines at the back, the billboards along the front
    flat(m, x0, x1, yf, yb, top, "concrete", r)
    for sd in (fr, ri, ba, le):
        wall(sd, 0, sd.len, top, top + .9, wh if sd is fr else "concrete")
        if near: q = Side((sd.at(sd.len, 0)[0], sd.at(sd.len, 0)[1]), sd.o); sd.panel(m, 0, sd.len, top + .9, top + .901, rect("trim"), 0, -.15); q.panel(m, .15, q.len - .15, top, top + .9, rect("concrete", 3, 1, r), .15)
    block(m, 18, 21.4, yb - 4.6, yb - .8, top, top + 2.6, rect(wh, 3, 2.6, r), rect("concrete", 2.8, 3.5, r))
    for x in (-18, -12, -6, 0, 6, 12): mount("hvac", x, yb - 4, top)
    mount("water_tank", -21.5, yb - 2, top); mount("water_tank", -21.5, yb - 4.2, top); mount("antenna", 19.7, yb - 2.7, top + 2.6); [mount("solar", x, 3, top) for x in (-15, -5, 5, 15)]
    for q in range(n): mount("light_shop", x0 + bw * (q + .5), yf - 1.2, cz - .5)
    for x in (-8, 0, 8): mount("light_white", x, yf - 2.6, 6.4)
    if mounts is not None:
        for size, art, bx, by, up, turn in s["roofads"]: mounts.append(dict(kind=f"billboard_{size}_{art}", x=bx, y=round(yf + by, 2), z=round(top + up, 2), turn=turn))
    return m


def layer(k, fine):
    """One level of Fernando's sign as a solid, one deep, lying in x and y: its points, its faces (points, which way they look)."""
    if ("f", k, fine) not in _LET:
        cu = bpy.data.curves.new("t", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = .5
        for shape in FSIGN["levels"][k][0 if fine else 1]:
            for ring in shape: sp = cu.splines.new("POLY"); sp.points.add(len(ring) - 1); sp.use_cyclic_u = True; [setattr(q, "co", (x, y, 0, 1)) for q, (x, y) in zip(sp.points, ring)]
        ob = bpy.data.objects.new("t", cu); bpy.context.scene.collection.objects.link(ob); me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        _LET["f", k, fine] = [tuple(p.co) for p in me.vertices], [(tuple(p.vertices), round(p.normal[2])) for p in me.polygons]; bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
    return _LET["f", k, fine]


def fernandos_neon(name, lod, mounts=None):
    """The sign: a navy plate, a white one on it, the blue letters on that, each standing out further."""
    m = Mesh(); fr = Side((FX0, FYF), (FX1, FYF)); wide = 20.5; x = (FX1 - FX0 - wide) / 2; base = 3.7 + .45 + (FTOP - 4.15 - FSIGN["high"] * wide) / 2 + .1
    for k, (face, side, out) in enumerate((("fnavy", "fside", .22), ("fwhite", "fwhite", .5), ("fblue", "fside", .85))):
        vs, fs = layer(k, lod == 0); mid = lambda n: [((nrect(n)[0][0] + nrect(n)[2][0]) / 2, (nrect(n)[0][1] + nrect(n)[2][1]) / 2)]; cf, cs = mid(face), mid(side); back = (0, .2, .48)[k]
        for idx, nz in fs:
            if nz < 0 or lod == 2 and nz == 0: continue
            q = [fr.at(x + vs[i][0] * wide, base + vs[i][1] * wide, back + (vs[i][2] + .5) * (out - back)) for i in idx]
            for i in range(1, len(q) - 1):
                u, v = [q[i][e] - q[0][e] for e in range(3)], [q[i + 1][e] - q[0][e] for e in range(3)]
                if (u[1] * v[2] - u[2] * v[1]) ** 2 + (u[2] * v[0] - u[0] * v[2]) ** 2 + (u[0] * v[1] - u[1] * v[0]) ** 2 > 1e-9: m.tri(q[0], q[i], q[i + 1], (cf if nz else cs) * 3)
    return m




SOLO = dict(discovery=discovery, fernandos=fernandos); NEON = dict(KLYMart02=fernandos_neon); SHEETS = ("atlas/KLYAtlas", "neon/KLYNeon")

Y["KLYLikod39"] = dict(w=6, d=2, kind="cars", seed=7353)   # belongs to Discovery


G = {"KLYDaan01R": dict(w=1, d=2), "KLYDaan01L": dict(w=1, d=2)}


def to_object(m, name, scale=100):
    look = X.get(name.split("_")[0], {}).get("sheet", "KLYAtlas")
    me = bpy.data.meshes.new(name); me.from_pydata([(x * scale, y * scale, z * scale) for x, y, z in m.v], [], m.f); layer = me.uv_layers.new(name="UVMap")
    for i, uv in enumerate(m.uv): layer.data[i].uv = uv
    me.materials.append(bpy.data.materials.get(look) or bpy.data.materials.new(look)); me.update(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o


def main(out):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.unit_settings.scale_length = .01; report = []; every = {}
    for name, s in [*P.items(), *Y.items(), *G.items(), *X.items()]:
        look = s.get("sheet", "KLYAtlas") if name in X else "KLYAtlas"; file = f"{name}_{s['w']}x{s['d']}"; os.makedirs(f"{out}/{file}", exist_ok=True); counts = []; mounts = []
        for lod in range(3):
            m = (building if name in P else backyard if name in Y else NEON.get(name[:-1], neon) if name in X else gap)(name, lod, mounts if lod == 0 else None); o = to_object(m, file + (f"_LOD{lod}" if lod else "")); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
            bpy.ops.export_scene.fbx(filepath=f"{out}/{file}/{o.name}.fbx", use_selection=True, axis_forward="-Z", axis_up="Y", bake_space_transform=True, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", object_types={"MESH"}, use_triangles=True, mesh_smooth_type="FACE", use_tspace=False, bake_anim=False, path_mode="STRIP")
            counts.append(m.tris); size = [round(max(p[k] for p in m.v) - min(p[k] for p in m.v), 1) for k in range(3)] if lod == 0 else size; bpy.data.objects.remove(o)
        json.dump({"sharedAssets": {f"*{{Model}}/_{k}Map": f"../{look}/{look}_{f}.png" for k, f in (("BaseColor", "BaseColor"), ("Normal", "Normal"), ("Mask", "MaskMap"))} | {"*{Model}/_Emissive": f"../{look}/{look}_Emissive.png"}}, open(f"{out}/{file}/settings.json", "w"), indent=2); every[file] = mounts
        report.append(dict(name=file, floors=s.get("floors", 0), lod0=counts[0], lod1=counts[1], lod2=counts[2], size=size, mounts=len(mounts))); print("%-20s %d fl  %5d %5d %4d  %s  %d mounts" % (file, s.get("floors", 0), *counts, size, len(mounts)))
    os.makedirs(f"{out}/KLYAtlas", exist_ok=True); [os.makedirs(f"{out}/{a.split('/')[1]}", exist_ok=True) for a in SHEETS]; [shutil.copy(f"{HERE}/{a}_{t}.png", f"{out}/{a.split('/')[1]}/") for t in ("BaseColor", "Normal", "MaskMap", "Emissive") for a in SHEETS]; json.dump(report, open(f"{out}/../docs/triangles.json", "w"), indent=1); json.dump(every, open(f"{out}/../docs/mounts.json", "w"), indent=1)


if __name__ == "__main__": main(os.path.abspath(sys.argv[1]))
