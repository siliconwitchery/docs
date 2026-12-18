# Draws the top of an Eagle board file as an SVG in the style of the S2 render,
# for the wiring diagrams on the example pages. Run from the docs repository:
#
#   python3 scripts/draw-eagle-board.py board.brd assets/images/<vendor>-<board>-front.svg --mask black
#
# --mask sets the solder mask colour: black, red, blue or green.
# --housing sets the connector housing colour: cream, as Adafruit uses, or black,
# as SparkFun uses.
# --skip is a regular expression of package names to leave out, such as logos.

import argparse
import math
import re
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

MASKS = {
    "black": ("#1c1b20", "#0d0c0f", "#29282e", "#1a191d"),
    "red": ("#c0262c", "#8e161b", "#d23a3f", "#a11d22"),
    "blue": ("#1f4fa0", "#143670", "#2a5fb6", "#1a428a"),
    "green": ("#1f6b3a", "#124526", "#2a7d47", "#185632"),
}

parser = argparse.ArgumentParser()
parser.add_argument("board")
parser.add_argument("output")
parser.add_argument("--mask", choices=MASKS, default="black")
parser.add_argument("--housing", choices=("cream", "black"), default="cream")
parser.add_argument("--skip", default="LOGO|ADAFRUIT|SFE|SPARKFUN|OSHW|PCBFEAT|STEMMAQT|CREATIVE|FCC|CE_")
arguments = parser.parse_args()

housing_light, housing_middle, housing_dark, housing_lip = {
    "cream": ("#fffef8", "#f1ebda", "#d6ceb6", "#d9d2bd"),
    "black": ("#4a4950", "#2a292f", "#16151a", "#0e0d11"),
}[arguments.housing]
housing_gradient = f'<linearGradient id="housing" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{housing_light}"/><stop offset="0.7" stop-color="{housing_middle}"/><stop offset="1" stop-color="{housing_dark}"/></linearGradient>'

root = ET.parse(arguments.board).getroot()
plain = root.find(".//plain")
skip = re.compile(arguments.skip, re.IGNORECASE)


def number(value):
    return f"{value:.3f}".rstrip("0").rstrip(".")


# Board outline: the dimension layer, chained into one closed path
edges = [wire for wire in plain.iter("wire") if wire.get("layer") == "20"]
xs = [float(wire.get(k)) for wire in edges for k in ("x1", "x2")]
ys = [float(wire.get(k)) for wire in edges for k in ("y1", "y2")]
left, bottom = min(xs), min(ys)
width, height = max(xs) - left, max(ys) - bottom


def to_svg(x, y):
    return x - left, height - (y - bottom)


remaining = edges[:]
first = remaining.pop(0)
start = (float(first.get("x1")), float(first.get("y1")))
outline = f"M{number(to_svg(*start)[0])} {number(to_svg(*start)[1])}"
current = first

while True:
    x1, y1, x2, y2 = (float(current.get(k)) for k in ("x1", "y1", "x2", "y2"))
    curve = float(current.get("curve", 0))
    end = to_svg(x2, y2)

    if curve:
        chord = math.dist((x1, y1), (x2, y2))
        radius = chord / (2 * math.sin(math.radians(abs(curve)) / 2))
        large = 1 if abs(curve) > 180 else 0
        sweep = 0 if curve > 0 else 1
        outline += f" A{number(radius)} {number(radius)} 0 {large} {sweep} {number(end[0])} {number(end[1])}"
    else:
        outline += f" L{number(end[0])} {number(end[1])}"

    following = None

    for wire in remaining:
        if math.dist((float(wire.get("x1")), float(wire.get("y1"))), (x2, y2)) < 0.01:
            following = wire
            break

        if math.dist((float(wire.get("x2")), float(wire.get("y2"))), (x2, y2)) < 0.01:
            following = wire
            for a, b in (("x1", "x2"), ("y1", "y2")):
                value = wire.get(a)
                wire.set(a, wire.get(b))
                wire.set(b, value)
            if wire.get("curve"):
                wire.set("curve", str(-float(wire.get("curve"))))
            break

    if following is None:
        break

    remaining.remove(following)
    current = following

