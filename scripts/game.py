"""Four screens of Moss & Mayhem in the frame of the phones of Sport Extract: a fight, large, then three places of the game. On a
phone the fight is cut closer, without the numbers around it, and two places follow.
Usage: python game.py <game screens: fight.png, garden.png, tree.png and tunnels.png> <out dir>"""
import sys
from pathlib import Path

from PIL import Image

from frame import place

SCREENS, OUT = Path(sys.argv[1]), Path(sys.argv[2])
# A layout: size of the canvas, then the screens (name, left edge, top edge, width of the picture, bezel, radius, cut or None).
LAYOUTS = {
    "moss-and-mayhem": ((1692, 1328), [
        ("fight", 26, 4, 1616, 12, 30, None),
        ("garden", 26, 971, 504, 10, 20, (240, 240, 1680, 1050)),
        ("tree", 584, 971, 504, 10, 20, None),
        ("tunnels", 1142, 971, 504, 10, 20, (490, 430, 1450, 970)),
    ]),
    "moss-and-mayhem-mobile": ((924, 896), [
        ("fight", 20, 4, 862, 11, 34, (700, 390, 2300, 1390)),
        ("garden", 20, 593, 408, 10, 24, (240, 240, 1680, 1050)),
        ("tree", 476, 593, 408, 10, 24, None),
    ]),
}

for name, (size, screens) in LAYOUTS.items():
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    for screen, x, y, width, bezel, radius, cut in screens:
        picture = Image.open(SCREENS / f"{screen}.png").convert("RGB")
        picture = picture.crop(cut) if cut else picture
        place(canvas, picture.resize((width, round(width * picture.height / picture.width)), Image.LANCZOS), x, y, bezel, radius)
    canvas.save(OUT / f"{name}.webp", quality=88, alpha_quality=90, method=6)
    print(f"{name}.webp", (OUT / f"{name}.webp").stat().st_size // 1024, "KB")
