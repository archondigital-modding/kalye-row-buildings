"""The signs of Malabanan Strategic Communications (malabananstrat.com), cut from its two billboards: python draw_malabanan.py
malabanan/truth.png and bridge.png (4096 x 2048, Jon's artwork) -> signs/board_malabanan.png (5.6 x 1 m), signs/ten_malabanan.png (1.5 x 0.5 m)."""
import os
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); MINT, BROWN = (166, 247, 192), (42, 15, 7); Q = 4096 / 2576   # the boxes below were measured on a view 2576 wide


def cut(im, box): return im.crop([round(v * Q) for v in box])
def shape(im, box, ink, paper):
    """What is printed there in one flat colour on another, as a mask."""
    a = np.asarray(cut(im, box).convert("RGB"), np.float32); d = np.array(ink, np.float32) - paper; return Image.fromarray((((a - paper) @ d) / (d @ d) * 255).clip(0, 255).astype(np.uint8))
def put(on, mask, x, y, w, colour): m = mask.resize((round(w), round(w * mask.height / mask.width)), Image.LANCZOS); on.paste(colour, (round(x), round(y)), m); return m.height


def main():
    truth, bridge = (Image.open(f"{HERE}/malabanan/{n}.png").convert("RGB") for n in ("truth", "bridge"))
    logo = shape(truth, (146, 900, 1282, 1180), BROWN, MINT); site = shape(truth, (1462, 1092, 2470, 1180), MINT, BROWN)
    # the long board: the logo on mint, the site on pink, the spokesman at the end
    W, H = 3190, 572; b = Image.new("RGB", (W, H), MINT); x = 1800; pink = bridge.crop((2440, 470, 4096, 470 + round(1656 * H / (W - x))))
    b.paste(pink.resize((W - x, H), Image.LANCZOS), (x, 0))
    put(b, logo, 70, 72, 1660, BROWN); d = ImageDraw.Draw(b)
    d.rounded_rectangle((x + 40, 388, W + 60, 540), 40, BROWN); put(b, site, x + 80, 404, W - x - 130, MINT); b.save(f"{HERE}/signs/board_malabanan.png")
    # the plate by an office window
    W, H = 1320, 440; p = Image.new("RGB", (W, H), MINT); put(p, logo, 70, 24, 1180, BROWN); d = ImageDraw.Draw(p); d.rectangle((0, 326, W, H), (224, 48, 104)); put(p, site, 210, 342, 900, (255, 250, 244)); p.save(f"{HERE}/signs/ten_malabanan.png")


if __name__ == "__main__": main()