outline += " Z"

packages = {}

for library in root.iter("library"):
    for package in library.iter("package"):
        packages[(library.get("name"), package.get("name"))] = package

copper = []
exposed = []
silk = []
bodies = []
holes = []

# Copper under the solder mask
for signal in root.iter("signal"):
    for wire in signal.iter("wire"):
        if wire.get("layer") != "1":
            continue

        x1, y1 = to_svg(float(wire.get("x1")), float(wire.get("y1")))
        x2, y2 = to_svg(float(wire.get("x2")), float(wire.get("y2")))
        copper.append(f'<line x1="{number(x1)}" y1="{number(y1)}" x2="{number(x2)}" y2="{number(y2)}" stroke-width="{number(float(wire.get("width")))}"/>')

    for polygon in signal.iter("polygon"):
        if polygon.get("layer") != "1":
            continue

        points = " ".join(",".join(number(v) for v in to_svg(float(vertex.get("x")), float(vertex.get("y")))) for vertex in polygon.iter("vertex"))
        copper.append(f'<polygon points="{points}" fill="url(#trace)" stroke="none"/>')

    for via in signal.iter("via"):
        x, y = to_svg(float(via.get("x")), float(via.get("y")))
        drill = float(via.get("drill"))
        copper.append(f'<circle cx="{number(x)}" cy="{number(y)}" r="{number(float(via.get("diameter") or drill + 0.4) / 2)}" fill="url(#trace)" stroke="none"/>')
        copper.append(f'<circle cx="{number(x)}" cy="{number(y)}" r="{number(drill / 2)}" fill="#050506" stroke="none"/>')

for hole in plain.iter("hole"):
    x, y = to_svg(float(hole.get("x")), float(hole.get("y")))
    holes.append((x, y, float(hole.get("drill")) / 2))

