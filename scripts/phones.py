"""The three phones of Sport Extract, without a card, on a transparent background that takes the color of the page of GitHub.
In the middle one a finger reads the curves of a workout, once, in less than five seconds; the picture then holds. For each
layout, the wide one and the one of a phone, a still picture serves a reader who asks for less motion.
Usage: python phones.py <screens dir: overview.png, live.png, workout-end.png and gesture/*.png> <out dir>"""
import sys
from pathlib import Path

from PIL import Image

from frame import place

SCREENS, OUT = Path(sys.argv[1]), Path(sys.argv[2])
VIEW, DENSITY, GESTURE_TOP = (384, 832), 3, 436  # the screenshots: size in CSS px, density, top of the part under the finger
HOLD, STEP = 1800, 50  # milliseconds: the first picture, then each position of the finger
# A layout: size of the canvas, then the phones from back to front (screen, left edge, top edge, width of the screen, bezel).
LAYOUTS = {
    "sport-extract": ((1692, 1290), [("overview", 26, 100, 468, 12), ("live", 1174, 100, 468, 12), ("workout", 554, 4, 556, 14)]),
    "sport-extract-mobile": ((924, 1296), [("overview", 20, 104, 444, 11), ("live", 438, 104, 444, 11), ("workout", 170, 4, 558, 13)]),
}


def screen(name, width):
    return Image.open(SCREENS / f"{name}.png").convert("RGB").resize((width, round(width * VIEW[1] / VIEW[0])), Image.LANCZOS)


gesture = sorted((SCREENS / "gesture").glob("*.png"))
for name, (size, phones) in LAYOUTS.items():
    still = Image.new("RGBA", size, (0, 0, 0, 0))
    for source, x, y, width, bezel in phones:
        place(still, screen("workout-end" if source == "workout" else source, width), x, y, bezel, width * 34 // 278)
    # The whole screen is reduced each time, so that what the finger does not change stays the same to the pixel.
    _, x, y, width, bezel = phones[-1]
    whole = Image.open(SCREENS / "workout-end.png").convert("RGB")
    frames = []
    for file in gesture:
        whole.paste(Image.open(file).convert("RGB"), (0, GESTURE_TOP * DENSITY))
        reduced = whole.resize((width, round(width * VIEW[1] / VIEW[0])), Image.LANCZOS)
        ratio = width / VIEW[0]
        top, bottom = round((GESTURE_TOP + 4) * ratio), round((GESTURE_TOP + 316) * ratio)
        frame = still.copy()
        frame.paste(reduced.crop((0, top, width, bottom)), (x + bezel, y + bezel + top))
        frames.append(frame)
    options = {"quality": 84, "alpha_quality": 90, "method": 4}
    frames[-1].save(OUT / f"{name}-still.webp", **options)
    frames[0].save(OUT / f"{name}.webp", save_all=True, append_images=frames[1:], duration=[HOLD] + [STEP] * (len(frames) - 1), loop=1,
                   minimize_size=True, **options)
    for suffix in ("-still", ""):
        print(f"{name}{suffix}.webp", (OUT / f"{name}{suffix}.webp").stat().st_size // 1024, "KB")
