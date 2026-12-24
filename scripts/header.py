"""The header of the GitHub profile, set on the page of GitHub itself, without a card: the name, the role, and one ground line
that crosses both projects. On the left it is the elevation curve of Sport Extract, smooth; it breaks into larger and larger
pixels and ends as the ground of Moss & Mayhem, with a finish flag on the summit. It draws itself once, in less than five
seconds, then holds; nothing moves for a reader who asks for less motion. One file per theme of GitHub, in its own colors.
Under 500 px wide the text grows, so that a phone can read it. Barlow (OFL) embedded, no request to a third party.
Usage: python header.py <fonts dir> <out dir>"""
import base64
import sys
from pathlib import Path

FONTS, OUT = Path(sys.argv[1]), Path(sys.argv[2])
W, H = 846, 252
THEMES = {
    "dark": {"text": "#E6EDF3", "muted": "#9198A1", "app": (145, 214, 241), "game": (112, 190, 92), "fill": 0.30,
             "leaf": "#6FBE5B", "leaf_dark": "#3F8F4B", "pink": "#F28CB4", "pink_dark": "#C9588A", "wood": "#A9713F"},
    "light": {"text": "#1F2328", "muted": "#59636E", "app": (38, 132, 176), "game": (70, 150, 62), "fill": 0.26,
              "leaf": "#5DAE4B", "leaf_dark": "#2F7A3C", "pink": "#EE7BA8", "pink_dark": "#B9487A", "wood": "#8A5A30"},
}
# The profile, left to right: a low plain under the name, a hill, a pass, the summit, a second top, the way down.
PROFILE = [(0, 222), (70, 214), (150, 224), (235, 212), (322, 219), (416, 176), (480, 191), (544, 150), (630, 76), (684, 112),
           (718, 124), (766, 100), (814, 138), (846, 152)]
# Where the curve turns into pixels, and how large they are.
SMOOTH_END = 420
ZONES = [(420, 456, 3), (456, 510, 6), (510, 846, 8)]
GROUND = 176  # the height from which the gradient under the smooth curve fades
# The ground of the pixels fades out through the four classic patterns of pixel art: full, three in four, checkerboard, one in four.
PATTERN = [[0, 2], [3, 1]]
TREE = [" aaa ", "aaaaa", "aabaa", "babab", " bbb ", "  w  ", "  w  "]
PINE = ["  a  ", " aba ", " aab ", "aabab", "ababb", "  w  "]