# Parts on the top side, each drawn in its package's own coordinates. A part on
# the bottom side shows only its holes and through-hole pads.
for element in root.iter("element"):
    rotation = element.get("rot", "R0")
    package = packages.get((element.get("library"), element.get("package")))

    if package is None or skip.search(element.get("package")):
        continue

    mirrored = rotation.startswith("M")
    angle = math.radians(float(rotation.lstrip("SMR") or 0))
    origin_x, origin_y = to_svg(float(element.get("x")), float(element.get("y")))
    group = f'<g transform="translate({number(origin_x)} {number(origin_y)}) rotate({number(-math.degrees(angle))}) scale(1 -1)">'

    def place(x, y):
        x = -x if mirrored else x
        global_x = float(element.get("x")) + x * math.cos(angle) - y * math.sin(angle)
        global_y = float(element.get("y")) + x * math.sin(angle) + y * math.cos(angle)
        return to_svg(global_x, global_y)

    pads = [] if mirrored else [pad for pad in package.iter("smd") if pad.get("layer") == "1"]
    pad_shapes = []

    for pad in pads:
        x, y = float(pad.get("x")), float(pad.get("y"))
        pad_width, pad_height = float(pad.get("dx")), float(pad.get("dy"))

        if pad.get("rot", "R0") in ("R90", "R270"):
            pad_width, pad_height = pad_height, pad_width

        if pad.get("roundness") == "100":
            pad_shapes.append(f'<circle cx="{number(x)}" cy="{number(y)}" r="{number(pad_width / 2 + 0.35)}" fill="url(#mask-trace)"/>')
            pad_shapes.append(f'<circle cx="{number(x)}" cy="{number(y)}" r="{number(pad_width / 2)}" fill="url(#gold)"/>')
        else:
            pad_shapes.append(f'<rect x="{number(x - pad_width / 2)}" y="{number(y - pad_height / 2)}" width="{number(pad_width)}" height="{number(pad_height)}" fill="url(#gold)"/>')

    exposed.append(group + "".join(pad_shapes) + "</g>")

    for pad in package.iter("pad"):
        x, y = place(float(pad.get("x")), float(pad.get("y")))
        drill = float(pad.get("drill"))
        diameter = float(pad.get("diameter") or drill * 1.6)

        if "MOUNT" in element.get("package").upper():
            diameter = max(diameter, drill + 1.1)

        exposed.append(f'<circle cx="{number(x)}" cy="{number(y)}" r="{number(diameter / 2)}" fill="url(#gold)"/>')
        holes.append((x, y, drill / 2))

    for hole in package.iter("hole"):
        x, y = place(float(hole.get("x")), float(hole.get("y")))
        holes.append((x, y, float(hole.get("drill")) / 2))

    if mirrored:
        continue

    for wire in package.iter("wire"):
        if wire.get("layer") != "21":
            continue

        x1, y1 = place(float(wire.get("x1")), float(wire.get("y1")))
        x2, y2 = place(float(wire.get("x2")), float(wire.get("y2")))
        silk.append(f'<line x1="{number(x1)}" y1="{number(y1)}" x2="{number(x2)}" y2="{number(y2)}" stroke-width="{number(max(float(wire.get("width")), 0.127))}"/>')

    for rectangle in package.iter("rectangle"):
        if rectangle.get("layer") != "21":
            continue

        x1, y1, x2, y2 = (float(rectangle.get(k)) for k in ("x1", "y1", "x2", "y2"))
        corners = " ".join(",".join(number(v) for v in place(x, y)) for x, y in ((x1, y1), (x2, y1), (x2, y2), (x1, y2)))
        silk.append(f'<polygon points="{corners}" fill="#f4f1ea" stroke="none"/>')

    for circle in package.iter("circle"):
        if circle.get("layer") != "21" or "MOUNT" in element.get("package").upper():
            continue

        x, y = place(float(circle.get("x")), float(circle.get("y")))
        silk.append(f'<circle cx="{number(x)}" cy="{number(y)}" r="{number(float(circle.get("radius")))}" fill="none" stroke-width="{number(float(circle.get("width")) or 0.15)}"/>')

    if not pads:
        continue

    name = element.get("package").upper()
    pad_xs = [float(pad.get("x")) for pad in pads]
    pad_ys = [float(pad.get("y")) for pad in pads]
    span_x, span_y = max(pad_xs) - min(pad_xs), max(pad_ys) - min(pad_ys)
    centre_x, centre_y = (max(pad_xs) + min(pad_xs)) / 2, (max(pad_ys) + min(pad_ys)) / 2

    if re.search(r"JST_SH|JST0\d_1MM|1X0\d_1MM_RA", name):
        # Side-entry JST SH, as Adafruit and SparkFun place it: numbered signal
        # pads at the back, mounting pads towards the opening at the front
        signal_pads = [pad for pad in pads if pad.get("name", "").isdigit()]
        mount_pads = [pad for pad in pads if not pad.get("name", "").isdigit()]
        lead_y = float(signal_pads[0].get("y"))
        lead_xs = [float(pad.get("x")) for pad in signal_pads]
        mount_y = float(mount_pads[0].get("y"))
        toward_back = 1 if lead_y > mount_y else -1
        back = lead_y - toward_back * 0.35
        front = back - toward_back * 4.25
        housing_x = (max(lead_xs) + min(lead_xs)) / 2
        housing_width = max(lead_xs) - min(lead_xs) + 3.0
        lip = front + toward_back * 0.25
        bodies.append(group
                      + "".join(f'<rect x="{number(x - 0.15)}" y="{number(min(back, lead_y + toward_back * 0.4))}" width="0.3" height="{number(abs(lead_y + toward_back * 0.4 - back))}" fill="url(#silver)"/>' for x in lead_xs)
                      + "".join(f'<rect x="{number(x - 0.25)}" y="{number(mount_y - 0.9)}" width="0.5" height="1.8" fill="url(#silver)"/>' for x in (housing_x - housing_width / 2 - 0.1, housing_x + housing_width / 2 - 0.4))
                      + f'<rect x="{number(housing_x - housing_width / 2)}" y="{number(min(front, back))}" width="{number(housing_width)}" height="4.25" rx="0.15" fill="url(#housing)"/>'
                      + f'<rect x="{number(housing_x - housing_width / 2 + 0.35)}" y="{number(lip - 0.25)}" width="{number(housing_width - 0.7)}" height="0.5" rx="0.08" fill="{housing_lip}"/>'
                      + "</g>")
    elif len(pads) == 2 and re.search(r"0201|0402|0603|0805|1206|1210|LED", name):
        # Chip passive or LED: two end terminations, the axis along the pads
        horizontal = span_x >= span_y
        length = (span_x if horizontal else span_y) + 0.7
        thickness = max(float(pads[0].get("dy" if horizontal else "dx")) * 0.8, 0.5)
        is_resistor = element.get("value", "").upper().endswith(("K", "R", "M", "OHM")) or element.get("name", "").startswith("R")
        is_led = "LED" in name or element.get("name", "").startswith("D")
        fill = "#e9eedb" if is_led else "url(#black)" if is_resistor else "url(#tan)"
        end = length * 0.2
        body_width, body_height = (length, thickness) if horizontal else (thickness, length)
        caps = [(centre_x - length / 2 + end / 2, centre_y), (centre_x + length / 2 - end / 2, centre_y)] if horizontal else [(centre_x, centre_y - length / 2 + end / 2), (centre_x, centre_y + length / 2 - end / 2)]
        cap_width, cap_height = (end, thickness) if horizontal else (thickness, end)
        bodies.append(group
                      + f'<rect x="{number(centre_x - body_width / 2)}" y="{number(centre_y - body_height / 2)}" width="{number(body_width)}" height="{number(body_height)}" rx="0.08" fill="{fill}"/>'
                      + "".join(f'<rect x="{number(x - cap_width / 2)}" y="{number(y - cap_height / 2)}" width="{number(cap_width)}" height="{number(cap_height)}" rx="0.06" fill="url(#silver)"/>' for x, y in caps)
                      + "</g>")
    elif len(pads) >= 2:
        # Any other part. A part with two rows or two columns of pads has gull-wing
        # leads, so its body sits between the rows and its leads reach the pads.
        # Any other part, such as a QFN or an LGA, covers its pads. A sensor under
        # a metal lid gets a lid.
        lidded = re.search(r"LGA|BMX|BME|BMP|SHT|VL53|LID", name) is not None
        rows = len({round(y, 2) for y in pad_ys}) == 2 and len({round(x, 2) for x in pad_xs}) != 2
        columns = len({round(x, 2) for x in pad_xs}) == 2 and len({round(y, 2) for y in pad_ys}) != 2
        pad_depth = min(float(pad.get("dy" if rows else "dx")) for pad in pads)
        leads = ""

        if lidded or not (rows or columns):
            body_width, body_height = span_x + 0.3, span_y + 0.6
        elif rows:
            body_width, body_height = span_x + 1.0, max(span_y - pad_depth, 0.8)
            leads = "".join(f'<rect x="{number(float(pad.get("x")) - 0.15)}" y="{number(min(float(pad.get("y")), centre_y))}" width="0.3" height="{number(abs(float(pad.get("y")) - centre_y))}" fill="url(#silver)"/>' for pad in pads)
        else:
            body_width, body_height = max(span_x - pad_depth, 0.8), span_y + 1.0
            leads = "".join(f'<rect x="{number(min(float(pad.get("x")), centre_x))}" y="{number(float(pad.get("y")) - 0.15)}" width="{number(abs(float(pad.get("x")) - centre_x))}" height="0.3" fill="url(#silver)"/>' for pad in pads)

        bodies.append(group + leads
                      + f'<rect x="{number(centre_x - body_width / 2)}" y="{number(centre_y - body_height / 2)}" width="{number(body_width)}" height="{number(body_height)}" rx="0.1" fill="{"url(#lid)" if lidded else "url(#black)"}"/>'
                      + ('<circle cx="{0}" cy="{1}" r="0.18" fill="#1a1a1d"/>'.format(number(centre_x - body_width / 4), number(centre_y + body_height / 4)) if lidded else "")
                      + "</g>")

