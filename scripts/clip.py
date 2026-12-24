"""The clip of Moss & Mayhem: a few shots of the trailer studio of the game, played once, in less than five seconds, which then
holds on its last picture. A small version serves a phone, and a still picture a reader who asks for less motion.
A shot is a folder of pictures at 20 per second, cut to a range: folder:first:last. Those of 640 x 360 px, the size at which the
game draws itself, are enlarged without smoothing, so that each pixel stays a square.
Usage: python clip.py <out dir> <shot> [<shot> ...]"""
import sys
from pathlib import Path

from PIL import Image

OUT, SHOTS = Path(sys.argv[1]), sys.argv[2:]
HOLD, STEP = 500, 50  # milliseconds: the first picture, then each of the next ones
# The corners are cut in steps, in cells as large as those of the header once the picture fills the page of GitHub.
CELLS = [(0, 0), (1, 0), (0, 1)]


def pictures():
    for shot in SHOTS:
        folder, first, last = shot.rsplit(":", 2)
        for file in sorted(Path(folder).glob("*.png"))[int(first):int(last)]:
            yield Image.open(file).convert("RGB")


def fit(picture, width):
    exact = width % picture.width == 0
    return picture.resize((width, width * 9 // 16), Image.NEAREST if exact else Image.LANCZOS)


def cut(picture):
    size = round(picture.width * 8 / 846)
    alpha = Image.new("L", picture.size, 255)
    for col, row in CELLS:
        for x in (col * size, picture.width - (col + 1) * size):
            for y in (row * size, picture.height - (row + 1) * size):
                alpha.paste(0, (x, y, x + size, y + size))
    picture = picture.convert("RGBA")
    picture.putalpha(alpha)
    return picture


source = list(pictures())
for name, width, quality in (("moss-and-mayhem", 1280, 66), ("moss-and-mayhem-mobile", 640, 70)):
    frames = [cut(fit(picture, width)) for picture in source]
    frames[0].save(OUT / f"{name}.webp", save_all=True, append_images=frames[1:], duration=[HOLD] + [STEP] * (len(frames) - 1), loop=1,
                   quality=quality, method=4, alpha_quality=100)
    print(f"{name}.webp", len(frames), "pictures,", (HOLD + STEP * (len(frames) - 1)) / 1000, "s,", (OUT / f"{name}.webp").stat().st_size // 1024, "KB")
cut(fit(source[-1], 1920)).save(OUT / "moss-and-mayhem-still.webp", lossless=True, quality=90, method=6)
print("moss-and-mayhem-still.webp", (OUT / "moss-and-mayhem-still.webp").stat().st_size // 1024, "KB")
