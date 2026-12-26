"""The long boards under the second-floor windows of the warehouses: python draw_boards.py -> signs/board_*.png, plate_*.png. Dull on purpose, and all invented."""
import os
from playwright.sync_api import sync_playwright
from draw_tenants import FIT, t
HERE = os.path.dirname(os.path.abspath(__file__))
HAT, PLANE, SHIELD, CAP = ('<path d="M28 116 H152 M40 116 V100 C40 66 62 46 90 46 S140 66 140 100 V116 M76 48 V88 M104 48 V88"/>', '<path d="M26 98 L62 90 L104 44 H122 L100 88 L138 84 L150 68 H160 L154 96 L160 104 L100 108 L112 142 H98 L66 110 Z"/>',
    '<path d="M90 34 L142 50 V90 C142 118 118 136 90 148 C62 136 38 118 38 90 V50 Z M66 90 L84 108 L116 72"/>', '<path d="M90 48 L160 78 L90 108 L20 78 Z M50 92 V122 C70 138 110 138 130 122 V92 M160 78 V120"/>')
ROAD = '<path d="M30 150 C70 150 60 105 95 105 S125 70 150 62 M128 52 L156 58 L142 84 M95 30 V78 M78 46 H112"/>'
BOOK = '<path d="M90 40 C70 26 44 26 24 36 V130 C44 120 70 120 90 134 C110 120 136 120 156 130 V36 C136 26 110 26 90 40 V134 M123 56 V98 M108 70 H138"/>'
# key: (name, small line, background, letters, font, mark)
BOARD = {"generic": ("GENERIC MANPOWER SERVICES", "EMPLOYMENT AGENCY  •  WALK-IN APPLICANTS WELCOME", "#f3f3ee", "#12458c", "Poppins", HAT),
         "pwede": ("PWEDE NA PLACEMENT AGENCY", "JANITOR  •  DRIVER  •  MERCHANDISER  •  BRING RESUME", "#ffd21f", "#161616", "Anton", HAT),
         "sameday": ("SAME DAY SAME PAY", "RECRUITMENT AND GENERAL SERVICES  •  2ND FLOOR", "#0d6b4f", "#ffffff", "Poppins", HAT),
         "typical": ("TYPICAL TRAVEL &amp; TOURS", "TICKETING  •  HOTEL  •  VISA ASSISTANCE  •  XEROX", "#1279c4", "#ffffff", "Poppins", PLANE),
         "malayo": ("MEDYO MALAYO TRAVEL AGENCY", "DOMESTIC  •  INTERNATIONAL  •  SOMEWHERE NEARBY", "#ffffff", "#c8481c", "Poppins", PLANE),
         "balikan": ("BALIKAN TRAVEL AND TOURS", "ROUND TRIP ONLY  •  PASSPORT  •  ID PICTURE", "#f6efdb", "#0f5f66", "Lora", PLANE),
         "ordinary": ("ORDINARY SECURITY AGENCY", "LICENSED  •  BONDED  •  WITH FLASHLIGHT", "#14213d", "#f2c230", "Poppins", SHIELD),
         "gising": ("GISING PA SECURITY SERVICES", "GUARDS  •  24 HOURS  •  EXCEPT LUNCH BREAK", "#7a1416", "#ffffff", "Anton", SHIELD),
         "manok": ("TULOG MANOK SECURITY AGENCY", "NOW HIRING GUARDS  •  LADY GUARDS  •  RELIEVERS", "#e9ecef", "#1c2b4a", "Poppins", SHIELD),
         "average": ("AVERAGE TRAINING CENTER", "WELDING  •  HOUSEKEEPING  •  COOKERY  •  NC II", "#fdfdfb", "#8a1538", "Poppins", CAP),
         "pasado": ("BASTA PASADO TRAINING CENTER", "ENROLL NOW  •  NEW BATCH EVERY MONDAY", "#1f7a3d", "#fff3b0", "Anton", CAP),
         "computer": ("SAKTO LANG COMPUTER LEARNING CENTER", "TYPING  •  ENCODING  •  WITH CERTIFICATE", "#f0c9a0", "#26324a", "Poppins", CAP),
         # one warehouse in seven rents its hall to a congregation
         "doon": ("ANG DATING DOON", "CHRISTIAN FELLOWSHIP  •  LAHAT WELCOME", "#fbf6e6", "#1d4d7a", "Lora", ROAD), "unity": ("UNITY MINISTRIES", "SUNDAY WORSHIP  9 AM  •  2 PM", "#3a1f63", "#ffffff", "Poppins", BOOK)}

# Names of corner buildings, in raised plaster letters: (name, wall, letters)
PLATE = {"malou": ("DOÑA MALOU BLDG", "#d9d8d0", "#8f3d33"), "tasyo": ("DON TASYO BLDG", "#c98f8b", "#5f3431")}


def main():
    out = [f'<svg id="p_{k}" width="990" height="180" viewBox="0 0 990 180"><rect width="990" height="180" fill="{bg}"/>{t(n, "40,44,950,142", "Poppins", "#00000055").replace("<text", chr(60) + "text transform=\'translate(5 6)\'")}{t(n, "40,44,950,142", "Poppins", fg)}</svg>' for k, (n, bg, fg) in PLATE.items()]
    for k, (name, small, bg, fg, font, art) in BOARD.items():
        out.append(f'<svg id="b_{k}" width="1000" height="180" viewBox="0 0 1000 180"><rect width="1000" height="180" fill="{bg}"/><rect x="5" y="5" width="990" height="170" fill="none" stroke="{fg}" stroke-width="3"/><g fill="none" stroke="{fg}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round">{art}</g>'
                   f'{t(name, "188,24,970,108", font, fg, 400 if font == "Anton" else 700)}{t(small, "188,128,970,154", "Poppins", fg)}</svg>')
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport=dict(width=1000, height=2700)); pg.set_content("<style>body{margin:0}svg{display:block}</style>" + "".join(out)); pg.wait_for_timeout(300); pg.evaluate(FIT)
        for k in BOARD: pg.locator("#b_" + k).screenshot(path=f"{HERE}/signs/board_{k}.png")
        for k in PLATE: pg.locator("#p_" + k).screenshot(path=f"{HERE}/signs/plate_{k}.png")
        b.close()


if __name__ == "__main__": main()
