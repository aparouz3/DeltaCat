#!/usr/bin/env python3
"""Generate the neutral placeholder launcher icon for TGDelta (AGENTS.md §5).

Deliberately generic: dark slate disc + white chat-bubble glyph. Not the
Telegram paper plane, not the Delta Chat logo.
"""
import os
from PIL import Image, ImageDraw

RES = "src/main/res"
BG = (31, 41, 51, 255)        # #1F2933 slate
FG = (255, 255, 255, 255)

DENSITIES = {"mdpi": 1.0, "hdpi": 1.5, "xhdpi": 2.0, "xxhdpi": 3.0, "xxxhdpi": 4.0}


def bubble(draw, cx, cy, w, color):
    """Rounded speech bubble with a small tail at bottom-left."""
    h = w * 0.78
    left, top, right, bottom = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    r = w * 0.28
    draw.rounded_rectangle([left, top, right, bottom], radius=r, fill=color)
    tail_w = w * 0.22
    tx = left + w * 0.18
    draw.polygon(
        [(tx, bottom - tail_w * 0.3), (tx + tail_w, bottom - tail_w * 0.3), (tx, bottom + tail_w * 0.9)],
        fill=color,
    )
    # three dots
    dr = w * 0.055
    for i in (-1, 0, 1):
        x = cx + i * w * 0.17
        draw.ellipse([x - dr, cy - dr, x + dr, cy + dr], fill=BG if color == FG else FG)


def legacy(size, round_icon=False):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if round_icon:
        d.ellipse([0, 0, size - 1, size - 1], fill=BG)
    else:
        d.rounded_rectangle([0, 0, size - 1, size - 1], radius=size * 0.22, fill=BG)
    bubble(d, size / 2, size / 2, size * 0.62, FG)
    return img


def foreground(size):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # keep inside the 66/108 safe zone
    bubble(d, size / 2, size / 2, size * 0.46, FG)
    return img


def main():
    for dens, scale in DENSITIES.items():
        out = os.path.join(RES, f"mipmap-{dens}")
        os.makedirs(out, exist_ok=True)
        px = int(48 * scale)
        legacy(px).save(os.path.join(out, "ic_launcher.png"))
        legacy(px, round_icon=True).save(os.path.join(out, "ic_launcher_round.png"))
        fg = int(108 * scale)
        foreground(fg).save(os.path.join(out, "ic_launcher_foreground.png"))
        foreground(fg).save(os.path.join(out, "icon_foreground.png"))
        foreground(fg).save(os.path.join(out, "icon_foreground_round.png"))
    print("done")


if __name__ == "__main__":
    main()
