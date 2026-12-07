"""Online Newspaper App icon v1.4: Programming Hero palette gradient + white newspaper glyph (pink masthead, no yellow)."""
import numpy as np
from PIL import Image, ImageDraw

OUT = "/home/hatch/workspace/online-newspaper-app-apk/capacitor/android/app/src/main/res"
SIZE = 1024

def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

C1 = (21, 8, 46)     # #150a2e deep purple (Programming Hero)
C2 = (124, 58, 237)   # #7c3aed violet
C3 = (217, 70, 239)   # #d946ef magenta
PINK = (232, 121, 249)  # #e879f9 light pink (no yellow anywhere)

# Diagonal gradient (top-left -> bottom-right) with 3 stops
yy, xx = np.mgrid[0:SIZE, 0:SIZE]
t = ((xx + yy) / (2 * SIZE)).astype(float)
grad = np.zeros((SIZE, SIZE, 3), dtype=np.uint8)
for ch in range(3):
    low = np.where(t < 0.5, C1[ch] + (C2[ch] - C1[ch]) * (t / 0.5), C2[ch] + (C3[ch] - C2[ch]) * ((t - 0.5) / 0.5))
    grad[:, :, ch] = low.astype(np.uint8)
base = Image.fromarray(grad, "RGB").convert("RGBA")

# Rounded-square mask (radius 22%)
mask = Image.new("L", (SIZE, SIZE), 0)
md = ImageDraw.Draw(mask)
md.rounded_rectangle([0, 0, SIZE - 1, SIZE - 1], radius=225, fill=255)
rounded = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
rounded.paste(base, (0, 0), mask)

def rrect(d, box, r, **kw):
    x0, y0, x1, y1 = box
    if r <= 0 or (y1 - y0) < 12 or (x1 - x0) < 12:
        d.rectangle(box, **kw)
    else:
        d.rounded_rectangle(box, radius=r, **kw)


def draw_newspaper(img, scale=1.0, cx=512, cy=512):
    """White newspaper glyph: folded paper + masthead bar + text lines + pink accent."""
    d = ImageDraw.Draw(img)
    w, h = int(560 * scale), int(640 * scale)
    x0, y0 = cx - w // 2, cy - h // 2
    x1, y1 = cx + w // 2, cy + h // 2
    # paper body
    rrect(d, [x0, y0, x1, y1], int(48 * scale), fill=(255, 255, 255, 255))
    # masthead: pink band
    rrect(d, [x0 + 44 * scale, y0 + 44 * scale, x1 - 44 * scale, y0 + 132 * scale], int(18 * scale), fill=PINK + (255,))
    # headline lines (purple-gray)
    line_c = (109, 40, 217, 255)
    gray = (150, 140, 170, 255)
    y = y0 + 180 * scale
    for lw, col in [(0.72, line_c), (0.60, gray), (0.72, gray), (0.60, gray), (0.72, gray), (0.45, gray)]:
        rrect(d, [x0 + 44 * scale, y, x0 + 44 * scale + (x1 - x0 - 88 * scale) * lw, y + 30 * scale], int(15 * scale), fill=col)
        y += 62 * scale
    # magenta dot accent bottom-right
    d.ellipse([x1 - 110 * scale, y1 - 110 * scale, x1 - 44 * scale, y1 - 44 * scale], fill=(219, 39, 119, 255))

icon = rounded.copy()
draw_newspaper(icon)
icon.save("/home/hatch/workspace/online-newspaper-app-apk/icon-1024.png")

# Legacy launcher: rounded-square art at each density
for name, px in [("mdpi", 48), ("hdpi", 72), ("xhdpi", 96), ("xxhdpi", 144), ("xxxhdpi", 192)]:
    icon.resize((px, px), Image.LANCZOS).save(f"{OUT}/mipmap-{name}/ic_launcher.png")
    # round version: circular crop of the same art
    circ = icon.resize((px, px), Image.LANCZOS).copy()
    cmask = Image.new("L", (px, px), 0)
    ImageDraw.Draw(cmask).ellipse([0, 0, px - 1, px - 1], fill=255)
    out = Image.new("RGBA", (px, px), (0, 0, 0, 0))
    out.paste(circ, (0, 0), cmask)
    out.save(f"{OUT}/mipmap-{name}/ic_launcher_round.png")

# Adaptive foreground: glyph only, transparent bg, 432 canvas (108dp @ xxxhdpi)
for name, px in [("mdpi", 108), ("hdpi", 162), ("xhdpi", 216), ("xxhdpi", 324), ("xxxhdpi", 432)]:
    fg = Image.new("RGBA", (px, px), (0, 0, 0, 0))
    draw_newspaper(fg, scale=px / 1024, cx=px // 2, cy=px // 2)
    fg.save(f"{OUT}/mipmap-{name}/ic_launcher_foreground.png")

print("icon done")
