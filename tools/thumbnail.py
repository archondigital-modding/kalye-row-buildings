"""The picture for the Paradox Mods page, in the style of Eskinita, Biyahe and Karatula: python thumbnail.py PICTURE LEFT TOP SIDE [OUT]
PICTURE: a picture from the game. LEFT, TOP, SIDE: the square of it to use, in its pixels."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); S = 2; N = 1024 * S
F = lambda px: ImageFont.truetype(os.environ.get("DEJAVU", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"), px * S)
picture, left, top, side = sys.argv[1], *map(int, sys.argv[2:5]); out = sys.argv[5] if len(sys.argv) > 5 else f"{H}/../Mod/Properties/Thumbnail.jpg"
im = Image.open(picture).convert("RGB").crop((left, top, left + side, top + side)).resize((N, N), Image.LANCZOS)
# the lockup the other mods have: dark foot, name, BETA, one line
fade = Image.new("L", (1, 1024)); fade.putdata([0 if y < 690 else min(248, int(248 * ((y - 690) / 150) ** .85)) for y in range(1024)]); im.paste((16, 14, 15), (0, 0), fade.resize((N, N)))
d = ImageDraw.Draw(im); cream = (255, 246, 226)
d.text((62 * S, 919 * S), "KALYE", font=F(127), fill=cream, anchor="ls")
d.rounded_rectangle((60 * S, 940 * S, 222 * S, 995 * S), 9 * S, fill=(217, 62, 42)); d.text((141 * S, 967 * S), "BETA", font=F(35), fill=cream, anchor="mm")
d.text((245 * S, 967 * S), "Manila row buildings and night spots", font=F(33), fill=(240, 230, 208), anchor="lm")
im.resize((1024, 1024), Image.LANCZOS).save(out, quality=92)
