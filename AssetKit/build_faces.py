"""Photo -> stencil: three flat spray tones, the bare wall is the lightest. A picture that is black and white already stays one tone ("ink").
usage: build_faces.py name photo x0 y0 x1 y1 [t1 t2 t3 | ink]"""
import cv2, numpy as np, json, sys, os
from shapely.geometry import Polygon
from shapely import constrained_delaunay_triangles
HERE = os.path.dirname(os.path.abspath(__file__))
def stencil(path, box, q):
    im = cv2.imread(path)[box[1]:box[3], box[0]:box[2]]; k = 700 / im.shape[0]; im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); h, w = im.shape[:2]
    if q == "ink": return pack([cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (0, 0), 1) < 128], w, h)
    mask = np.zeros((h, w), np.uint8); cv2.grabCut(im, mask, (int(w * .03), int(h * .02), int(w * .94), int(h * .97)), np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_RECT)
    fg = ((mask == 1) | (mask == 3)).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(fg); fg = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
    g = cv2.createCLAHE(2.0, (4, 4)).apply(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)); g = cv2.bilateralFilter(g, 9, 45, 9); g = cv2.medianBlur(g, 9); g = cv2.GaussianBlur(g, (0, 0), 1.6)
    return pack([(g < c) & (fg > 0) for c in np.percentile(g[fg > 0], q)], w, h)
def pack(tones, w, h):
    out = []
    for lod, (tol, least) in enumerate(((1.6, 95), (6., 900))):
        out.append([])
        for a in tones:
            cs, hi = cv2.findContours(a.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); ts = []
            for i, c0 in enumerate(cs):
                if hi[0][i][3] >= 0 or cv2.contourArea(c0) < least: continue
                p = Polygon(c0[:, 0], [cs[j][:, 0] for j in range(len(cs)) if hi[0][j][3] == i and cv2.contourArea(cs[j]) > least]).buffer(0).simplify(tol).buffer(0)
                for g in [p] if p.geom_type == "Polygon" else p.geoms:
                    if g.area < least * .7: continue
                    for t in constrained_delaunay_triangles(g).geoms:
                        c = list(t.exterior.coords)[:3]
                        if (c[1][0] - c[0][0]) * (c[2][1] - c[0][1]) - (c[2][0] - c[0][0]) * (c[1][1] - c[0][1]) > 0: c = c[::-1]      # y points down here: turn it counter-clockwise for a wall seen from outside
                        ts.append([round(v, 3) for x, y in c for v in (x / h, 1 - y / h)])
            out[-1].append(ts)
        out[-1].reverse()
    return {"w": round(w / h, 3), "lods": out}          # lightest tone first, each darker one goes on top
if __name__ == "__main__":
    a = sys.argv; f = os.path.join(HERE, "faces.json"); d = json.load(open(f)) if os.path.exists(f) else {}
    d[a[1]] = stencil(a[2], list(map(int, a[3:7])), "ink" if a[7:] == ["ink"] else list(map(float, a[7:])) or [26, 46, 66]); json.dump(d, open(f, "w"), separators=(",", ":")); print(a[1], [[len(t) for t in l] for l in d[a[1]]["lods"]])
