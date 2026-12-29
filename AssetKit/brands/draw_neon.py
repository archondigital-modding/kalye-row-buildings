"""Neon signs of the made-up clubs: python draw_neon.py  ->  signs/neon_*.png (lit). The atlas darkens them by day. Styles only, no real club's name or logo."""
import base64, math, os
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); FAM = {"mr-dafoe": "Mr Dafoe", "limelight": "Limelight", "carter-one": "Carter One", "lilita-one": "Lilita One"}


def tube(shape, colour, w, core="#fff"):
    """A glass tube: wide soft glow, the colour, a white-hot core."""
    g = lambda c, ww, f, o=1: shape.replace("/>", f' fill="none" stroke="{c}" stroke-width="{ww}" stroke-linecap="round" stroke-linejoin="round" {f} opacity="{o}"/>') if shape.endswith("/>") else shape.replace("<text", f'<text fill="none" stroke="{c}" stroke-width="{ww}" stroke-linejoin="round" {f} opacity="{o}"', 1)
    return g(colour, w * 3.2, 'filter="url(#far)"', .55) + g(colour, w * 1.7, 'filter="url(#near)"', .9) + g(colour, w, "") + g(core, w * .34, "", .92)


T = lambda s, font, size, x, y, more="": f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" text-anchor="middle" {more}>{s}</text>'
moon = '<path d="M1205 70 A105 105 0 1 0 1278 252 A86 86 0 1 1 1205 70"/>'
star = lambda x, y, r: f'<path d="M{x} {y - r} L{x + r * .28} {y - r * .28} L{x + r} {y} L{x + r * .28} {y + r * .28} L{x} {y + r} L{x - r * .28} {y + r * .28} L{x - r} {y} L{x - r * .28} {y - r * .28} Z"/>'
# a hairy arm, caught
arm = '<path d="M1086 196 C1056 156 1046 126 1054 100 C1057 86 1074 88 1078 102 L1086 130 L1082 56 C1082 38 1104 38 1106 56 L1110 118 L1118 38 C1120 20 1142 22 1142 40 L1140 120 L1156 52 C1160 36 1180 42 1177 58 L1167 128 L1187 88 C1194 74 1211 82 1206 98 L1180 168 C1175 182 1172 188 1168 198"/>'
fore = '<path d="M1080 256 L1070 326 M1176 256 L1188 326"/>'
hair = '<path d="' + " ".join(f"M{x} {y} l{dx} 14" for x, y, dx in [(1076, 268, -20), (1073, 286, -20), (1070, 304, -20), (1180, 268, 20), (1183, 286, 20), (1186, 304, 20), (1100, 270, -6), (1122, 278, 5), (1146, 270, -5), (1108, 298, 6), (1132, 304, -6), (1156, 296, 6), (1104, 166, -5), (1124, 158, 5), (1146, 166, 5)]) + '"/>'
cuff = '<path d="M1070 214 A58 17 0 1 0 1186 214 A58 17 0 1 0 1070 214 M1070 214 V240 A58 17 0 0 0 1186 240 V214"/>'
chain = '<path d="M1190 226 l24 6 M1220 234 l24 8 M1250 246 l20 10 M1376 262 A50 50 0 1 0 1276 262 A50 50 0 0 0 1340 310"/>'
mug = '<path d="M80 86 V290 Q80 306 98 306 H252 Q270 306 270 290 V86"/>'; handle = '<path d="M270 130 H312 Q340 130 340 158 V222 Q340 250 312 250 H270"/>'; foam = '<path d="M72 88 Q56 50 96 46 Q112 14 150 32 Q186 4 214 34 Q256 26 262 60 Q292 72 276 92 Q250 112 226 92 Q200 118 172 94 Q142 116 116 92 Q92 108 72 88 Z"/>'
clock = '<path d="M233 200 A58 58 0 1 0 117 200 A58 58 0 1 0 233 200"/>'; hands = '<path d="M175 166 V200 L200 216"/>'
SIGNS = {
    "neon_huli": (1400, 330, "#050806", tube(T("Huli ka", "Carter One", 118, 300, 112, 'transform="rotate(-4 300 112)"'), "#ff2fa0", 6) + tube(T("BALBON", "Carter One", 212, 520, 300, 'letter-spacing="4"'), "#35e85a", 8) + tube(arm, "#ff9a5c", 6) + tube(fore, "#ff9a5c", 6) + tube(hair, "#ff9a5c", 4) + tube(cuff, "#8fd0ff", 6) + tube(chain, "#8fd0ff", 6)),
    "neon_obeer": (1400, 340, "#070503", tube(mug, "#ffab1f", 8) + tube(handle, "#ffab1f", 8) + tube(foam, "#f4f6ff", 6) + tube(clock, "#ff3b30", 6) + tube(hands, "#ff3b30", 7) + tube(T("O-beer-Taym", "Mr Dafoe", 196, 868, 200, 'transform="rotate(-3 868 200)"'), "#ffab1f", 8) + tube(T("KTV • 5 PM TO LAST SONG", "Lilita One", 54, 868, 306, 'letter-spacing="8"'), "#2f8bff", 5)),
    "neon_hatinggabi": (1400, 420, "#07060a", tube(T("Hatinggabi", "Mr Dafoe", 262, 560, 235, 'transform="rotate(-4 560 235)"'), "#ff2438", 9) + tube(moon, "#ffd23c", 11) + tube(star(1290, 120, 34), "#ffd23c", 7) + tube(star(1345, 205, 20), "#ffd23c", 6) + tube(T("DISCO • KTV • TILL SUNRISE", "Lilita One", 58, 700, 382, 'letter-spacing="8"'), "#2f8bff", 5)),
    "neon_bahala": (1400, 300, "#060505", '<g transform="skewX(-10)">' + tube(T("BAHALA NA!", "Carter One", 182, 728, 212, 'letter-spacing="8"'), "#ffab1f", 9) + T("BAHALA NA!", "Carter One", 182, 728, 212, 'letter-spacing="8" fill="#5c2c00"') + tube(T("BAHALA NA!", "Carter One", 182, 728, 212, 'letter-spacing="8"'), "#ffab1f", 9) + "</g>"),
    "neon_lantern": (1000, 260, "#1a1216", T("RED LANTERN", "Limelight", 124, 500, 142, 'fill="#ff2f86" stroke="#ff2f86" stroke-width="26" filter="url(#far)"') + T("RED LANTERN", "Limelight", 124, 500, 142, 'fill="#ff5fa4" stroke="#ff5fa4" stroke-width="12" filter="url(#near)"') + T("RED LANTERN", "Limelight", 124, 500, 142, 'fill="#1c0a10"') + tube(T("KTV BAR", "Lilita One", 56, 500, 228, 'letter-spacing="14"'), "#35e0d0", 4)),
}
if __name__ == "__main__":
    css = "".join(f"@font-face{{font-family:'{n}';src:url(data:font/woff2;base64,{base64.b64encode(open(f'{HERE}/fonts/{k}-latin-400-normal.woff2', 'rb').read()).decode()})}}" for k, n in FAM.items())
    flt = '<defs><filter id="far" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur stdDeviation="20"/></filter><filter id="near" x="-20%" y="-40%" width="140%" height="180%"><feGaussianBlur stdDeviation="6"/></filter></defs>'
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport=dict(width=1400, height=1800))
        pg.set_content(f"<style>{css}body{{margin:0;background:#333}}svg{{display:block}}</style>" + "".join(f"<span style=\"font-family:'{n}'\">.</span>" for n in FAM.values()) + "".join(f'<svg id="{k}" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{flt}<rect width="{w}" height="{h}" fill="{bg}"/>{body}</svg>' for k, (w, h, bg, body) in SIGNS.items())); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(600)
        for k in SIGNS: pg.locator("#" + k).screenshot(path=f"{HERE}/signs/{k}.png")
        b.close()
