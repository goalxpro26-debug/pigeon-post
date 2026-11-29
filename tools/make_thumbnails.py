#!/usr/bin/env python3
"""Pigeon Post - GD thumbnails from a real gameplay screenshot.
Rules enforced: JPG only; exact sizes 512x384 / 512x512 / 200x120 /
1280x720 / 1280x550; no squeezing (crops match target aspect exactly);
200x120 and 1280x550 have NO text, logo, or buttons; main sizes carry
large bold title text; no IP (all original art).
Usage: python3 tools/make_thumbnails.py [source.png]
Default source: verify/04-play-hung.png (play screen, parcel hung,
no modal: model left, pigeon, full 10-garment rail, floor below).
Layout (1136x640 page coords): HUD y 0-60, bunting y 55-110,
CORREOS sign y 65-115, model x 80-230 y 140-580, pigeon x 330-420
y 130-200, rail x 445-1130 (rows y 140-360, labels y 365-400),
mission text y 455, CLEAR x 560-760 / DELIVER x 810-1010 y 500-580.
The 512 sizes crop the left half (model + pigeon) and end at x=450
so the mission line and CLEAR are excluded; their titles sit low
over the dark trousers. The wide sizes crop pigeon + rail and end
at x=1025 so the bag column is not cut mid-card; their title sits
in the gap between the rail labels and the mission line.
"""
import sys
import os
from PIL import Image, ImageDraw, ImageFont

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)


def crop_exact(im, box, tw, th):
    """Crop `box` (x0,y0,x1,y1) adjusted to exactly tw:th aspect, centred."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    want = tw / th
    if w / h > want:
        nw = int(h * want)
        cx = (x0 + x1) // 2
        x0, x1 = cx - nw // 2, cx + nw // 2
    else:
        nh = int(w / want)
        cy = (y0 + y1) // 2
        y0, y1 = cy - nh // 2, cy + nh // 2
    return im.crop((x0, y0, x1, y1)).resize((tw, th), Image.LANCZOS)


def add_title(im, lines, y_frac, scale=1.0):
    """Large bold white title with dark outline, centred at y_frac."""
    d = ImageDraw.Draw(im)
    W, H = im.size
    fs = int(W * 0.115 * scale)
    font = ImageFont.truetype(FONT, fs)
    while True:
        widths = [d.textbbox((0, 0), ln, font=font,
                             stroke_width=max(2, fs // 12))[2] for ln in lines]
        if max(widths) <= int(W * 0.92) or fs <= 10:
            break
        fs = int(fs * 0.92)
        font = ImageFont.truetype(FONT, fs)
    lh = int(fs * 1.25)
    total = lh * len(lines)
    y = int(H * y_frac - total / 2)
    for line in lines:
        bb = d.textbbox((0, 0), line, font=font, stroke_width=max(2, fs // 12))
        tw = bb[2] - bb[0]
        d.text(((W - tw) / 2, y), line, font=font, fill=(255, 255, 255),
               stroke_width=max(2, fs // 12), stroke_fill=(20, 20, 40))
        y += lh
    return im


def save(im, path):
    im.convert('RGB').save(path, 'JPEG', quality=90)
    print('wrote', path, im.size)


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        PROJ, 'verify', '12-thumb-source.png')
    im = Image.open(src).convert('RGB')
    out = os.path.join(PROJ, 'dist', 'gd-upload')
    os.makedirs(out, exist_ok=True)
    jobs = [
        # Model + pigeon + full hat column. Starts y=115 so the HUD
        # "needs Formal AND Cool" line (y 85-105) and the CORREOS
        # sign (ends y 115) are excluded; ends y=450 so the mission
        # line (y 455) is excluded. Title low over the dark trousers.
        # Source must be the clean shot (verify/12-thumb-source.png).
        ('thumbnail_512x384.jpg', (0, 115, 500, 475), 512, 384,
         ['PIGEON POST'], 0.88, 0.6),
        # Model head-to-waist + mailboxes, exact 1:1. Starts y=115
        # (HUD line excluded); ends x=310 so no pigeon sliver leaks
        # in at the right edge. Title at y_frac 0.80 sits on the
        # trousers and clears the model's hands.
        ('thumbnail_512x512.jpg', (0, 115, 310, 425), 512, 512,
         ['PIGEON POST'], 0.80, 0.65),
        # Model + pigeon + hat column, no text: HUD/buttons and the
        # mission line (y 455) are excluded.
        ('thumbnail_200x120.jpg', (0, 110, 700, 440), 200, 120,
         None, 0, 1.0),
        # Pigeon + hat/top/bottoms rail columns only. Measured card
        # extents: hat 408-480, top 553-626, bottoms 703-766, shoes
        # 844-916, so the box ends at x=800 (between bottoms and
        # shoes) and the mission line (top y 442) falls below the
        # aspect trim. Title low over the second-row labels.
        ('thumbnail_1280x720.jpg', (330, 30, 800, 470), 1280, 720,
         ['PIGEON POST'], 0.88, 0.7),
        # Model + pigeon + hat/top rail, no title (banner). Ends at
        # x=700 (before the bottoms column) and above the mission
        # line (top y 442).
        ('thumbnail_1280x550.jpg', (0, 70, 700, 460), 1280, 550,
         None, 0, 1.0),
    ]
    for name, box, tw, th, title, y_frac, scale in jobs:
        img = crop_exact(im, box, tw, th)
        if title:
            img = add_title(img, title, y_frac, scale=scale)
        save(img, os.path.join(out, name))


if __name__ == '__main__':
    main()
