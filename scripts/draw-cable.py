# Prints the SVG paths of a cable between two connectors, for the wiring
# diagrams on the example pages. Run from the docs repository:
#
#   python3 scripts/draw-cable.py --start 174.46,109.5,0 --end 300.5,109.5,180 \
#       --colours yellow,blue,red,black --twist --plug --sag 86.5 --reach 35
#
# --start and --end are x,y,angle in diagram units. The angle is the direction
# the cable leaves the connector, in degrees clockwise from pointing right.
# --colours lists the wires from left to right as seen looking along the cable
# from the start. --twist swaps their order by the end, which a cable between
# two connectors whose pin 1 sits on opposite sides needs. --plug draws a
# Stemma QT plug at each end. Paste the output inside <g class="cable">.

import argparse
import math

parser = argparse.ArgumentParser()
parser.add_argument("--start", required=True)
parser.add_argument("--end", required=True)
parser.add_argument("--colours", required=True)
parser.add_argument("--pitch", type=float, default=5.39)
parser.add_argument("--sag", type=float, default=0)
parser.add_argument("--reach", type=float, default=40)
parser.add_argument("--twist", action="store_true")
parser.add_argument("--plug", action="store_true")
arguments = parser.parse_args()

start_x, start_y, start_angle = (float(v) for v in arguments.start.split(","))
end_x, end_y, end_angle = (float(v) for v in arguments.end.split(","))
colours = arguments.colours.split(",")

# A Stemma QT plug is 3mm long outside the connector and 5mm wide
plug_length, plug_width = 3 * arguments.pitch, 5 * arguments.pitch

if arguments.plug:
    start_x += plug_length * math.cos(math.radians(start_angle))
    start_y += plug_length * math.sin(math.radians(start_angle))
    end_x += plug_length * math.cos(math.radians(end_angle))
    end_y += plug_length * math.sin(math.radians(end_angle))

# Two curves meet at the lowest point of the sag, so the cable leaves each
# connector straight and hangs level at the bottom
middle = ((start_x + end_x) / 2, (start_y + end_y) / 2 + arguments.sag)
across = math.copysign(arguments.reach, end_x - start_x)
curves = [
    ((start_x, start_y), (start_x + arguments.reach * math.cos(math.radians(start_angle)), start_y + arguments.reach * math.sin(math.radians(start_angle))), (middle[0] - across, middle[1]), middle),
    (middle, (middle[0] + across, middle[1]), (end_x + arguments.reach * math.cos(math.radians(end_angle)), end_y + arguments.reach * math.sin(math.radians(end_angle))), (end_x, end_y)),
]

points = []

for index, (p0, p1, p2, p3) in enumerate(curves):
    for step in range(0 if index == 0 else 1, 49):
        t = step / 48
        u = 1 - t
        points.append((
            u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
            u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1],
        ))

lengths = [0.0]

for a, b in zip(points, points[1:]):
    lengths.append(lengths[-1] + math.dist(a, b))

for index, colour in enumerate(colours):
    slot = index - (len(colours) - 1) / 2
    path = []

    for i, (x, y) in enumerate(points):
        before = points[max(i - 1, 0)]
        after = points[min(i + 1, len(points) - 1)]
        tangent_x, tangent_y = after[0] - before[0], after[1] - before[1]
        size = math.hypot(tangent_x, tangent_y)

        # Left of the direction of travel, so the first colour is on the left
        normal_x, normal_y = tangent_y / size, -tangent_x / size
        offset = -slot * arguments.pitch * (math.cos(math.pi * lengths[i] / lengths[-1]) if arguments.twist else 1)
        path.append(f"{x + normal_x * offset:.2f} {y + normal_y * offset:.2f}")

    d = "M" + " L".join(path)
    print(f'        <path class="cable-wire {colour}" d="{d}" />')
    print(f'        <path class="cable-shine" d="{d}" />')

if arguments.plug:
    for x, y, angle in ((start_x, start_y, start_angle), (end_x, end_y, end_angle)):
        back = angle + 180
        centre_x = x + plug_length / 2 * math.cos(math.radians(back))
        centre_y = y + plug_length / 2 * math.sin(math.radians(back))
        print(f'        <rect class="plug" x="{centre_x - plug_length / 2:.2f}" y="{centre_y - plug_width / 2:.2f}" width="{plug_length:.2f}" height="{plug_width:.2f}" transform="rotate({angle:.0f} {centre_x:.2f} {centre_y:.2f})" />')