# Silkscreen text on the board. Adafruit keeps some of it on layer 172
texts = []

for text in plain.iter("text"):
    if text.get("layer") not in ("21", "172") or not text.text:
        continue

    x, y = to_svg(float(text.get("x")), float(text.get("y")))
    font_size = float(text.get("size")) / 0.72
    rotation = text.get("rot", "R0")
    turn = float(rotation.lstrip("SMR") or 0)

    # Eagle turns text that would read upside down, unless it is marked to spin
    if "S" not in rotation and 90 < turn <= 270:
        turn -= 180

    anchor = ' text-anchor="middle"' if text.get("align") == "center" else ""
    lines = text.text.split("\n")
    first = -(len(lines) - 1) / 2 if text.get("align") == "center" else 0
    spans = "".join(f'<tspan x="{number(x)}" dy="{number(font_size * 1.15 if i else (first * font_size * 1.15))}"{" dominant-baseline=\"central\"" if anchor else ""}>{escape(line)}</tspan>' for i, line in enumerate(lines))
    texts.append(f'<text x="{number(x)}" y="{number(y)}" font-size="{number(font_size)}" transform="rotate({number(-turn)} {number(x)} {number(y)})"{anchor}>{spans}</text>')

hole_mask = "".join(f'<circle cx="{number(x)}" cy="{number(y)}" r="{number(radius)}" fill="black"/>' for x, y, radius in holes)
mask_light, mask_dark, trace_light, trace_dark = MASKS[arguments.mask]

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {number(width)} {number(height)}" width="{number(width)}mm" height="{number(height)}mm">
<defs>
<linearGradient id="mask" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{mask_light}"/><stop offset="1" stop-color="{mask_dark}"/></linearGradient>
<linearGradient id="trace" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{number(width)}" y2="{number(height)}"><stop offset="0" stop-color="{trace_light}"/><stop offset="1" stop-color="{trace_dark}"/></linearGradient>
<linearGradient id="mask-trace" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{mask_dark}"/><stop offset="1" stop-color="{mask_dark}"/></linearGradient>
<linearGradient id="gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f3d58e"/><stop offset="0.5" stop-color="#d4a955"/><stop offset="1" stop-color="#a87b33"/></linearGradient>
<linearGradient id="silver" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f2f2f4"/><stop offset="0.6" stop-color="#b9b9bf"/><stop offset="1" stop-color="#85858c"/></linearGradient>
<linearGradient id="lid" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ececee"/><stop offset="1" stop-color="#b2b2b8"/></linearGradient>
<linearGradient id="black" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a393f"/><stop offset="1" stop-color="#151418"/></linearGradient>
<linearGradient id="tan" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d9bd8f"/><stop offset="1" stop-color="#9c7f55"/></linearGradient>
{housing_gradient}
<radialGradient id="sheen" cx="0.25" cy="0.15" r="0.9"><stop offset="0" stop-color="#ffffff" stop-opacity="0.07"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></radialGradient>
<clipPath id="board"><path d="{outline}"/></clipPath>
<mask id="holes" maskUnits="userSpaceOnUse" x="0" y="0" width="{number(width)}" height="{number(height)}"><rect width="{number(width)}" height="{number(height)}" fill="white"/>{hole_mask}</mask>
</defs>
<g mask="url(#holes)" clip-path="url(#board)">
<path d="{outline}" fill="url(#mask)"/>
<g stroke="url(#trace)" stroke-linecap="round" fill="none">{"".join(copper)}</g>
{"".join(exposed)}
<g stroke="#f4f1ea" stroke-linecap="round">{"".join(silk)}</g>
<g fill="#f4f1ea" font-family="Arial, Helvetica, sans-serif" font-weight="700">{"".join(texts)}</g>
{"".join(bodies)}
<path d="{outline}" fill="url(#sheen)"/>
<path d="{outline}" fill="none" stroke="#3a3840" stroke-width="0.12"/>
</g>
</svg>
'''

with open(arguments.output, "w") as output:
    output.write(svg)

print(arguments.output, f"{number(width)} x {number(height)} mm")
