"""Geometry check of every building and LOD: python check.py"""
import build_kit as K
bad = 0
for n, p in [*K.P.items(), *K.Y.items(), *K.G.items(), *K.X.items()]:
    t = []; W, D = p["w"] * 8, p["d"] * 8; ll, lr = p.get("lean", (0, 0))
    for l in range(3):
        m = (K.building if n in K.P else K.backyard if n in K.Y else K.NEON.get(n[:-1], K.neon) if n in K.X else K.gap)(n, l); t.append(m.tris); bad += sum(not (-1e-6 <= u <= 1.000001 and -1e-6 <= v <= 1.000001) for u, v in m.uv); assert len(m.uv) == sum(map(len, m.f))
        for f in m.f:
            a, b, c = [m.v[i] for i in f[:3]]; u = [b[i] - a[i] for i in range(3)]; v = [c[i] - a[i] for i in range(3)]; x = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
            if sum(q * q for q in x) < 1e-10: bad += 1; print("degenerate", n, l)
        back = max(v[1] for v in m.v) - D / 2; front = -min(v[1] for v in m.v) - D / 2
        if back > (.75 if n in K.P else .35): bad += 1; print("behind the lot", n, l, round(back, 2))
        if front > 1.6 and not p.get("unique"): bad += 1; print("over the street", n, l, round(front, 2))
    if n in K.Y: print(n, p["w"], p["d"], p["kind"], t, "front", round(front, 2), "back", round(back, 2))
    if not (t[0] >= t[1] >= t[2] if n in K.X else t[0] > t[1] > t[2]): bad += 1; print("LOD order", n, t)
print("geometry problems", bad, "| close-up triangles", min(K.building(n, 0).tris for n in K.P), "to", max(K.building(n, 0).tris for n in K.P))
