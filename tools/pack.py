"""Puts the mod together the way players get it: python pack.py BUILD IMPORTED OUT
BUILD: Mod/bin/Release. IMPORTED: the game's ImportedData folder with the folders of Assets/ imported. OUT: a new folder, best called Kalye.
Only what belongs to a folder of Assets/ is taken, so leftovers of older imports stay out."""
import os, re, shutil, sys

build, imported, out = sys.argv[1:4]
if os.path.exists(out): sys.exit(f"{out} is there already: give a new folder")
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
wanted = sorted(d for d in os.listdir(os.path.join(root, "Assets")) if os.path.isdir(os.path.join(root, "Assets", d)))
models = [d for d in wanted if any(f.lower().endswith(".fbx") for f in os.listdir(os.path.join(root, "Assets", d)))]
meshes = [f[:-4] for m in models for f in os.listdir(os.path.join(root, "Assets", m)) if f.lower().endswith(".fbx")]   # decals have one, buildings three
os.makedirs(out)
for f in ("Kalye.dll", "Kalye.svg", "Discovery.png", "Fernandos.png", "ClubNouveau.png"): shutil.copyfile(os.path.join(build, f), os.path.join(out, f))
shutil.copyfile(os.path.join(root, "LICENSE.md"), os.path.join(out, "LICENSE.md")); shutil.copyfile(os.path.join(root, "Mod", "LICENSE"), os.path.join(out, "LICENSE-GPL-3.0.txt"))


def owner(f):
    """The folder of Assets/ a file of the game belongs to: 'KLYHotel01_2x2_LOD1 Mesh_<id>.Prefab' -> KLYHotel01_2x2."""
    name = re.sub(r"(_[0-9a-f]{32})?\.[A-Za-z]+(\.cid)?$", "", f)
    hits = [d for d in wanted if name == d or name.startswith(d + "_") or name.startswith(d + " ")]
    return max(hits, key=len) if hits else None


n, seen, left = {}, {}, []
for folder, _, files in os.walk(imported):
    for f in files:
        if not f.startswith("KLY"): continue
        d = owner(f)
        made = re.match(r"(.+) Mesh_[0-9a-f]{32}\.Prefab(\.cid)?$", f)   # a mesh of the game without its model here is a leftover
        if d is None or made and made.group(1) not in meshes: left.append(f); continue
        if f in seen: sys.exit(f"twice in {imported}: {f}")
        seen[f] = d; to = os.path.join(out, "Models", d); os.makedirs(to, exist_ok=True)
        shutil.copyfile(os.path.join(folder, f), os.path.join(to, f))
        if not f.endswith(".cid"): kind = f.rsplit(".", 1)[1]; n[kind] = n.get(kind, 0) + 1
lone = [f for f in seen if not f.endswith(".cid") and f + ".cid" not in seen]
if lone: sys.exit("without their .cid: " + ", ".join(lone[:5]))
twice = {}
for f in seen:
    if not f.endswith(".cid"): twice.setdefault(re.sub(r"_[0-9a-f]{32}\.", ".", f), []).append(f)
double = [k for k, v in twice.items() if len(v) > 1]
if double: sys.exit("imported more than once, with different ids: " + ", ".join(double[:5]))
missing = [x for x in meshes if not any(f.startswith(x + " Mesh_") and f.endswith(".Prefab") for f in seen)]
if missing: sys.exit("not imported: " + ", ".join(sorted(missing)[:8]))
size = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(out) for f in fs) / 1e6
print(f"{len(meshes)} meshes of {len(models)} models in {len(wanted)} folders; {n}; {size:.0f} MB")
if left: print(f"left out, not in Assets/: {len(left)} files, such as {sorted(left)[:3]}")
