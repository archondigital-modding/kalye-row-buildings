"""Kalye kit, step 3: what the mod reads. python build_data.py -> Mod/Data/buildings.json, yards.json (after build_kit.py)

Every building stands on its own lot, and again on deeper ones with a backyard behind it. The game mostly picks the deepest lot that fits a zone,
so lots of four cells, the most common, come with two different backs each."""
import json, math, os, random
import build_kit as K
ROOT = os.path.dirname(K.HERE); M = json.load(open(f"{ROOT}/docs/mounts.json"))
# name: (name in the game, club). Saves know the buildings by the first name: do not change it.
NAMES = {
    "KLYTindahan01": ("Tindahan ni Aling Nena",),
    "KLYTindahan02": ("Sari-sari Store",),
    "KLYSilog01": ("Ratsilog",),
    "KLYSilog02": ("Meowsilog",),
    "KLYSisig01": ("Planet Sisig",),
    "KLYManok01": ("Bida Manok",),
    "KLYMart01": ("24 Oras Mart",),
    "KLYHardware01": ("Kalye Hardware, Generic Manpower",),
    "KLYBodega01": ("Kalye Bodega, Typical Travel",),
    "KLYTalipapa01": ("Talipapa",),
    "KLYUkay01": ("Ukay-ukay",),
    "KLYKTV01": ("Red Lantern KTV", True),
    "KLYPaupahan01": ("Paupahan over the Botika",),
    "KLYPaupahan02": ("Paupahan over LabadabaDoo",),
    "KLYVulca01": ("Vulcanizing Shop",),
    "KLYDuloL01": ("Alley Corner, left",),
    "KLYDuloR01": ("Alley Corner, right",),
    "KLYPautang01": ("Pautangna and Pautangnanaman",),
    "KLYKanto01": ("Kanto (pata) Tim",),
    "KLYDisko01": ("Hatinggabi", True),
    "KLYDisko02": ("Bahala Na!", True),
    "KLYKTV02": ("Huli ka Balbon", True),
    "KLYKTV03": ("O-beer-Taym", True),
    "KLYMasahe01": ("Sons of Borat",),
    "KLYHotel01": ("Anuto Inn",), "KLYHotel02": ("Hotel Shoge",), "KLYHotel03": ("Hotel New York",),
    "KLYMasahe02": ("Boys of Borat",), "KLYMasahe03": ("Spa There Man",), "KLYMasahe04": ("Happyland Spa",), "KLYMasahe05": ("Wakasan Spa",),
    "KLYTunog01": ("Si Raon",), "KLYTunog02": ("Boyet's Sound, Ligaya Electronics",), "KLYTunog03": ("Makati Sound Machine",), "KLYTunog04": ("Mang Andeng's Music Store",),
    "KLYLuma01": ("Gran Hotel Kahapon",), "KLYLuma06": ("Edificio Pagod",), "KLYLuma02": ("Casa Adobe",), "KLYLuma07": ("Casa Adobe Dos",), "KLYLuma03": ("Casa Balkonahe",), "KLYLuma04": ("Balkonahe ni Tim",), "KLYLuma05R": ("Luma Center",), "KLYLuma05L": ("Luma Center",),
    "KLYModerno01": ("Moderno Terraces",), "KLYModerno02": ("Moderno Apartments",), "KLYModerno03": ("Moderno Annex",), "KLYModerno04": ("Moderno Tower",), "KLYModerno05": ("Moderno Walk-up",),
    "KLYEskina01R": ("Doña Malou Building",),
    "KLYEskina01L": ("Doña Malou Building",),
    "KLYEskina02R": ("Don Tasyo Building",),
    "KLYEskina02L": ("Don Tasyo Building",),
    "KLYEskina03R": ("Eskina Offices",),
    "KLYEskina03L": ("Eskina Offices",),
    "KLYDisko03": ("Discovery", True), "KLYMart02": ("Fernando's",),
    "KLYHardware02": ("Kalye Hardware, Balikan Travel",),
    "KLYHardware03": ("Kalye Hardware, Ordinary Security",),
    "KLYHardware04": ("Kalye Hardware, Average Training",),
    "KLYHardware05": ("Kalye Hardware, Same Day Same Pay",),
    "KLYHardware06": ("Kalye Hardware, Medyo Malayo Travel",),
    "KLYBodega02": ("Kalye Bodega, Gising Pa Security",),
    "KLYBodega03": ("Kalye Bodega, Basta Pasado Training",),
    "KLYBodega04": ("Kalye Bodega, Pwede Na Placement",),
    "KLYBodega05": ("Kalye Bodega, Tulog Manok Security",),
    "KLYBodega06": ("Kalye Bodega, Sakto Lang Computer",),
    "KLYHardware07": ("Kalye Hardware, Ang Dating Doon",),
    "KLYBodega07": ("Kalye Bodega, Unity Ministries",),
}
LATE = set()   # added after 0.5.2: they go to the end of the list, so that every older building keeps its place in it, and with that its plants and wrecks
WHOLE = {"KLYLuma01": "KLYLikod38"}   # these come with a back of their own, five cells deep, and never without
BACK = {"court": "galleries, staff rooms and kitchens around a yard", "cars": "parking at the back", "wall": "walled backyard", "wing": "extension at the back", "row": "rental rooms at the back", "steps": "shacks at the back", "bits": "lean-tos at the back"}
# The game would rather build whatever holds the most homes on its width, over and over. So every front holds the same per cell of width, counting the
# shop as one; only the five-cell lots get more, or they would never beat the four-cell ones.
HOMES = lambda w, d: 6 * w - 1 + (w if d == 5 else 0)

