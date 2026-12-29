"""A sign in layers (letters on a plate on a wider plate), from Jon's 3D model to light solids for the game: python trace_sign.py MODEL.glb NAME -> neon/NAME.json
Photographed from the front twice: as a silhouette, and with how far each point stands out as its brightness. The levels are told apart by that; each is traced and simplified.
Per level, back to front, and per level of detail: shapes, each an outline and its holes, in units of the whole width; "out": how far each level stands out, in the same units."""
import bpy, json, math, os, sys
import numpy as np, cv2
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); W = 6000; LEVELS = 3
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=sys.argv[-2]); o = [x for x in bpy.data.objects if x.type == "MESH"]; sc = bpy.context.scene
b = [x.matrix_world @ Vector(v) for x in o for v in x.bound_box]; lo = Vector([min(p[i] for p in b) for i in range(3)]); hi = Vector([max(p[i] for p in b) for i in range(3)]); mid = (lo + hi) / 2; size = hi - lo
mat = bpy.data.materials.new("depth"); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear(); g = nt.nodes.new("ShaderNodeNewGeometry"); s = nt.nodes.new("ShaderNodeSeparateXYZ"); mr = nt.nodes.new("ShaderNodeMapRange"); e = nt.nodes.new("ShaderNodeEmission"); out = nt.nodes.new("ShaderNodeOutputMaterial")
mr.inputs["From Min"].default_value = hi.y; mr.inputs["From Max"].default_value = lo.y; mr.inputs["To Min"].default_value = .1; mr.inputs["To Max"].default_value = 1.   # the front is at -y
nt.links.new(g.outputs["Position"], s.inputs[0]); nt.links.new(s.outputs["Y"], mr.inputs["Value"]); nt.links.new(mr.outputs[0], e.inputs["Color"]); nt.links.new(e.outputs[0], out.inputs[0])
for x in o: x.data.materials.clear(); x.data.materials.append(mat)
c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(c); sc.camera = c; c.data.type = "ORTHO"; c.data.ortho_scale = size.x * 1.04; c.location = mid + Vector((0, -10, 0)); c.rotation_euler = (math.pi / 2, 0, 0)
sc.render.engine = "CYCLES"; sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.cycles.pixel_filter_type = "BOX"; sc.render.film_transparent = True; sc.view_settings.view_transform = "Raw"
sc.render.resolution_x = W; sc.render.resolution_y = H = int(W * size.z / size.x * 1.15) // 2 * 2; sc.render.image_settings.color_mode = "RGBA"; sc.render.image_settings.color_depth = "16"; sc.render.filepath = "/tmp/sign_depth.png"; bpy.ops.render.render(write_still=True)
im = cv2.imread("/tmp/sign_depth.png", cv2.IMREAD_UNCHANGED); on = im[..., 3] > 32000; d = im[..., 0].astype(np.float32) / 65535; d = cv2.medianBlur(d, 5); v = d[on]
cen = np.quantile(v, [.08, .5, .97]).astype(np.float32)   # three levels: k-means in one dimension
for _ in range(30): lab = np.abs(v[:, None] - cen[None]).argmin(1); cen = np.array([v[lab == k].mean() if (lab == k).any() else cen[k] for k in range(LEVELS)], np.float32)
cen.sort(); cuts = [(cen[k] + cen[k + 1]) / 2 for k in range(LEVELS - 1)]; print("levels", cen, "share", [float((lab == k).mean().round(3)) for k in range(LEVELS)])
masks = [on] + [on & (d > q) for q in cuts]; xs = np.where(on.any(0))[0]; ys = np.where(on.any(1))[0]; x0, x1, base = xs[0], xs[-1], ys[-1]; wide = x1 - x0; res = dict(out=[round(float((q - .1) / .9 * size.y / size.x), 4) for q in cen], levels=[])
for k, mk in enumerate(masks):
    mk = cv2.medianBlur(mk.astype(np.uint8) * 255, 9); cs, hier = cv2.findContours(mk, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); hier = hier[0]; lods = []
    for eps in (2.0, 6.0):
        line = lambda i: [[round((x - x0) / wide, 5), round((base - y) / wide, 5)] for x, y in cv2.approxPolyDP(cs[i], eps, True)[:, 0, :].tolist()]
        lods.append([[line(i)] + [line(j) for j in range(len(cs)) if hier[j][3] == i and cv2.contourArea(cs[j]) > 120] for i in range(len(cs)) if hier[i][3] < 0 and cv2.contourArea(cs[i]) > 300])
    res["levels"].append(lods); print("level", k, [(len(l), sum(len(r) for s in l for r in s)) for l in lods], "shapes, points")
res["high"] = round(float((ys[-1] - ys[0]) / wide), 4); json.dump(res, open(f"{HERE}/neon/{sys.argv[-1]}.json", "w")); cv2.imwrite("/tmp/sign_levels.png", cv2.resize(np.stack([m.astype(np.uint8) * 255 for m in masks], -1), (1500, H * 1500 // W)))
