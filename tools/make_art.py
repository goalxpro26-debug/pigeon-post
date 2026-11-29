#!/usr/bin/env python3
"""Pigeon Post - all art drawn in code with PIL. No AI images, no
downloads. A tiny post office in Oaxaca: warm cream walls, terracotta
tiles, papel-picado bunting, a window over terracotta rooftops, mail
slots, a woven rug. The carrier model is a front-view figure in plain
clothes; each garment is a tight canvas drawn to sit on the body at
its slot position (see SLOT_POS in main/gui.gui_script). PIL y is down.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(os.path.dirname(HERE), "art")
os.makedirs(ART, exist_ok=True)

rng = random.Random(20261129)

OUT = (28, 18, 40, 255)
CREAM = (247, 232, 200, 255)
WALL = (250, 238, 210, 255)
TERRA = (201, 111, 74, 255)
TEAL = (33, 160, 150, 255)
MAGENTA = (214, 69, 120, 255)
GOLD = (255, 205, 60, 255)
SKIN = (222, 178, 140, 255)
SKIN_D = (190, 145, 110, 255)
HAIR = (52, 36, 28, 255)
WHITE = (250, 246, 236, 255)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def save(img, name):
    p = os.path.join(ART, name)
    img.save(p, "PNG")
    print("wrote", p, img.size)


def circle(d, cx, cy, r, fill, outline=None, width=1):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill,
              outline=outline, width=width)


def rrect(d, box, rad, fill, outline=None, width=1):
    d.rounded_rectangle(box, radius=rad, fill=fill, outline=outline, width=width)


def background():
    W, H = 1136, 640
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Cream wall (PIL y 0..480), terracotta tile floor (480..640).
    d.rectangle([0, 0, W, 480], fill=WALL)
    for y in range(480, 640):
        t = (y - 480) / 160.0
        c = tuple(int(TERRA[i] + (150 - TERRA[i]) * t * 0.4)
                  for i in range(3))
        d.line([(0, y), (W, y)], fill=c + (255,))
    # Floor tile grout lines (perspective-ish horizontals + verticals).
    for y in (510, 545, 590):
        d.line([(0, y), (W, y)], fill=(120, 70, 45, 255), width=3)
    for x in range(0, W, 95):
        d.line([(x, 480), (x - 40, 640)], fill=(120, 70, 45, 255), width=2)
    # Skirting board.
    d.rectangle([0, 468, W, 482], fill=(120, 82, 52, 255), outline=OUT, width=2)
    # Papel-picado bunting across the top (PIL y 58..105).
    d.line([(0, 58), (W, 58)], fill=OUT, width=3)
    cols = [TEAL, MAGENTA, GOLD, (230, 90, 40, 255), (90, 160, 90, 255)]
    for i, x in enumerate(range(20, W - 20, 62)):
        c = cols[i % len(cols)]
        d.polygon([(x, 58), (x + 56, 58), (x + 28, 104)], fill=c, outline=OUT)
        d.ellipse([x + 18, 66, x + 38, 82], outline=(255, 255, 255, 255), width=2)
    # Window, top right (PIL 950..1120, 130..260): blue sky, rooftops, sun.
    rrect(d, [950, 130, 1120, 260], 8, (140, 200, 240, 255), OUT, 4)
    d.line([(1035, 130), (1035, 260)], fill=OUT, width=4)
    d.line([(950, 195), (1120, 195)], fill=OUT, width=4)
    circle(d, 990, 158, 14, (255, 235, 150, 255), OUT, 2)
    d.polygon([(950, 260), (1000, 225), (1050, 260)], fill=(201, 111, 74, 255), outline=OUT)
    d.polygon([(1020, 260), (1080, 220), (1120, 260)], fill=(170, 90, 60, 255), outline=OUT)
    # Mail slots (pigeonholes) on the left wall (PIL 18..92, 150..400).
    rrect(d, [14, 146, 96, 404], 6, (146, 100, 60, 255), OUT, 3)
    for r in range(4):
        for c in range(2):
            x0 = 22 + c * 36
            y0 = 154 + r * 62
            d.rectangle([x0, y0, x0 + 30, y0 + 52], fill=(232, 214, 170, 255),
                        outline=OUT, width=2)
            d.rectangle([x0 + 4, y0 + 20, x0 + 26, y0 + 30],
                        fill=(255, 255, 255, 255), outline=OUT, width=1)
    # Wooden "CORREOS" sign, top centre-left (PIL 330..560, 70..110).
    font = ImageFont.truetype(FONT, 30)
    rrect(d, [330, 68, 570, 112], 8, (120, 82, 52, 255), OUT, 3)
    d.text((450, 90), "CORREOS", font=font, fill=(255, 240, 200, 255),
           anchor="mm", stroke_width=1, stroke_fill=OUT)
    # Woven rug, bottom right (PIL 760..1100, 520..620).
    d.polygon([(760, 520), (1100, 520), (1120, 620), (740, 620)],
              fill=(214, 69, 120, 255), outline=OUT)
    d.polygon([(800, 535), (1060, 535), (1075, 605), (785, 605)],
              fill=(255, 205, 60, 255), outline=OUT)
    d.polygon([(840, 550), (1020, 550), (1030, 590), (830, 590)],
              fill=(33, 160, 150, 255), outline=OUT)
    # Mail sack by the rug.
    d.polygon([(640, 560), (700, 560), (712, 620), (628, 620)],
              fill=(190, 165, 120, 255), outline=OUT, width=3)
    d.line([(640, 560), (700, 560)], fill=OUT, width=4)
    d.ellipse([668, 540, 676, 560], fill=(190, 165, 120, 255), outline=OUT, width=2)
    save(img, "background.png")


def body():
    """Front-view carrier in plain clothes, 200x420. Head centre PIL
    (100, 55); torso 105..250; legs 250..395; feet ~400..415."""
    W, H = 200, 420
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([20, 400, 180, 416], fill=(0, 0, 0, 90))
    # Legs: plain dark grey trousers.
    rrect(d, [68, 248, 98, 396], 8, (90, 90, 100, 255), OUT, 3)
    rrect(d, [102, 248, 132, 396], 8, (90, 90, 100, 255), OUT, 3)
    # Feet: bare skin (shoes cover them).
    d.ellipse([62, 392, 100, 412], fill=SKIN, outline=OUT, width=2)
    d.ellipse([100, 392, 138, 412], fill=SKIN, outline=OUT, width=2)
    # Arms: skin, short sleeves (white tee covers the top of the arms).
    d.line([(58, 122), (48, 252)], fill=OUT, width=20)
    d.line([(58, 122), (48, 252)], fill=SKIN, width=13)
    d.line([(142, 122), (152, 252)], fill=OUT, width=20)
    d.line([(142, 122), (152, 252)], fill=SKIN, width=13)
    circle(d, 48, 256, 9, SKIN, OUT, 2)
    circle(d, 152, 256, 9, SKIN, OUT, 2)
    # Torso: plain white tee.
    rrect(d, [52, 104, 148, 252], 14, WHITE, OUT, 3)
    # Short sleeves over the arm tops.
    d.ellipse([44, 108, 74, 150], fill=WHITE, outline=OUT, width=3)
    d.ellipse([126, 108, 156, 150], fill=WHITE, outline=OUT, width=3)
    # Neck + head.
    d.rectangle([88, 82, 112, 108], fill=SKIN, outline=OUT, width=2)
    circle(d, 100, 56, 33, SKIN, OUT, 3)
    # Hair: dark cap on top of the head.
    d.pieslice([66, 20, 134, 76], 180, 360, fill=HAIR, outline=OUT, width=2)
    d.ellipse([66, 40, 84, 66], fill=HAIR)
    d.ellipse([116, 40, 134, 66], fill=HAIR)
    # Eyes, brows, smile.
    circle(d, 88, 54, 3, OUT)
    circle(d, 112, 54, 3, OUT)
    d.arc([82, 44, 94, 52], 200, 340, fill=OUT, width=2)
    d.arc([106, 44, 118, 52], 200, 340, fill=OUT, width=2)
    d.arc([90, 62, 110, 78], 20, 160, fill=OUT, width=2)
    # Ears.
    circle(d, 67, 58, 6, SKIN, OUT, 2)
    circle(d, 133, 58, 6, SKIN, OUT, 2)
    save(img, "body.png")


# ------------------------------------------------------------- garments --
# Each garment is a tight canvas with the garment centred; the GUI
# positions the node at the slot's body location (SLOT_POS).

def hat_top():
    img = Image.new("RGBA", (170, 110), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([30, 92, 140, 102], fill=(0, 0, 0, 80))
    d.rectangle([62, 18, 108, 82], fill=(30, 30, 36, 255), outline=OUT, width=3)
    d.ellipse([28, 76, 142, 96], fill=(30, 30, 36, 255), outline=OUT, width=3)
    d.rectangle([62, 62, 108, 74], fill=(180, 40, 40, 255), outline=OUT, width=2)
    save(img, "g_hat_1.png")


def hat_sun():
    img = Image.new("RGBA", (170, 110), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([30, 92, 140, 102], fill=(0, 0, 0, 80))
    d.ellipse([8, 62, 162, 96], fill=(232, 200, 120, 255), outline=OUT, width=3)
    d.ellipse([58, 28, 112, 72], fill=(240, 210, 140, 255), outline=OUT, width=3)
    d.arc([58, 28, 112, 72], 180, 360, fill=(200, 160, 80, 255), width=3)
    d.rectangle([58, 58, 112, 70], fill=(214, 69, 120, 255), outline=OUT, width=2)
    save(img, "g_hat_2.png")


def hat_cap():
    img = Image.new("RGBA", (170, 110), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([30, 92, 140, 102], fill=(0, 0, 0, 80))
    d.pieslice([52, 26, 118, 92], 180, 360, fill=(200, 50, 50, 255),
               outline=OUT, width=3)
    d.rectangle([52, 58, 118, 78], fill=(200, 50, 50, 255), outline=OUT, width=3)
    d.ellipse([96, 70, 158, 88], fill=(180, 40, 40, 255), outline=OUT, width=3)
    circle(d, 85, 30, 5, (255, 255, 255, 255), OUT, 2)
    save(img, "g_hat_3.png")


def hat_beanie():
    img = Image.new("RGBA", (170, 110), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([30, 92, 140, 102], fill=(0, 0, 0, 80))
    d.pieslice([58, 22, 112, 88], 180, 360, fill=(70, 140, 80, 255),
               outline=OUT, width=3)
    d.rectangle([58, 62, 112, 88], fill=(60, 120, 70, 255), outline=OUT, width=3)
    d.rectangle([58, 62, 112, 72], fill=(90, 170, 100, 255), outline=OUT, width=2)
    circle(d, 85, 24, 8, (240, 240, 230, 255), OUT, 2)
    save(img, "g_hat_4.png")


def top_jacket():
    img = Image.new("RGBA", (210, 190), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Navy tailored jacket with lapels, buttons, pocket square.
    d.polygon([(55, 20), (155, 20), (168, 170), (42, 170)],
              fill=(40, 60, 120, 255), outline=OUT)
    d.polygon([(85, 20), (105, 20), (105, 70), (85, 55)],
              fill=(250, 246, 236, 255), outline=OUT, width=2)
    d.polygon([(125, 20), (105, 20), (105, 70), (125, 55)],
              fill=(250, 246, 236, 255), outline=OUT, width=2)
    d.polygon([(85, 20), (105, 20), (98, 48)], fill=(30, 45, 95, 255), outline=OUT, width=2)
    d.polygon([(125, 20), (105, 20), (112, 48)], fill=(30, 45, 95, 255), outline=OUT, width=2)
    d.line([(105, 70), (105, 170)], fill=OUT, width=3)
    for y in (95, 120, 145):
        circle(d, 105, y, 4, GOLD, OUT, 2)
    d.rectangle([128, 100, 152, 116], fill=(255, 255, 255, 255), outline=OUT, width=2)
    d.polygon([(128, 100), (140, 88), (152, 100)], fill=(214, 69, 120, 255), outline=OUT, width=2)
    # Sleeves.
    d.polygon([(55, 20), (30, 60), (36, 165), (55, 170)], fill=(35, 52, 105, 255), outline=OUT)
    d.polygon([(155, 20), (180, 60), (174, 165), (155, 170)], fill=(35, 52, 105, 255), outline=OUT)
    save(img, "g_top_1.png")


def top_shirt():
    img = Image.new("RGBA", (210, 190), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Breezy white shirt, short sleeves, open collar.
    d.polygon([(60, 25), (150, 25), (160, 165), (50, 165)],
              fill=(250, 248, 240, 255), outline=OUT)
    d.polygon([(85, 25), (105, 25), (105, 45), (92, 38)],
              fill=(230, 228, 220, 255), outline=OUT, width=2)
    d.polygon([(125, 25), (105, 25), (105, 45), (118, 38)],
              fill=(230, 228, 220, 255), outline=OUT, width=2)
    for y in (70, 100, 130):
        circle(d, 105, y, 3, (120, 120, 120, 255), OUT, 1)
    d.polygon([(60, 25), (34, 62), (42, 108), (62, 100)],
              fill=(245, 242, 232, 255), outline=OUT)
    d.polygon([(150, 25), (176, 62), (168, 108), (148, 100)],
              fill=(245, 242, 232, 255), outline=OUT)
    d.line([(50, 165), (160, 165)], fill=(200, 198, 190, 255), width=3)
    save(img, "g_top_2.png")


def top_blouse():
    img = Image.new("RGBA", (210, 190), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Embroidered blouse: magenta with teal + gold flower dots.
    d.polygon([(60, 25), (150, 25), (162, 168), (48, 168)],
              fill=(214, 69, 120, 255), outline=OUT)
    d.polygon([(60, 25), (36, 62), (44, 110), (64, 102)],
              fill=(200, 60, 110, 255), outline=OUT)
    d.polygon([(150, 25), (174, 62), (166, 110), (146, 102)],
              fill=(200, 60, 110, 255), outline=OUT)
    for cx, cy in ((85, 60), (125, 90), (95, 120), (135, 140), (80, 145)):
        for k in range(5):
            a = math.radians(k * 72)
            circle(d, cx + 8 * math.cos(a), cy + 8 * math.sin(a), 3,
                   GOLD, OUT, 1)
        circle(d, cx, cy, 4, TEAL, OUT, 1)
    d.rectangle([88, 25, 122, 40], fill=(250, 246, 236, 255), outline=OUT, width=2)
    save(img, "g_top_3.png")


def top_vest():
    img = Image.new("RGBA", (210, 190), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Brown work vest with pockets.
    d.polygon([(62, 22), (148, 22), (158, 172), (52, 172)],
              fill=(150, 105, 60, 255), outline=OUT)
    d.polygon([(88, 22), (105, 22), (105, 60), (88, 48)],
              fill=(250, 246, 236, 255), outline=OUT, width=2)
    d.polygon([(122, 22), (105, 22), (105, 60), (122, 48)],
              fill=(250, 246, 236, 255), outline=OUT, width=2)
    d.line([(105, 60), (105, 172)], fill=OUT, width=3)
    d.rectangle([66, 96, 94, 122], fill=(130, 88, 48, 255), outline=OUT, width=2)
    d.rectangle([116, 96, 144, 122], fill=(130, 88, 48, 255), outline=OUT, width=2)
    d.rectangle([66, 132, 94, 158], fill=(130, 88, 48, 255), outline=OUT, width=2)
    d.rectangle([116, 132, 144, 158], fill=(130, 88, 48, 255), outline=OUT, width=2)
    save(img, "g_top_4.png")


def bottoms_trousers():
    img = Image.new("RGBA", (190, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Pressed grey trousers with crease lines + belt.
    d.polygon([(55, 10), (135, 10), (132, 190), (104, 190), (95, 60),
               (86, 190), (58, 190)], fill=(110, 110, 120, 255), outline=OUT)
    d.rectangle([55, 10, 135, 26], fill=(70, 55, 40, 255), outline=OUT, width=2)
    circle(d, 95, 18, 4, GOLD, OUT, 2)
    d.line([(80, 30), (80, 185)], fill=(150, 150, 160, 255), width=2)
    d.line([(110, 30), (110, 185)], fill=(150, 150, 160, 255), width=2)
    save(img, "g_bottoms_1.png")


def bottoms_shorts():
    img = Image.new("RGBA", (190, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Light khaki shorts.
    d.polygon([(55, 10), (135, 10), (132, 110), (104, 110), (95, 55),
               (86, 110), (58, 110)], fill=(210, 185, 130, 255), outline=OUT)
    d.rectangle([55, 10, 135, 24], fill=(180, 155, 100, 255), outline=OUT, width=2)
    d.rectangle([62, 60, 88, 84], fill=(190, 165, 110, 255), outline=OUT, width=2)
    d.rectangle([102, 60, 128, 84], fill=(190, 165, 110, 255), outline=OUT, width=2)
    save(img, "g_bottoms_2.png")


def bottoms_rain():
    img = Image.new("RGBA", (190, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Teal rain trousers, glossy.
    d.polygon([(55, 10), (135, 10), (132, 190), (104, 190), (95, 60),
               (86, 190), (58, 190)], fill=(33, 160, 150, 255), outline=OUT)
    d.rectangle([55, 10, 135, 26], fill=(20, 120, 112, 255), outline=OUT, width=2)
    d.line([(80, 30), (80, 185)], fill=(150, 230, 225, 255), width=3)
    d.line([(110, 30), (110, 185)], fill=(150, 230, 225, 255), width=3)
    d.rectangle([58, 170, 132, 190], fill=(20, 120, 112, 255), outline=OUT, width=2)
    save(img, "g_bottoms_3.png")


def bottoms_skirt():
    img = Image.new("RGBA", (190, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Purple flared skirt.
    d.polygon([(62, 10), (128, 10), (168, 150), (22, 150)],
              fill=(150, 80, 180, 255), outline=OUT)
    d.rectangle([62, 10, 128, 26], fill=(120, 60, 150, 255), outline=OUT, width=2)
    for x in (80, 105, 130):
        d.line([(x, 26), (x - 8, 148)], fill=(180, 120, 210, 255), width=2)
        d.line([(x, 26), (x + 8, 148)], fill=(120, 60, 150, 255), width=2)
    d.line([(22, 150), (168, 150)], fill=(120, 60, 150, 255), width=4)
    save(img, "g_bottoms_4.png")


def shoes_polished():
    img = Image.new("RGBA", (200, 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Black polished dress shoes, pointing outward.
    d.ellipse([18, 30, 92, 58], fill=(25, 25, 30, 255), outline=OUT, width=3)
    d.polygon([(18, 44), (40, 28), (92, 40), (92, 58), (18, 58)],
              fill=(40, 40, 48, 255), outline=OUT, width=2)
    d.ellipse([108, 30, 182, 58], fill=(25, 25, 30, 255), outline=OUT, width=3)
    d.polygon([(182, 44), (160, 28), (108, 40), (108, 58), (182, 58)],
              fill=(40, 40, 48, 255), outline=OUT, width=2)
    d.ellipse([40, 34, 70, 44], fill=(120, 120, 130, 255))
    d.ellipse([130, 34, 160, 44], fill=(120, 120, 130, 255))
    save(img, "g_shoes_1.png")


def shoes_sandals():
    img = Image.new("RGBA", (200, 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Tan sandals with straps.
    for x0 in (20, 110):
        d.ellipse([x0, 38, x0 + 70, 58], fill=(190, 150, 95, 255), outline=OUT, width=3)
        d.line([(x0 + 12, 40), (x0 + 30, 26)], fill=(150, 110, 60, 255), width=5)
        d.line([(x0 + 58, 40), (x0 + 40, 26)], fill=(150, 110, 60, 255), width=5)
        d.line([(x0 + 8, 48), (x0 + 62, 48)], fill=(150, 110, 60, 255), width=4)
    save(img, "g_shoes_2.png")


def shoes_boots():
    img = Image.new("RGBA", (200, 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Yellow rain boots.
    for x0 in (25, 115):
        d.rectangle([x0, 6, x0 + 34, 52], fill=(255, 205, 60, 255), outline=OUT, width=3)
        d.polygon([(x0, 52), (x0 + 34, 52), (x0 + 52, 62), (x0, 62)],
                  fill=(240, 180, 40, 255), outline=OUT, width=2)
        d.rectangle([x0, 6, x0 + 34, 14], fill=(230, 170, 30, 255), outline=OUT, width=2)
    save(img, "g_shoes_3.png")


def shoes_sneakers():
    img = Image.new("RGBA", (200, 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Red sneakers with white soles + laces.
    for x0 in (18, 108):
        d.ellipse([x0, 26, x0 + 74, 56], fill=(200, 50, 50, 255), outline=OUT, width=3)
        d.rectangle([x0, 50, x0 + 74, 62], fill=(255, 255, 255, 255), outline=OUT, width=2)
        for k in range(3):
            d.line([(x0 + 22 + k * 12, 32), (x0 + 30 + k * 12, 32)],
                   fill=(255, 255, 255, 255), width=3)
    save(img, "g_shoes_4.png")


def bag_satchel():
    img = Image.new("RGBA", (130, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Brown leather satchel, strap up over the shoulder.
    d.line([(65, 4), (95, 60)], fill=(120, 85, 45, 255), width=8)
    rrect(d, [18, 58, 112, 132], 10, (150, 105, 55, 255), OUT, 3)
    d.polygon([(18, 58), (112, 58), (100, 92), (30, 92)],
              fill=(120, 82, 40, 255), outline=OUT, width=2)
    rrect(d, [52, 84, 78, 104], 4, GOLD, OUT, 2)
    circle(d, 65, 94, 4, OUT)
    save(img, "g_bag_1.png")


def bag_tote():
    img = Image.new("RGBA", (130, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Straw tote with handles.
    d.arc([42, 8, 88, 62], 180, 360, fill=(150, 110, 60, 255), width=6)
    d.polygon([(22, 62), (108, 62), (100, 136), (30, 136)],
              fill=(222, 190, 120, 255), outline=OUT, width=3)
    for y in (80, 98, 116):
        d.line([(26, y), (104, y)], fill=(190, 155, 85, 255), width=3)
    save(img, "g_bag_2.png")


def bag_pouch():
    img = Image.new("RGBA", (130, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Olive mail pouch with an envelope motif.
    d.line([(65, 4), (95, 60)], fill=(100, 100, 60, 255), width=8)
    rrect(d, [20, 58, 110, 134], 8, (130, 130, 70, 255), OUT, 3)
    d.polygon([(34, 78), (96, 78), (65, 102)], fill=(250, 246, 236, 255),
              outline=OUT, width=2)
    d.polygon([(34, 78), (34, 112), (65, 102)], fill=(235, 230, 215, 255),
              outline=OUT, width=2)
    d.polygon([(96, 78), (96, 112), (65, 102)], fill=(235, 230, 215, 255),
              outline=OUT, width=2)
    save(img, "g_bag_3.png")


def bag_backpack():
    img = Image.new("RGBA", (130, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Blue backpack with front pocket.
    d.arc([42, 8, 88, 62], 180, 360, fill=(40, 80, 160, 255), width=6)
    rrect(d, [28, 56, 102, 138], 16, (60, 110, 200, 255), OUT, 3)
    rrect(d, [42, 96, 88, 138], 8, (40, 80, 160, 255), OUT, 3)
    d.line([(28, 76), (102, 76)], fill=(40, 80, 160, 255), width=3)
    circle(d, 65, 116, 5, GOLD, OUT, 2)
    save(img, "g_bag_4.png")


def pigeon():
    """Grey pigeon with a small brown parcel in its beak, 120x90."""
    img = Image.new("RGBA", (120, 90), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([10, 76, 110, 84], fill=(0, 0, 0, 80))
    # Tail.
    d.polygon([(14, 56), (34, 48), (34, 62)], fill=(90, 90, 105, 255), outline=OUT)
    # Body.
    d.ellipse([22, 34, 86, 72], fill=(150, 150, 165, 255), outline=OUT, width=3)
    d.ellipse([30, 42, 78, 66], fill=(175, 175, 190, 255))
    # Wing.
    d.ellipse([34, 42, 72, 62], fill=(120, 120, 135, 255), outline=OUT, width=2)
    # Neck sheen + head.
    d.ellipse([66, 30, 92, 52], fill=(90, 170, 90, 255), outline=OUT, width=2)
    circle(d, 88, 22, 13, (160, 160, 175, 255), OUT, 3)
    circle(d, 92, 19, 2, OUT)
    # Beak holding a parcel.
    d.polygon([(98, 20), (112, 24), (98, 28)], fill=(230, 140, 40, 255), outline=OUT)
    rrect(d, [96, 34, 118, 52], 3, (190, 150, 100, 255), OUT, 2)
    d.line([(96, 43), (118, 43)], fill=OUT, width=2)
    # Legs.
    d.line([(48, 70), (48, 78)], fill=(230, 140, 40, 255), width=3)
    d.line([(64, 70), (64, 78)], fill=(230, 140, 40, 255), width=3)
    save(img, "pigeon.png")


def parcel():
    """Small brown parcel box with string, 110x90 (title screen)."""
    img = Image.new("RGBA", (110, 90), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([12, 76, 98, 84], fill=(0, 0, 0, 80))
    rrect(d, [14, 18, 96, 76], 6, (190, 150, 100, 255), OUT, 3)
    d.line([(55, 18), (55, 76)], fill=(120, 85, 45, 255), width=4)
    d.line([(14, 47), (96, 47)], fill=(120, 85, 45, 255), width=4)
    d.polygon([(55, 38), (66, 47), (55, 56), (44, 47)], fill=(214, 69, 120, 255),
              outline=OUT, width=2)
    save(img, "parcel.png")


def droplet():
    img = Image.new("RGBA", (40, 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon([(20, 2), (32, 20), (20, 38), (8, 20)], fill=(60, 140, 220, 255),
              outline=OUT, width=2)
    circle(d, 20, 24, 8, (60, 140, 220, 255), OUT, 2)
    circle(d, 16, 20, 3, (200, 230, 255, 255))
    save(img, "droplet.png")


def star():
    W, H = 90, 90
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy, r1, r2 = 45, 45, 40, 17
    pts = []
    for k in range(10):
        r = r1 if k % 2 == 0 else r2
        a = -math.pi / 2 + k * math.pi / 5
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=GOLD, outline=OUT)
    save(img, "star.png")


def lock():
    W, H = 60, 80
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.arc([14, 6, 46, 40], 180, 360, fill=OUT, width=7)
    rrect(d, [8, 34, 52, 74], 6, (120, 120, 130, 255), OUT, 3)
    circle(d, 30, 52, 6, (40, 40, 44, 255))
    d.rectangle([27, 52, 33, 64], fill=(40, 40, 44, 255))
    save(img, "lock.png")


def particle():
    W, H = 32, 32
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    circle(d, 16, 16, 13, (255, 255, 255, 255))
    circle(d, 16, 16, 7, (255, 240, 180, 255))
    save(img, "particle.png")


background()
body()
hat_top()
hat_sun()
hat_cap()
hat_beanie()
top_jacket()
top_shirt()
top_blouse()
top_vest()
bottoms_trousers()
bottoms_shorts()
bottoms_rain()
bottoms_skirt()
shoes_polished()
shoes_sandals()
shoes_boots()
shoes_sneakers()
bag_satchel()
bag_tote()
bag_pouch()
bag_backpack()
pigeon()
parcel()
droplet()
star()
lock()
particle()
print("art done")