OLD = {"KLYModerno01_3x2": {"3x3": "KLYLikod07_3x1", "3x4": "KLYLikod19_3x2", "3x4b": "KLYLikod17_3x2", "3x5": "KLYLikod27_3x3"}, "KLYModerno03_3x2": {"3x3": "KLYLikod08_3x1", "3x4": "KLYLikod17_3x2", "3x4b": "KLYLikod18_3x2", "3x5": "KLYLikod37_3x3"},
       "KLYModerno04_2x2": {"2x3": "KLYLikod29_2x1", "2x4": "KLYLikod14_2x2", "2x4b": "KLYLikod16_2x2", "2x5": "KLYLikod23_2x3"}, "KLYLuma07_3x2": {"3x3": "KLYLikod07_3x1", "3x4": "KLYLikod19_3x2", "3x4b": "KLYLikod17_3x2", "3x5": "KLYLikod27_3x3"}}

def painted():
    """Where our own faces and names are on each model: file -> [(what, x, y, z)], the middle of each."""
    at = {}; here = [None]; face, scribble = K.face, K.scribble
    def f(m, sd, x, z, h, out, lod, r, who): at.setdefault(here[0], []).append(("face", *sd.at(x + K.FACES[who]["w"] * h / 2, z + h / 2, 0))); return face(m, sd, x, z, h, out, lod, r, who)
    def g(m, sd, x, z, w, h, *rest): at.setdefault(here[0], []).append(("name", *sd.at(x + w / 2, z + h / 2, 0))); return scribble(m, sd, x, z, w, h, *rest)
    K.face, K.scribble = f, g
    for many, build in ((K.P, K.building), (K.Y, K.backyard), (K.G, K.gap)):
        for n, q in many.items(): here[0] = f"{n}_{q['w']}x{q['d']}"; build(n, 0)
    K.face, K.scribble = face, scribble; return at


PAINTED = painted()


def covers(file, q):
    """Would spray paint from another pack hide our own? A face never, a name on every other wall: some walls should be a mess."""
    if q["kind"] != "decal_tag": return False
    for what, x, y, z in PAINTED.get(file, []):
        along, off = (q["x"] - x, q["y"] - y) if q["turn"] % 180 == 0 else (q["y"] - y, q["x"] - x)
        if abs(off) < 1 and abs(along) < q["w"] / 2 + .8 and abs(q["z"] - z) < q["h"] / 2 + .6 and (what == "face" or random.Random(f"mess{file}{x:.0f}{y:.0f}").random() < .5): return True
    return False