def slopes(points):
    """The tangents of a monotone cubic (Fritsch and Carlson): a curve without bumps that the profile does not have."""
    delta = [(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(points, points[1:])]
    return [delta[0]] + [0 if p * n <= 0 else 2 * p * n / (p + n) for p, n in zip(delta, delta[1:])] + [delta[-1]]


TANGENTS = slopes(PROFILE)


def height(x):
    for i, ((xa, ya), (xb, yb)) in enumerate(zip(PROFILE, PROFILE[1:])):
        if x <= xb:
            h, t = xb - xa, (x - xa) / (xb - xa)
            return ((1 + 2 * t) * (1 - t) ** 2 * ya + t * (1 - t) ** 2 * h * TANGENTS[i]
                    + t * t * (3 - 2 * t) * yb + t * t * (t - 1) * h * TANGENTS[i + 1])
    return PROFILE[-1][1]


def columns():
    """The columns of pixels: left edge, width, size, top edge (on the grid of its zone, counted from the bottom)."""
    out = []
    for start, end, size in ZONES:
        for x in range(start, end, size):
            out.append((x, min(size, end - x), size, H - round((H - height(x + size / 2)) / size) * size))
    return out


def cell(x, y, w, h=None):
    return f"M{x} {y}h{w}v{h or w}h-{w}z"


def sprite(rows, colors, x, bottom, size):
    """A drawing made of letters, its foot on the ground; one path per color."""
    paths = {}
    for r, row in enumerate(rows):
        for c, letter in enumerate(row):
            if letter != " ":
                paths.setdefault(letter, []).append(cell(x + c * size, bottom - (len(rows) - r) * size, size))
    return "".join(f'<path fill="{colors[letter]}" d="{"".join(d)}"/>' for letter, d in paths.items())


def mix(a, b, t):
    return "#" + "".join(f"{round(p + (q - p) * t):02X}" for p, q in zip(a, b))


def font(name):
    return base64.b64encode((FONTS / name).read_bytes()).decode()


COLUMNS = columns()
trace = "M" + " L".join(f"{x} {height(x):.1f}" for x in range(0, SMOOTH_END + 1, 3))
DRAW, STEP = 1.5, 1.35 / len(COLUMNS)
faces = "\n".join(f'@font-face {{ font-family: "{family}"; font-weight: {weight}; src: url(data:font/woff2;base64,{font(name)}) format("woff2"); }}'
                  for family, weight, name in (("Barlow Semi Condensed", 600, "barlow-semi-condensed-600.woff2"), ("Barlow", 400, "barlow-400.woff2")))

for theme, c in THEMES.items():
    ground = []
    for i, (x, width, size, top) in enumerate(COLUMNS):
        after = COLUMNS[i + 1][3] if i + 1 < len(COLUMNS) else top
        before = COLUMNS[i - 1][3] if i else top
        # The line: the top pixel of the column, and those that close the step with the lower neighbor.
        low = max(top + size, min(max(before, after), H))
        line = cell(x, top, width, low - top)
        # The ground below fades out by an ordered dithering, as pixel art does, where the curve has a smooth gradient.
        # The first pixels follow that gradient, so that no seam shows; the hills then fade from their own line, by bands.
        dots = []
        for y in range(low, H, size):
            near, own = 1.05 - (y - GROUND) / (H - GROUND), 1.25 - (y - low) // (2 * size) / 4
            share = near if size == 3 else own if size == 8 else (near + own) / 2
            if (PATTERN[(H - y) // size % 2][i % 2] + 0.5) / 4 < share:
                dots.append(cell(x, y, width, size))
        tint = mix(c["app"], c["game"], min(1, max(0, (x - SMOOTH_END) / 130)))
        delay = f'style="animation-delay:{DRAW + i * STEP:.2f}s"'
        ground.append(f'<g class="k" {delay}><path fill="{tint}" fill-opacity="{c["fill"]}" d="{"".join(dots)}"/>'
                      f'<path fill="{c["text"]}" d="{line}"/></g>')

    def on_ground(column, rows, colors):
        """A tree whose trunk stands on this column, planted once the ground has passed under it."""
        x, _, size, top = COLUMNS[column]
        return (f'<g class="k" style="animation-delay:{DRAW + (column + 3) * STEP + 0.1:.2f}s">'
                f'{sprite(rows, colors, x - 2 * size, top, size)}</g>')

    big = [i for i, column in enumerate(COLUMNS) if column[2] == 8]
    leaf = {"a": c["leaf"], "b": c["leaf_dark"], "w": c["wood"]}
    pink = {"a": c["pink"], "b": c["pink_dark"], "w": c["wood"]}
    trees = on_ground(big[5], PINE, leaf) + on_ground(big[25], TREE, pink) + on_ground(big[37], PINE, leaf)
    summit = [column for column in COLUMNS if column[3] == min(COLUMNS[i][3] for i in big)]
    fx, _, s, ftop = summit[(len(summit) - 1) // 2]
    pole = cell(fx, ftop - 8 * s, s, 8 * s)
    rest, fold = ("".join(cell(fx + (col + 1) * s, ftop + (row - 8 + wave[col]) * s, s)
                          for col in range(5) for row in range(4) if (col + row) % 2 == 0)
                  for wave in ((0, 0, 0, 0, 0), (0, 0, 1, 1, 0)))  # two drawings of the same flag, one with a fold
    late = DRAW + len(COLUMNS) * STEP + 0.15
    delay = f'style="animation-delay:{late:.2f}s" fill="{c["text"]}"'
    flag = f'<path class="k" {delay} d="{pole}"/><g class="k" {delay}><path class="rest" {delay} d="{rest}"/><path class="fold" {delay} d="{fold}"/></g>'

    app = "rgb({},{},{})".format(*c["app"])
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">
<title>Lucas Remery, full-stack developer. I design, build and run web apps.</title>
<style>
{faces}
.name {{ font: 600 82px "Barlow Semi Condensed", "Arial Narrow", sans-serif; fill: {c["text"]}; }}
.role, .line {{ font: 400 25px "Barlow", Arial, sans-serif; fill: {c["muted"]}; }}
.role {{ fill: {c["text"]}; }}
.trace {{ fill: none; stroke: {c["text"]}; stroke-width: 3; stroke-linejoin: round; stroke-linecap: round; stroke-dasharray: 1;
  animation: draw {DRAW}s cubic-bezier(.5, 0, .7, 1) both; }}
.under {{ animation: appear .9s ease-out .7s both; }}
.k {{ animation: appear .01s linear both; }}
.fold {{ opacity: 0; animation: wave .5s steps(1) 3; }}
.rest {{ animation: still .5s steps(1) 3; }}
@keyframes draw {{ from {{ stroke-dashoffset: 1; }} to {{ stroke-dashoffset: 0; }} }}
@keyframes appear {{ from {{ opacity: 0; }} }}
@keyframes wave {{ 0% {{ opacity: 0; }} 50% {{ opacity: 1; }} }}
@keyframes still {{ 0% {{ opacity: 1; }} 50% {{ opacity: 0; }} }}
@media (max-width: 500px) {{ .name {{ font-size: 96px; }} .role {{ font-size: 40px; transform: translateY(20px); }} .line {{ display: none; }} }}
@media (prefers-reduced-motion: reduce) {{ .trace, .under, .k, .fold, .rest {{ animation: none; }} }}
</style>
<defs><linearGradient id="g" x1="0" y1="176" x2="0" y2="{H}" gradientUnits="userSpaceOnUse"><stop stop-color="{app}" stop-opacity="{c["fill"] + 0.06:.2f}"/><stop offset="1" stop-color="{app}" stop-opacity="0"/></linearGradient></defs>
<path class="under" fill="url(#g)" d="{trace} V{H} H0z"/>
<path class="trace" pathLength="1" d="{trace}"/>
<g shape-rendering="crispEdges">{"".join(ground)}{trees}{flag}</g>
<text class="name" x="-3" y="80">Lucas Remery</text>
<text class="role" x="0" y="122">Full-stack developer</text>
<text class="line" x="0" y="154">I design, build and run web apps.</text>
</svg>'''
    (OUT / f"header-{theme}.svg").write_text(svg, encoding="utf-8")
    print(f"header-{theme}.svg", len(svg) // 1024, "KB,", f"still after {late + 1.5:.1f} s")
