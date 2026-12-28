"""Pictures for the game's own billboard frames, in front of its advertisers. usage: build_boards.py ../Assets (from this folder; also writes ../Mod/Data/boards.json)
Any other picture goes in the same way: a line in BOARDS. It is cut to the frame, 2.133 to 1. Both sizes share it."""
import sys, os, json, numpy as np, bpy
from PIL import Image
import build_kit as K
HERE = os.path.dirname(os.path.abspath(__file__))
# half the width, from height to height, from the board to its face; metres, measured on the game's models. Then the frame, and how Find It lists it.
SIZE = {"large": (4.6127, 1.0560, 5.3810, .32, .386, "BillboardLarge01", "rooftop"), "huge": (6.5399, 1.4800, 7.6119, 1.724, 1.814, "BillboardHuge02", "rooftop, huge"), "tall": (6.5399, 3.4800, 9.6119, 1.724, 1.814, "BillboardHuge01", "rooftop, huge, with catwalk"),
        "wall": (4.1930, -1.9460, 1.9860, .12, .18, "BillboardWallLarge02", "on a wall"), "wallhuge": (6.2780, -2.5050, 3.3820, .269, .355, "BillboardWallHuge01", "on a wall, huge"), "wallsmall": (1.9510, -.8760, .8760, .06, .103, "BillboardWallMedium01", "on a wall, small")}
# picture, how much of what is cut goes off the top, name. The brands' own ones are 2048 x 960 (brands/draw_billboards.py) and lose nothing.
BOARDS = {"truth": ("brands/malabanan/truth.png", .5, "Malabanan, The truth goes in"), "bridge": ("brands/malabanan/bridge.png", .3, "Malabanan, The bridge")} | {k: (f"brands/billboards/{k}.png", .5, n) for k, n in dict(ratsilog="Ratsilog", meowsilog="Meowsilog", manok="Bida Manok", mart="24 Oras Mart",
         pautang="Pautangna and Pautangnanaman", sisig="Planet Sisig", laba="LabadabaDoo", shoge="Hotel Shoge", balikan="Balikan Travel", pasado="Basta Pasado Training Center", boyet="Boyet's Sound", kahapon="Gran Hotel Kahapon", gising="Gising Pa Security").items()}


def main(out):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.unit_settings.scale_length = .01; made = []; plain = "KLYBoardTruth"   # the first one lends all the others its flat maps
    for art, (file, up, title) in BOARDS.items():
        im = Image.open(f"{HERE}/{file}").convert("RGB"); h = round(im.width * 4.325 / 9.2254); t = round((im.height - h) * up); im = im.crop((0, t, im.width, t + h)).resize((2048, 1024), Image.LANCZOS); first = f"KLYBoard{art.title()}"   # no underscores: the importer reads them as codes
        for size, (x, z0, z1, a, b, frame, how) in SIZE.items():
            name = first + ("" if size == "large" else size.title()); d = f"{out}/{name}"; os.makedirs(d, exist_ok=True); m = K.Mesh(); x += .008; z0 -= .008; z1 += .008; f, r = -b - .012, -a + .02; e = .002
            m.quad((-x, f, z0), (x, f, z0), (x, f, z1), (-x, f, z1), [(0, 0), (1, 0), (1, 1), (0, 1)])   # the face, and the picture runs on around the edges, over the game's own
            m.quad((-x, r, z0), (-x, f, z0), (-x, f, z1), (-x, r, z1), [(0, 0), (e, 0), (e, 1), (0, 1)]); m.quad((x, f, z0), (x, r, z0), (x, r, z1), (x, f, z1), [(1 - e, 0), (1, 0), (1, 1), (1 - e, 1)])
            m.quad((-x, f, z1), (x, f, z1), (x, r, z1), (-x, r, z1), [(0, 1 - e), (1, 1 - e), (1, 1), (0, 1)]); m.quad((-x, r, z0), (x, r, z0), (x, f, z0), (-x, f, z0), [(0, 0), (1, 0), (1, e), (0, e)])
            if name == first: im.save(f"{d}/{name}_BaseColor.png")
            if name == plain: mask = np.zeros((64, 128, 4), np.uint8); mask[..., 3] = 90; Image.fromarray(mask).resize((2048, 1024)).save(f"{d}/{name}_MaskMap.png", optimize=True); flat = np.zeros((1024, 2048, 3), np.uint8) + np.array((128, 128, 255), np.uint8); Image.fromarray(flat).save(f"{d}/{name}_Normal.png", optimize=True)
            share = {f"*{{Model}}/_{k}Map": f"../{w}/{w}_{f}.png" for k, f, w in (("BaseColor", "BaseColor", first), ("Normal", "Normal", plain), ("Mask", "MaskMap", plain)) if w != name}
            if share: json.dump({"sharedAssets": share}, open(f"{d}/settings.json", "w"), indent=2)
            o = K.to_object(m, name); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
            bpy.ops.export_scene.fbx(filepath=f"{d}/{name}.fbx", use_selection=True, axis_forward="-Z", axis_up="Y", bake_space_transform=True, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", object_types={"MESH"}, use_triangles=True, mesh_smooth_type="FACE", use_tspace=False, bake_anim=False, path_mode="STRIP"); bpy.data.objects.remove(o)
            made.append(dict(mesh=name, kind=f"billboard_{size}_{art}", chance=100 if art in ("truth", "bridge") else 60, frame=frame, name=f"Kalye Billboard: {title} ({how})", **({"wall": True} if size.startswith("wall") else {})))
    made += [dict(mesh=f"KLYBoardAny{size.title()}", kind=f"billboard_{size}_any", any=True, frame=q[5], name=f"Kalye Billboard: any of our brands ({q[6]})", **({"wall": True} if size.startswith("wall") else {})) for size, q in SIZE.items()]
    json.dump(made, open(f"{HERE}/../Mod/Data/boards.json", "w"), indent=1); print(len(made), "boards, the stand-ins for any brand among them")


if __name__ == "__main__": main(os.path.abspath(sys.argv[1]))
