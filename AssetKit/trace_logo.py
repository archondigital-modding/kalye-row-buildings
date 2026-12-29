"""The Discovery lettering, from Jon's 3D model to light letters for the game: python trace_logo.py MODEL.glb -> neon/logotype.json
The model has some 400 000 triangles. Seen from the front it is photographed as a silhouette, the outlines are traced and simplified; build_kit.py makes solids of them again.
Groups: disco, very (the name, split for its two shades), l0 to l12 (the letters of the line under it, one by one: a light runs through them). Per group and level of detail: shapes, each an outline and its holes, in units of the whole width."""
import bpy, json, math, os, sys
import numpy as np, cv2
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); W = 8000
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=sys.argv[-1]); o = [x for x in bpy.data.objects if x.type == "MESH"]; sc = bpy.context.scene
b = [x.matrix_world @ Vector(v) for x in o for v in x.bound_box]; lo = Vector([min(p[i] for p in b) for i in range(3)]); hi = Vector([max(p[i] for p in b) for i in range(3)]); mid = (lo + hi) / 2; size = hi - lo
c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(c); sc.camera = c; c.data.type = "ORTHO"; c.data.ortho_scale = size.x * 1.04; c.location = mid + Vector((0, -10, 0)); c.rotation_euler = (math.pi / 2, 0, 0)
sc.render.engine = "BLENDER_WORKBENCH"; sc.display.shading.light = "FLAT"; sc.display.shading.color_type = "SINGLE"; sc.display.shading.single_color = (1, 1, 1); sc.render.film_transparent = True; sc.display.render_aa = "OFF"
sc.render.resolution_x = W; sc.render.resolution_y = H = int(W * size.z / size.x * 1.15) // 2 * 2; sc.render.image_settings.color_mode = "RGBA"; sc.render.filepath = "/tmp/logo_mask.png"; bpy.ops.render.render(write_still=True)
mask = (cv2.imread("/tmp/logo_mask.png", cv2.IMREAD_UNCHANGED)[..., 3] > 127).astype(np.uint8) * 255; mask = cv2.medianBlur(mask, 9)
cs, hier = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); hier = hier[0]; outer = [i for i in range(len(cs)) if hier[i][3] < 0 and cv2.contourArea(cs[i]) > 400]
box = {i: cv2.boundingRect(cs[i]) for i in outer}; ys = sorted(box[i][1] + box[i][3] / 2 for i in outer); cut = max(zip(ys, ys[1:]), key=lambda q: q[1] - q[0]); cut = (cut[0] + cut[1]) / 2   # two lines
top = sorted((i for i in outer if box[i][1] + box[i][3] / 2 < cut), key=lambda i: box[i][0]); low = sorted((i for i in outer if i not in top), key=lambda i: box[i][0]); assert len(top) == 9, len(top)
gaps = sorted(range(len(low) - 1), key=lambda k: box[low[k + 1]][0] - box[low[k]][0] - box[low[k]][2])[-3:]; words = []; start = 0
for k in sorted(gaps): words.append(low[start:k + 1]); start = k + 1
words.append(low[start:]); print("letters per word", [len(w) for w in words]); groups = dict(disco=top[:5], very=top[5:], **{f"l{i}": [w] for i, w in enumerate(low)})
x0 = min(box[i][0] for i in outer); x1 = max(box[i][0] + box[i][2] for i in outer); base = max(box[i][1] + box[i][3] for i in top); wide = x1 - x0
def line(i, eps): p = cv2.approxPolyDP(cs[i], eps, True)[:, 0, :]; return [[round((x - x0) / wide, 5), round((base - y) / wide, 5)] for x, y in p.tolist()]
out = {}
for g, ids in groups.items():
    out[g] = [[[[line(i, eps)] + [line(j, eps) for j in range(len(cs)) if hier[j][3] == i and cv2.contourArea(cs[j]) > 150] for i in ids]][0] for eps in (2.2, 6.)]
    print(g, [sum(len(l) for s in lod for l in s) for lod in out[g]], "points")
json.dump(out, open(f"{HERE}/neon/logotype.json", "w")); cv2.imwrite("/tmp/logo_small.png", cv2.resize(mask, (1600, H * 1600 // W)))
