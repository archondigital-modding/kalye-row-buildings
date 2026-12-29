"""Preview: python render.py OUT.jpg street|back|sheet"""
import bpy, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import build_kit as K
out, view = sys.argv[1], sys.argv[2]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
mat = bpy.data.materials.new("KLYAtlas"); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes["Principled BSDF"]; t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{K.HERE}/atlas/KLYAtlas_BaseColor.png"); nt.links.new(t.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .8; mat.use_backface_culling = True
NIGHT = int(os.environ.get("NIGHT", 0))   # 1: only what glows, 2: with stand-ins for the game's own lights
if NIGHT:   # as in the game, glowing textures do not light anything around them: seen by the camera only
    e = nt.nodes.new("ShaderNodeTexImage"); e.image = bpy.data.images.load(f"{K.HERE}/atlas/KLYAtlas_Emissive.png"); lp = nt.nodes.new("ShaderNodeLightPath"); nt.links.new(e.outputs[0], b.inputs["Emission Color"]); mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 1.15; nt.links.new(lp.outputs["Is Camera Ray"], mu.inputs[0]); nt.links.new(mu.outputs[0], b.inputs["Emission Strength"])
g = nt.nodes.new("ShaderNodeNewGeometry"); mix = nt.nodes.new("ShaderNodeMixShader"); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); nt.links.new(g.outputs["Backfacing"], mix.inputs[0]); nt.links.new(b.outputs[0], mix.inputs[1]); nt.links.new(tr.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], nt.nodes["Material Output"].inputs[0])
neon = mat.copy(); neon.name = "KLYNeon"
for q in neon.node_tree.nodes:
    if q.type == "TEX_IMAGE": q.image = bpy.data.images.load(f"{K.HERE}/neon/KLYNeon_{'Emissive' if 'Emissive' in q.image.name else 'BaseColor'}.png")
    if q.type == "MATH" and q.operation == "MULTIPLY": q.inputs[1].default_value = 1.7
dark = neon.copy(); dark.name = "KLYNeonOff"   # the rows of the screen that wait for their turn: SCREEN=A or B is the one that burns
for q in dark.node_tree.nodes:
    if q.type == "MATH" and q.operation == "MULTIPLY": q.inputs[1].default_value = 0
