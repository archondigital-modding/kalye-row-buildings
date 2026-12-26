"""The graffiti as decals to put anywhere: a flat box, a picture with an alpha channel and the game's DefaultDecal material. usage: build_decals.py ../Assets (from this folder; also writes ../Mod/Data/decals.json)"""
import sys, os, json, random, numpy as np, cv2, bpy
import build_kit as K
from build_atlas import SPRAY as CANS
HERE = os.path.dirname(os.path.abspath(__file__)); TALL, DEEP = 2.5, 1.0
FACE = [("post", 0, "Post Malone, red"), ("post", 1, "Post Malone, blue"), ("beard", 0, "Bearded man, blue"), ("beard", 1, "Bearded man, grey"), ("che", 0, "Che, black"), ("che", 2, "Che, red"), ("che", 3, "Che, navy")]
NAME = [("JON BON JOVI", 8, "JON BON JOVI, black"), ("JON BON JOVI", 9, "JON BON JOVI, red"), ("bon jovi", 8, "bon jovi, black"), ("bon jovi", 5, "bon jovi, navy"), ("Bon Jovi", 9, "Bon Jovi, red"), ("jon bon jovi", 4, "jon bon jovi, blue")]


def picture(layers, w, h, tw, th):
    """layers: (polygons in metres, colour); drawn four times too large, then the colour runs on under the edge so that no pale rim shows from afar."""
    q = 4; rgb = np.zeros((th * q, tw * q, 3), np.uint8); a = np.zeros((th * q, tw * q), np.uint8)
    for polys, c in layers:
        for p in polys: p = np.array([(x / w * tw * q, (1 - z / h) * th * q) for x, z in p], np.int32); cv2.fillPoly(rgb, [p], c); cv2.fillPoly(a, [p], 255)
    _, lab = cv2.distanceTransformWithLabels((a == 0).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); at = np.zeros((lab.max() + 1, 3), np.uint8); at[lab[a > 0]] = rgb[a > 0]; rgb = at[lab]
    rgb = cv2.resize(rgb, (tw, th), interpolation=cv2.INTER_AREA); a = cv2.GaussianBlur(cv2.resize(a, (tw, th), interpolation=cv2.INTER_AREA), (0, 0), .7).astype(np.float32)
    n = cv2.resize(np.random.default_rng(7).random((th // 6, tw // 6), np.float32), (tw, th), interpolation=cv2.INTER_CUBIC); a *= .9 + .1 * np.clip(n, 0, 1)      # the paint is a little thin here and there
    return np.dstack([rgb[..., ::-1], a.clip(0, 255).astype(np.uint8)])


def box(name, w, h, out):
    """Lies on the ground and shines down, as the game's own do; the picture is its upper side."""
    x, y, z = w / 2, h / 2, DEEP / 2; m = K.Mesh(); uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    for a, b, c, d in (((-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)), ((-x, y, -z), (x, y, -z), (x, -y, -z), (-x, -y, -z)), ((-x, -y, -z), (x, -y, -z), (x, -y, z), (-x, -y, z)), ((x, -y, -z), (x, y, -z), (x, y, z), (x, -y, z)), ((x, y, -z), (-x, y, -z), (-x, y, z), (x, y, z)), ((-x, y, -z), (-x, -y, -z), (-x, -y, z), (-x, y, z))): m.quad(a, b, c, d, uv)
    o = K.to_object(m, name); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=f"{out}/{name}.fbx", use_selection=True, axis_forward="-Z", axis_up="Y", bake_space_transform=True, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", object_types={"MESH"}, use_triangles=True, mesh_smooth_type="FACE", use_tspace=False, bake_anim=False, path_mode="STRIP"); bpy.data.objects.remove(o)


def main(out):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.unit_settings.scale_length = .01; made = []; jobs = []
    for who, k, title in FACE:
        f = K.FACES[who]; e = .06; jobs.append((title, [([[(t[i] * TALL + e, t[i + 1] * TALL + e) for i in (0, 2, 4)] for t in ts], CANS[c]) for ts, c in zip(f["lods"][0], K.SPRAY[who][k])], f["w"] * TALL + 2 * e, TALL + 2 * e, 1024, 1024))
    for n, (text, can, title) in enumerate(NAME):
        K.WHO["one"] = ([text], [1]); m = K.Mesh(); K.scribble(m, K.Side((0, 0), (9, 0)), 0, 0, 4.4, 1.3, 0, 0, random.Random(f"decal{n}"), "one"); v = np.array(m.v); x0, z0, x1, z1 = v[:, 0].min() - .06, v[:, 2].min() - .06, v[:, 0].max() + .06, v[:, 2].max() + .06
        jobs.append((title, [([[(m.v[i][0] - x0, m.v[i][2] - z0) for i in q] for q in m.f], CANS[can])], x1 - x0, z1 - z0, 1024, 512))
    sheet = []
    for n, (title, layers, w, h, tw, th) in enumerate(jobs):
        name = f"KLYGraffiti{n + 1:02d}"; d = f"{out}/{name}"; os.makedirs(d, exist_ok=True); im = picture(layers, w, h, tw, th); cv2.imwrite(f"{d}/{name}_BaseColor.png", im)
        mask = np.zeros((th, tw, 4), np.uint8); mask[..., 0] = 255; mask[..., 1] = 255; mask[..., 3] = 40; cv2.imwrite(f"{d}/{name}_MaskMap.png", mask); flat = np.zeros((th, tw, 3), np.uint8); flat[:] = (255, 128, 128); cv2.imwrite(f"{d}/{name}_Normal.png", flat)
        json.dump({"Surface": {"materialTemplate": "DefaultDecal", "floatProperties": {"_Metallic": 0., "_Smoothness": .15, "_NormalOpacity": 0., "_MetallicOpacity": 0., "colossal_DecalLayerMask": 7.}}}, open(f"{d}/settings.json", "w"), indent=2)
        box(name, w, h, d); made.append(dict(mesh=name, name="Kalye Graffiti: " + title)); a = im[..., 3:] / 255; k = 300 / h; t = (np.array((204, 206, 196)) * (1 - a) + im[..., :3] * a).astype(np.uint8); s = cv2.resize(t, (int(w * 110), int(h * 110)), interpolation=cv2.INTER_AREA); c = np.full((300, 500, 3), (204, 206, 196), np.uint8); s = s[:300, :500]; c[:s.shape[0], :s.shape[1]] = s; sheet.append(c)
    json.dump(made, open(f"{HERE}/../Mod/Data/decals.json", "w"), indent=1); sheet += [np.full_like(sheet[0], 200)] * (-len(sheet) % 5); cv2.imwrite(f"{HERE}/../docs/decals.jpg", np.vstack([np.hstack(sheet[i:i + 5]) for i in range(0, len(sheet), 5)])); print(len(made), "decals")


if __name__ == "__main__": main(os.path.abspath(sys.argv[1]))
