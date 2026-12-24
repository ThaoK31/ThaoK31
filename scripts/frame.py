"""The frame that every screen of this profile shares, whatever its size: a soft shadow, a thin gray edge that reads on white and on
black, then a dark bezel. The canvas stays transparent and takes the color of the page of GitHub."""
from PIL import Image, ImageDraw, ImageFilter

EDGE, BEZEL = (126, 132, 142), (8, 9, 11)


def rounded(size, radius):
    """A mask with round corners, drawn four times larger, then reduced, for a clean edge."""
    mask = Image.new("L", (size[0] * 4, size[1] * 4), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size[0] * 4 - 1, size[1] * 4 - 1), radius * 4, fill=255)
    return mask.resize(size, Image.LANCZOS)


def place(canvas, picture, x, y, bezel, radius):
    """Frame a picture and lay it on the canvas. x and y are those of the frame, radius that of the corners of the picture."""
    size = (picture.width + 2 * bezel, picture.height + 2 * bezel)
    shadow = Image.new("L", canvas.size, 0)
    shadow.paste(rounded(size, radius + bezel).point(lambda value: value * 62 // 255), (x, y + 18))
    canvas.alpha_composite(Image.merge("RGBA", (*[Image.new("L", canvas.size, 0)] * 3, shadow.filter(ImageFilter.GaussianBlur(20)))))
    for color, inset in ((EDGE, 0), (BEZEL, 3)):
        part = (size[0] - 2 * inset, size[1] - 2 * inset)
        body = Image.new("RGBA", part, (*color, 0))
        body.putalpha(rounded(part, radius + bezel - inset))
        canvas.alpha_composite(body, (x + inset, y + inset))
    face = picture.convert("RGBA")
    face.putalpha(rounded(picture.size, radius))
    canvas.alpha_composite(face, (x + bezel, y + bezel))