prop = bpy.data.materials.new("prop"); prop.use_nodes = True; prop.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.45, .5, .55, 1)
rows = [["KLYHardware01", "KLYTindahan01", "KLYSisig01", "KLYSilog02", "KLYManok01", "KLYDuloR01", None, "KLYDuloL01", "KLYMart01", "KLYKTV01"], ["KLYBodega01", "KLYSilog01", "KLYPautang01", "KLYKanto01", "KLYUkay01", "KLYPaupahan02", "KLYPaupahan01", "KLYVulca01", "KLYTalipapa01"], ["KLYSilog01", "KLYPautang01", "KLYKanto01", "KLYPaupahan02", "KLYUkay01"], ["KLYManok01", "KLYMart01"], ["KLYMasahe01", "KLYDisko02", "KLYDisko01"], ["KLYKTV01", "KLYSilog02", "KLYSisig01", "KLYTindahan01", "KLYBodega01"], ["KLYBodega01", "KLYUkay01", "KLYHardware01"], ["KLYKTV03", "KLYKTV02", "KLYKTV01"]]
row = os.environ["ROW"].split(",") if "ROW" in os.environ else rows[int(view[-1])]; x = 0; W = sum(8 if n is None else K.P[n.split("+")[0]]["w"] * 8 for n in row)   # KLYSilog01+KLYLikod09: with a backyard
def decal(q, off):   # DECALS=folder with pictures of a decal pack: a rough idea of what the mod will put there
    import glob; from mathutils import Matrix
    k = q["kind"][6:]; size = {"tag": [("Graff - 01", 6, 6), ("Graff - 02", 10, 5), ("Graff - 03", 10, 5), ("Graff - 04", 8, 4), ("Graff - 05", 8, 4), ("Graff - 06", 8, 4)], "crack": [("Texture37 - Road Crack", 15, 10), ("Texture78 - Damaged", 15, 15), ("Texture96 - Road Damage", 10, 5), ("Texture38 - Road Crack", 15, 10)], "damp": [("Texture147 - Muddy Stain", 20, 5), ("Texture139 - Road Damage", 20, 10)], "vine": [("Texture169 - Wall Plant", 2, 5), ("Texture171 - Wall Plant", 2, 5)]}[k]
    fit = [c for c in size if c[1] <= q["w"] + .4 and c[2] <= q["h"] + .4]
    if not fit: return
    n, w, h = fit[int(abs(q["x"] * 7 + q["y"] * 13 + q["z"] * 5)) % len(fit)]; t = math.radians(q["turn"]); out_ = (math.sin(t), -math.cos(t)); u = (math.cos(t), math.sin(t)); c = (off[0] + q["x"] + out_[0] * .12, off[1] + q["y"] + out_[1] * .12, q["z"])
    me = bpy.data.meshes.new(n); me.from_pydata([(c[0] + u[0] * a * w / 2, c[1] + u[1] * a * w / 2, c[2] + b2 * h / 2) for a, b2 in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [], [(0, 1, 2, 3)]); l = me.uv_layers.new(); [setattr(l.data[i], "uv", v) for i, v in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
    if n not in bpy.data.materials:
        d = bpy.data.materials.new(n); d.use_nodes = True; i = d.node_tree.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(f"{os.environ['DECALS']}/{n}.png"); d.node_tree.links.new(i.outputs[0], d.node_tree.nodes["Principled BSDF"].inputs["Base Color"]); d.node_tree.links.new(i.outputs[1], d.node_tree.nodes["Principled BSDF"].inputs["Alpha"])
    me.materials.append(bpy.data.materials[n]); sc.collection.objects.link(bpy.data.objects.new(n, me))
def board(kind, at, turn=0):   # a picture on its frame; the frame itself is the game's, here only as an outline
    kit = os.environ.get("KARATULA", f"{K.HERE}/../../karatula/Kit")   # its kit, for the sizes and the pictures; without it no board is drawn
    if not os.path.exists(f"{kit}/build_boards.py"): return
    if kit not in sys.path: sys.path.append(kit)
    import build_boards as BB
    size, art = kind; art = {"any": os.environ.get("ANY", "sisig"), "movie": os.environ.get("MOVIE", "ligaya"), "truth": "malabanantruth", "bridge": "malabananbridge"}.get(art, art); x, z0, z1, a, b = BB.SIZE[{"wallhuge": "WallHuge", "wallsmall": "WallSmall"}.get(size, size.title())][:5]; e = math.radians(turn); put = lambda u, v, w: (at[0] + u * math.cos(e) - v * math.sin(e), at[1] + u * math.sin(e) + v * math.cos(e), at[2] + w); f = next((q for q in (f"{kit}/{d}/pictures/{art}.png" for d in ("ads", "movies")) if os.path.exists(q)), ""); g = os.environ.get("FRAMES"); ob = lambda n, me: sc.collection.objects.link(bpy.data.objects.new(n, me))
    if art not in bpy.data.materials:
        d = bpy.data.materials.new(art); d.use_nodes = True; p = d.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (.9, .75, .2, 1)
        if os.path.exists(f): i = d.node_tree.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(f); d.node_tree.links.new(i.outputs[0], p.inputs["Base Color"])
    me = bpy.data.meshes.new("board"); me.from_pydata([put(u * x, -b - .012, v) for u, v in ((-1, z0), (1, z0), (1, z1), (-1, z1))], [], [(0, 1, 2, 3)]); l = me.uv_layers.new(); [setattr(l.data[i], "uv", v) for i, v in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(bpy.data.materials[art]); ob("board", me)
    if g:
        import numpy as np
        q = np.load(f"{g}/{size}.npz"); me = bpy.data.meshes.new("frame"); me.from_pydata([put(-p[0], -p[2], p[1]) for p in q["v"].tolist()], [], [t[::-1] for t in q["f"].tolist()]); me.materials.append(prop); ob("frame", me)
for n in row:
    n, _, rear = (n or "").partition("+"); n = n or None
    w = 8 if n is None else K.P[n]["w"] * 8
    if n:
        mm = []; o = K.to_object(K.building(n, int(os.environ.get("LOD", 0)), mm), n, 1); o.location = (x + w / 2 - W / 2, K.P[n]["d"] * 4, 0)
        for e in [q[len(n):] for q in K.X if q.startswith(n)]:   # what shines, each part a mesh of its own; OFF=CD: those are dark at the moment
            sheet = K.X[n + e]["sheet"]
            if sheet not in bpy.data.materials:
                own = neon.copy(); own.name = sheet
                for q in own.node_tree.nodes:
                    if q.type == "TEX_IMAGE": q.image = bpy.data.images.load(f"{K.HERE}/neon/{sheet}_{'Emissive' if 'Emissive' in q.image.name else 'BaseColor'}.png")
            z = K.to_object(K.NEON.get(n, K.neon)(n + e, int(os.environ.get("LOD", 0))), n + e, 1); z.location = o.location
            z.data.materials[0] = dark if e in os.environ.get("OFF", "") else bpy.data.materials[sheet]
        if rear:
            ym = []; y = K.to_object(K.backyard(rear, int(os.environ.get("LOD", 0)), ym), rear, 1); dy = K.P[n]["d"] * 4 + K.Y[rear]["d"] * 4; y.location = (x + w / 2 - W / 2, K.P[n]["d"] * 4 + dy, 0); mm += [dict(q, y=q["y"] + dy) for q in ym]
        for q in mm:   # grey stand-ins for the game's own props: previews only, never exported
            c = (x + w / 2 - W / 2 + q["x"], K.P[n]["d"] * 4 + q["y"], q["z"])
            if q["kind"].startswith("decal_"):
                if "DECALS" in os.environ: decal(q, (x + w / 2 - W / 2, K.P[n]["d"] * 4))
                continue
            if q["kind"].startswith("light_"):
                if NIGHT == 2: l = bpy.data.lights.new("l", "POINT"); l.energy = {"light_shop": 150, "light_facade": 130, "light_alley": 55}.get(q["kind"], 260); l.color = {"red": (1, .2, .2), "pink": (1, .3, .6), "amber": (1, .6, .15), "green": (.3, 1, .4), "white": (1, .9, .88), "teal": (.2, 1, .85), "a": (1, .25, .6), "b": (1, .14, .14)}.get(q["kind"].split("_")[-1], (1, .82, .6)); l.shadow_soft_size = .25; o2 = bpy.data.objects.new("l", l); o2.location = c; sc.collection.objects.link(o2)
                continue
            if q["kind"].startswith("billboard_"): board(q["kind"].split("_")[1:], c, q["turn"]); continue
            if q["kind"] == "pot":
                bpy.ops.mesh.primitive_cylinder_add(radius=.17, depth=.3, location=(c[0], c[1], c[2] + .15)); bpy.context.object.data.materials.append(prop); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=.3, location=(c[0], c[1], c[2] + .62)); g_ = bpy.data.materials.get("leaf") or bpy.data.materials.new("leaf"); g_.use_nodes = True; g_.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.03, .1, .025, 1); bpy.context.object.data.materials.append(g_)
                continue
            if q["kind"] == "water_tank": bpy.ops.mesh.primitive_cylinder_add(radius=.65, depth=1.7, location=(c[0], c[1], c[2] + .85))
            else:
                d = {"aircon": (.8, .8, .55), "hvac": (1.8, 1.3, 1.2), "solar": (3.2, 2, .1), "antenna": (.06, .06, 2.4), "fire_escape": (2.6, 1.1, .1), "junk_car": (1.8, 4.2, 1.2), "junk_pile": (2, 2, .8), "dumpster": (1.9, 1.1, 1.3), "trash_bags": (.7, .7, .6)}.get(q["kind"]) or (.1, .1, .1); bpy.ops.mesh.primitive_cube_add(size=1, location=(c[0], c[1] + (.55 if q["kind"] == "fire_escape" else 0), c[2] + d[2] / 2)); bpy.context.object.scale = d
            bpy.context.object.data.materials.append(prop)
    x += w
gm = bpy.data.materials.new("g"); gm.use_nodes = True; gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.13, .13, .13, 1); bpy.ops.mesh.primitive_plane_add(size=600); bpy.context.object.data.materials.append(gm)
alley = view.startswith("alley"); back = view.startswith("back"); sun = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); sun.data.energy = 3.2; sun.data.angle = .02; sun.rotation_euler = (math.radians(48), 0, math.radians(-35 + (180 if back or alley else 0))); sc.collection.objects.link(sun)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.62, .74, .9, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .75
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 30
from mathutils import Vector
alley = view.startswith("alley"); close = view.startswith("close"); pos, at = (Vector((-24, -25, 8)), Vector((-8, 5, 5.2))) if close else (Vector((-W * .12, 16 + W * .75, 26)), Vector((0, 12, 4))) if back else (Vector((-W * .1, -W * .72, 22)), Vector((0, 4, 6)))
pos, at = (Vector((3, -29, 6)), Vector((0, 4, 6.2))) if view == "close3" else (Vector((-6, -38, 7)), Vector((0, 4, 6.4))) if view in ("close4", "close5", "close6", "close7") else (pos, at)
pos, at = (Vector((30, 37, 9)), Vector((6, 13, 5))) if alley else (pos, at)
if "CAM" in os.environ: v = [float(q) for q in os.environ["CAM"].split(",")]; pos, at = Vector(v[:3]), Vector(v[3:])   # CAM=x,y,z,x,y,z: from, to
cam.location = pos; cam.rotation_euler = (at - pos).to_track_quat("-Z", "Y").to_euler()
if NIGHT: sun.data.energy = .06; sun.data.color = (.6, .7, 1); w.node_tree.nodes["Background"].inputs[0].default_value = (.05, .08, .17, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .35
sc.render.engine = "CYCLES"; sc.cycles.samples = 40; sc.cycles.use_denoising = False; sc.cycles.sample_clamp_indirect = 1.5; sc.cycles.samples = int(os.environ.get("SPP", 56)) if NIGHT else int(os.environ.get("SPP", 40)); sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = (1600, 900) if close or alley else (2000, 760); sc.render.image_settings.file_format = "JPEG"; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
