"""Kalye kit, step 3: what the mod reads. python build_data.py -> Mod/Data/buildings.json, yards.json (after build_kit.py)

Every building stands on its own lot, and again on deeper ones with a backyard behind it. The game mostly picks the deepest lot that fits a zone,
so lots of four cells, the most common, come with two different backs each."""
import json, os, random
import build_kit as K
ROOT = os.path.dirname(K.HERE); M = json.load(open(f"{ROOT}/docs/mounts.json"))
# name: (name in the game, homes, club). Saves know the buildings by the first name: do not change it.
NAMES = {
    "KLYTindahan01": ("Tindahan ni Aling Nena", 4),
    "KLYTindahan02": ("Sari-sari Store", 4),
    "KLYSilog01": ("Ratsilog", 4),
    "KLYSilog02": ("Meowsilog", 6),
    "KLYSisig01": ("Planet Sisig", 8),
    "KLYManok01": ("Bida Manok", 8),
    "KLYMart01": ("24 Oras Mart", 12),
    "KLYHardware01": ("Kalye Hardware, Generic Manpower", 4),
    "KLYBodega01": ("Kalye Bodega, Typical Travel", 6),
    "KLYTalipapa01": ("Talipapa", 12),
    "KLYUkay01": ("Ukay-ukay", 12),
    "KLYKTV01": ("Red Lantern KTV", 4, True),
    "KLYPaupahan01": ("Paupahan over the Botika", 16),
    "KLYPaupahan02": ("Paupahan over LabadabaDoo", 8),
    "KLYVulca01": ("Vulcanizing Shop", 4),
    "KLYDuloL01": ("Alley Corner, left", 6),
    "KLYDuloR01": ("Alley Corner, right", 4),
    "KLYPautang01": ("Pautangna and Pautangnanaman", 8),
    "KLYKanto01": ("Kanto (pata) Tim", 6),
    "KLYDisko01": ("Hatinggabi", 2, True),
    "KLYDisko02": ("Bahala Na!", 2, True),
    "KLYKTV02": ("Huli ka Balbon", 2, True),
    "KLYKTV03": ("O-beer-Taym", 6, True),
    "KLYMasahe01": ("Sons of Borat", 4),
    "KLYHotel01": ("Anuto Inn", 14), "KLYHotel02": ("Hotel Shoge", 22), "KLYHotel03": ("Hotel New York", 11),
    "KLYMasahe02": ("Boys of Borat", 4), "KLYMasahe03": ("Spa There Man", 6), "KLYMasahe04": ("Happyland Spa", 4), "KLYMasahe05": ("Wakasan Spa", 6),
    "KLYTunog01": ("Si Raon", 4), "KLYTunog02": ("Boyet's Sound, Ligaya Electronics", 8), "KLYTunog03": ("Makati Sound Machine", 12), "KLYTunog04": ("Mang Andeng's Music Store", 6),
    "KLYEskina01R": ("Doña Malou Building", 12),
    "KLYEskina01L": ("Doña Malou Building", 12),
    "KLYEskina02R": ("Don Tasyo Building", 8),
    "KLYEskina02L": ("Don Tasyo Building", 8),
    "KLYEskina03R": ("Eskina Offices", 12),
    "KLYEskina03L": ("Eskina Offices", 12),
    "KLYHardware02": ("Kalye Hardware, Balikan Travel", 4),
    "KLYHardware03": ("Kalye Hardware, Ordinary Security", 4),
    "KLYHardware04": ("Kalye Hardware, Average Training", 4),
    "KLYHardware05": ("Kalye Hardware, Same Day Same Pay", 4),
    "KLYHardware06": ("Kalye Hardware, Medyo Malayo Travel", 4),
    "KLYBodega02": ("Kalye Bodega, Gising Pa Security", 6),
    "KLYBodega03": ("Kalye Bodega, Basta Pasado Training", 6),
    "KLYBodega04": ("Kalye Bodega, Pwede Na Placement", 6),
    "KLYBodega05": ("Kalye Bodega, Tulog Manok Security", 6),
    "KLYBodega06": ("Kalye Bodega, Sakto Lang Computer", 6),
    "KLYHardware07": ("Kalye Hardware, Ang Dating Doon", 4),
    "KLYBodega07": ("Kalye Bodega, Unity Ministries", 6),
}
BACK = {"wall": "walled backyard", "park": "parking at the back", "wing": "extension at the back", "row": "rental rooms at the back", "steps": "shacks at the back", "bits": "lean-tos at the back"}
MORE = {"wall": lambda w, d: 0, "park": lambda w, d: 0, "wing": lambda w, d: 2 * min(2, d), "row": lambda w, d: 2 * w, "steps": lambda w, d: w * min(2, d), "bits": lambda w, d: w}


def places(file): return [[q["kind"], q["x"], q["y"], q["z"], q["turn"]] + ([q["w"], q["h"]] if "w" in q else []) for q in M[file]]


def main():
    out = []; more = []; turn = {}
    for n, s in K.P.items():
        w, d = s["w"], s["d"]; mesh = f"{n}_{w}x{d}"; name, homes, *club = NAMES[n]; base = dict(id=mesh, mesh=mesh, w=w, d=d, name=name, floors=s["floors"], homes=homes, club=bool(club), corner={"r": "right", "l": "left"}.get(s.get("corner"), "")); out.append(dict(base, mounts=places(mesh)))
        if "corner" in s: continue
        for deep, times in ([(3, 1), (4, 2), (5, 1)] if d == 2 else [(4, 1), (5, 1)]):
            size = (w, deep - d); fits = [y for y, q in K.Y.items() if (q["w"], q["d"]) == size]; random.Random(str(size)).shuffle(fits)
            for t in range(times):
                k = turn[size] = turn.get(size, -1) + 1; y = fits[k % len(fits)]; kind = K.Y[y]["kind"]
                more.append(dict(base, id=f"{n}_{w}x{deep}{'b' * t}", d=deep, homes=homes + (0 if club else MORE[kind](*size)), yard=f"{y}_{size[0]}x{size[1]}", back=BACK[kind]))
    line = lambda q: "\n " + json.dumps(q, ensure_ascii=False)
    open(f"{ROOT}/Mod/Data/buildings.json", "w", encoding="utf-8").write("[" + ",".join(map(line, out + more)) + "\n]\n")
    open(f"{ROOT}/Mod/Data/yards.json", "w", encoding="utf-8").write("{" + ",".join(f'\n "{y}_{q["w"]}x{q["d"]}": ' + json.dumps(dict(kind=q["kind"], mounts=places(f"{y}_{q['w']}x{q['d']}"))) for y, q in K.Y.items()) + "\n}\n")
    kinds = [K.Y[q["yard"].split("_")[0]]["kind"] for q in more]; print(len(out), "buildings,", len(more), "with a backyard:", {k: kinds.count(k) for k in BACK}, "| unused yards", sorted({f"{y}_{q['w']}x{q['d']}" for y, q in K.Y.items()} - {q["yard"] for q in more}))


if __name__ == "__main__": main()