def in_frame(q, b):
    """Would this stand in the way of the billboard b?"""
    if b["kind"].startswith("billboard_wall"): return abs(q["x"] - b["x"]) < 6.8 and abs(q["z"] - b["z"]) < 4.3 and -2.8 < q["y"] - b["y"] < 2.2   # aircons, plants and lights behind a board on the front
    hw, front, back = {"large": (4.7, 2.0, 2.9), "huge": (6.7, 1.85, 3.5), "tall": (7.6, 5.0, 3.5)}[b["kind"].split("_")[1]]; t = math.radians(b["turn"]); dx, dy = q["x"] - b["x"], q["y"] - b["y"]; u, v = dx * math.cos(t) + dy * math.sin(t), -dx * math.sin(t) + dy * math.cos(t); more = {"hvac": 1.3, "solar": 1.9, "water_tank": .9}.get(q["kind"], .3)
    return q["z"] > b["z"] - (2 if more > .3 else 1.5) and abs(u) < hw + more and -front - .3 < v < back + more


def places(file, ads=False):
    boards = [q for q in M[file] if q["kind"].startswith("billboard_")]; rest = [q for q in M[file] if q not in boards and not (ads and any(in_frame(q, b) for b in boards))]
    return [[q["kind"], q["x"], q["y"], q["z"], q["turn"]] + ([q["w"], q["h"]] if "w" in q else []) for q in rest + (boards if ads else []) if not covers(file, q)]


def parking(w, x, kind):
    """Real parking behind a building on a lot of w x 4 cells, reached at x metres from its middle. The bays are the game's own, 2.9 x 5.9 m; the way in is
    one of its invisible car paths, which ends just short of the road and finds it by itself, as at the game's own houses. y runs to the back, 0 in the middle of the lot."""
    W = w * 8.; rows = ((3.05, 0), (12.75, 180)); aisle = 7.87; n = int((W - .7) // 2.9); slots = []; first = -(n - 1) * 1.45
    for y, turn in rows: slots += [[round(first + 2.9 * k, 2), y, turn] for k in range(n) if turn or abs(first + 2.9 * k - x) > 3.3]
    end = [round(first, 2), round(first + 2.9 * (n - 1), 2)]; paths = [[x, -14.5, x, aisle, 0, 1]] + [[x, aisle, e, aisle, 1, 2 + i] for i, e in enumerate(end) if abs(e - x) > 4]
    return dict(way=kind, x=x, slots=slots, paths=paths)


def main():
    out = []; more = []; turn = {}
    for n, s in K.P.items():
        if s.get("unique"): continue   # see the end
        w, d = s["w"], s["d"]; mesh = f"{n}_{w}x{d}"; name, *club = NAMES[n]; base = dict(id=mesh, mesh=mesh, w=w, d=d, name=name, floors=s["floors"], homes=HOMES(w, d), club=bool(club), corner={"r": "right", "l": "left"}.get(s.get("corner"), ""), **({"signs": [[f"{x}_{w}x{d}", None] for x in s["signs"]]} if "signs" in s else {})); out.append(dict(base, mounts=places(mesh)))
        if n in WHOLE: y = WHOLE[n]; dd = K.Y[y]["d"]; out[-1]["part"] = True; more.append(dict(base, id=f"{n}_{w}x{d + dd}", d=d + dd, homes=HOMES(w, d + dd), yard=f"{y}_{w}x{dd}", back=BACK["court"])); continue
        if "drive" in s: out[-1]["part"] = True; continue   # a driveway has to lead to the parking, see below
        if "corner" in s: continue
        for deep, times in ([(3, 1), (4, 2), (5, 1)] if d == 2 else [(4, 1), (5, 1)]):
            size = (w, deep - d); fits = [y for y, q in K.Y.items() if (q["w"], q["d"]) == size and q["kind"] not in ("cars", "court")]; random.Random(str(size)).shuffle(fits)
            for t in range(times):
                k = turn[size] = turn.get(size, -1) + 1; y = fits[k % len(fits)]; kind = K.Y[y]["kind"]
                more.append(dict(base, id=f"{n}_{w}x{deep}{'b' * t}", d=deep, homes=HOMES(w, deep), yard=f"{y}_{size[0]}x{size[1]}", back=BACK[kind]))
    lots = {w: [y for y, q in K.Y.items() if q["kind"] == "cars" and q["w"] == w] for w in (2, 3)}; k = 0
    for i, (n, s) in enumerate(K.P.items()):
        w, d = s["w"], s["d"]; mesh = f"{n}_{w}x{d}"; name, *club = NAMES[n]
        if n in WHOLE or s.get("unique"): continue
        if "drive" in s: x = next(q["x"] for q in M[mesh] if q["kind"] == "drive"); wide, gap = w, {}   # through the ground floor
        elif d == 2 and w < 3 and "corner" not in s and "lean" not in s and i % 3 == 0: k += 1; side = 1 if k % 2 else -1; wide = w + 1; x = side * (wide * 4 - 4.); gap = dict(dx=-side * 4., slab="KLYDaan01R_1x2" if side > 0 else "KLYDaan01L_1x2", slabx=x)   # past it
        else: continue
        y = lots[wide][i % len(lots[wide])]; more.append(dict(id=f"{n}_{wide}x4{'p' if 'drive' in s else 'g'}", mesh=mesh, w=wide, d=4, name=name, floors=s["floors"], homes=HOMES(w, 4), club=bool(club), corner="", yard=f"{y}_{wide}x2", back=BACK["cars"], **gap, parking=parking(wide, round(x, 2), "under" if "drive" in s else "beside")))
    # Until 0.4.1 the driveway buildings also came with ordinary backyards. Cities from then still ask for them: known to the game, no longer built, and rebuilt where they stand.
    first = {q["mesh"]: q for q in out}
    for mesh, yards in OLD.items():
        for lot, y in yards.items():
            b = {k: v for k, v in first[mesh].items() if k != "mounts"}; deep = int(lot.split("x")[1][0]); more.append(dict(b, id=f"{mesh.split('_')[0]}_{lot}", d=deep, homes=HOMES(b["w"], deep), yard=y, back=BACK[K.Y[y.split("_")[0]]["kind"]], part=True))
    # The same buildings with their billboards up. They never grow by themselves: BillboardSystem swaps them in where the place is right.
    seen = set(); twins = []
    for q in out + more:
        if q.get("part") or not any(m["kind"].startswith("billboard_") for m in M[q["mesh"]]): continue
        q2 = {k: v for k, v in q.items() if k != "mounts"}; q2.update(id=q["id"] + "_ad", plain=q["id"]); q["mesh"] in seen or q2.update(admounts=places(q["mesh"], True)); seen.add(q["mesh"]); twins.append(q2)
    # The unique buildings are not for the zone: placed by hand, one of each to a city, their billboards always up. Last, so that nothing else changes its place in the list.
    n, s = "KLYDisko03", K.P["KLYDisko03"]; mesh = f"{n}_6x2"; x = next(q["x"] for q in M[mesh] if q["kind"] == "drive")
    unique = [dict(id=f"{n}_6x4", mesh=mesh, w=6, d=4, name=NAMES[n][0], floors=s["floors"], homes=10, club=True, corner="", unique=True, icon="Discovery.png", yard="KLYLikod39_6x2",
                   about="Disco, KTV, parking at the back. A white palace in pink neon with three billboards on its roof, from the days when Sta. Mesa stayed up all night. Some like it hot.",
                   signs=[[f"{n}{k}_6x2", turn] for k, turn in (("N", None), *((c, f"run{i}of{len(K.RUN)}") for i, c in enumerate(K.RUN)), ("P", "bulb0"), ("Q", "bulb1"))], parking=parking(6, round(x, 2), "under"), mounts=places(mesh, True))]
    # Fernando's: one row of cars in front, across a lane along the street; y runs to the back, 0 in the middle of the lot, which is 48 m deep.
    # "dock": where lorries with goods are sent. The game ties that point to the nearest road, which is the alley behind if there is one, and otherwise the street in front.
    n = "KLYMart02"; mesh = f"{n}_6x6"; row = [round(-21.75 + 2.9 * k, 2) for k in range(16)]; lane = -20.4
    cars = dict(way="front", x=0, foot=23.5, dock=[0, round(K.FYB + K.FDOCK[2] + 3.4, 2)], ground=[-24 + .3, round(K.FYF - K.FWALK - .1, 2)], slots=[[x, -14.1, 180] for x in row if abs(x) > 3], paths=[[0, -22.5, 0, lane, 0, 1], [0, lane, row[0], lane, 1, 2], [0, lane, row[-1], lane, 1, 3]])
    unique.append(dict(id=mesh, mesh=mesh, w=6, d=6, name=NAMES[n][0], floors=2, homes=4, club=False, corner="", unique=True, icon="Fernandos.png", about="The supermarket everybody's mother went to on Saturdays: a row of parking in front, billboards along the roof, and a loading dock at the back that wants an alley behind it.",
                       signs=[[f"{n}N_6x6", None]], parking=cars, mounts=places(mesh, True)))
    # Discovery: the rear recedes toward the right while the front and billboard beam positions stay fixed.
    for fitting in unique[0]["mounts"]:
        kind, x, y = fitting[:3]
        if y > 0 and kind in ("aircon", "hvac", "solar", "water_tank", "antenna", "light_white"):
            fraction = 1.0 if y >= 7.51 else min(1.0, (y + 2.9) / 10.6)
            fitting[2] = round(y - math.tan(math.radians(3)) * (23.98 + x) * fraction, 3)
            if kind == "aircon": fitting[4] = 177
    line = lambda q: "\n " + json.dumps(q, ensure_ascii=False)
    unique.append({'id': 'KLYClubNouveau_3x3', 'mesh': 'KLYClubNouveau_3x3', 'w': 3, 'd': 3, 'name': 'Club Nouveau', 'floors': 3, 'homes': 17, 'club': True, 'corner': '', 'mounts': [['light_shop', 0, -9.6, 3.4, 0], ['light_neon_amber', 0, -10.6, 5, 0], ['light_alley', 0, 10.1, 2.7, 180]], 'unique': True, 'icon': 'ClubNouveau.png', 'about': 'A mint and ivory Art Deco nightclub with curved windows, a rooftop terrace and a glowing vertical sign. One per city.'})  # Hand-placed only; preserve all other indices.
    open(f"{ROOT}/Mod/Data/buildings.json", "w", encoding="utf-8").write("[" + ",".join(map(line, [q for q in out + more if q["mesh"] not in LATE] + twins + [q for q in out + more if q["mesh"] in LATE] + unique)) + "\n]\n")
    open(f"{ROOT}/Mod/Data/yards.json", "w", encoding="utf-8").write("{" + ",".join(f'\n "{y}_{q["w"]}x{q["d"]}": ' + json.dumps(dict(kind=q["kind"], mounts=places(f"{y}_{q['w']}x{q['d']}"))) for y, q in [*K.Y.items(), *((g, dict(q, kind="gap")) for g, q in K.G.items())]) + "\n}\n")
    kinds = [K.Y[q["yard"].split("_")[0]]["kind"] for q in more]; print(len(twins), "with billboards,", len(out), "buildings,", len(more), "with a backyard:", {k: kinds.count(k) for k in BACK}, "| unused yards", sorted({f"{y}_{q['w']}x{q['d']}" for y, q in K.Y.items()} - {q["yard"] for q in more + unique if "yard" in q}))


if __name__ == "__main__": main()
