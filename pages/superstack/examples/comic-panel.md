---
title: Comic panel
parent: S2 examples
grand_parent: "S2 & Superstack"
description: Draw a comic book POW! panel on a Pimoroni Inky Impression 7.3-inch Spectra 6 e-paper display from the S2 Module over SPI, with wiring and Lua code.
image: /assets/images/s2-module-annotated-masthead.png
nav_order: 9
---

# Draw a comic panel on an e-paper display
{: .no_toc }

---

This example draws a comic book panel on a Pimoroni Inky Impression 7.3" e-paper display. A red "POW!" sits on a spiky red and yellow explosion, with black speed lines and blue halftone dots behind it. The explosion's spikes and speed lines change every time the code runs.

An e-paper display keeps its picture without power, so an S2 can drive a sign or a notice board that changes a few times a day.

---

## Contents
{: .no_toc}

1. TOC
{:toc}

---

## What you need

- An S2 Module paired with a fleet. [Get started](/pages/s2-superstack) pairs one.
- A [Pimoroni Inky Impression 7.3" (2025 Edition)](https://www.digikey.com/en/products/detail/pimoroni-ltd/PIM773/30814213), an 800 × 480 pixel Spectra 6 e-paper display in six colours. Pimoroni publishes its [schematic](https://cdn.shopify.com/s/files/1/0174/1800/files/inky_impression_73_spectra_schematic.pdf?v=1745854872) and a [dimensional drawing](https://cdn.shopify.com/s/files/1/0174/1800/files/inky-impression-7-drawing.png?v=1781267582).
- Two [Adafruit STEMMA QT / Qwiic JST SH 4-pin to Premium Male Headers cables](https://www.digikey.com/en/products/detail/adafruit-industries-llc/4209/10230003), or other Stemma QT or Qwiic cables that end in male jumper pins.
- A male-to-male jumper wire.

---

## Connect the display

The display's 40-pin header is on its back, and its pins are numbered as on a Raspberry Pi. Lay the display face down with the header at the top left. Pin 1 is at the header's right end, in the row further from the board's edge. That row holds the odd-numbered pins, and the row along the edge holds the even-numbered pins.

Plug one cable into **PORTA** and the other into **PORTB** on the S2. Push each cable's pins into the header as the table shows. Then connect header pin 13 to pin 17 with the jumper wire.

{% include diagrams/s2-examples-comic-panel-wiring.svg title="Comic panel wiring. The diagram shows only the header corner of the Inky Impression's back, turned so that the board's top edge faces the S2. A Stemma QT to male header cable in S2 PORTA connects pin 3 A0, blue, to display header pin 23 SCLK, and pin 4 A1, yellow, to header pin 24 CS. Its black and red wires are unconnected. A second cable in PORTB connects pin 1 GND, black, to header pin 6 GND, pin 2 VOUT1, red, to header pin 1 3V3, pin 3 B0, blue, to header pin 15 DC, and pin 4 B1, yellow, to header pin 19 MOSI. A green jumper wire connects header pin 13 RESET to pin 17 3V3. A callout marks header pin 1, at the header's end nearest the bottom of the diagram, in the row further from the board's edge." %}

| S2 port | S2 pin | S2 signal | Cable wire | Display header pin | Display signal |
| --- | --- | --- | --- | --- | --- |
| PORTA | 3 | A0 | Blue | 23 | SCLK |
| PORTA | 4 | A1 | Yellow | 24 | CS |
| PORTB | 1 | GND | Black | 6 | GND |
| PORTB | 2 | V<sub>OUT1</sub> | Red | 1 | 3V3 |
| PORTB | 3 | B0 | Blue | 15 | DC |
| PORTB | 4 | B1 | Yellow | 19 | MOSI |

The jumper wire ties header pin 13, RESET, to pin 17, 3V3, so the display resets whenever its power comes on.

Leave the PORTA cable's black and red wires unconnected. Keep their pins from touching anything, because the red wire carries the port's power. Leave header pin 11, BUSY, unconnected as well.

---

## Upload the code

Save this code as `main.lua` and upload it with `superstack dev <imei> main.lua`.

```lua
-- Comic book panel. Draws a "POW!" on a spiky explosion, with speed lines and
-- Ben-Day dots, on a Pimoroni Inky Impression 7.3" Spectra 6 e-paper display.
-- The explosion's spikes change with every run.
--
-- Wiring, by the display's 40 pin header: CS (pin 24) to A1, SCLK (pin 23) to
-- A0, DC (pin 15) to B0, MOSI (pin 19) to B1, 3V3 (pin 1) to a port's VOUT and
-- GND (pin 6) to GND. RESET (pin 13) is tied to the display's 3V3 and BUSY
-- (pin 11) is not connected.
--
-- The command sequence follows Pimoroni's inky library (inky_e673.py)

local DC_PIN = "B0"

local SPI = {
    sclk_pin = "A0",
    mosi_pin = "B1",
    miso_pin = "F0", -- not wired. The display is write only
    cs_pin = "A1",
    frequency = 8000,
}

local SPI_HOLD_CS = { hold_cs = true }

for key, value in pairs(SPI) do
    SPI_HOLD_CS[key] = value
end

-- Controller color codes. Code 4 is not a color
local BLACK, WHITE, YELLOW, RED, BLUE = 0, 1, 2, 3, 5

local CENTER_X, CENTER_Y = 400, 240
local SPIKES = 16
local SPIKE_ANGLE = 2 * math.pi / SPIKES

local TEXT_UNIT = 22 -- pixels per glyph unit. Glyphs are 4 units tall
local TEXT_WIDTH = 12.6
local TEXT_TILT = -0.14 -- radians, sloping down to the right
local STROKE = 0.45 -- glyph units either side of a stroke's center line
local OUTLINE = 0.2
local SHADOW = 0.3

local function command(code, parameters)
    device.digital.set_output(DC_PIN, false)

    if parameters == nil then
        device.spi.write(string.char(code), SPI)
        return
    end

    device.spi.write(string.char(code), SPI_HOLD_CS)
    device.digital.set_output(DC_PIN, true)
    device.spi.write(parameters, SPI)
end

-- The radius of a star with valleys between spike tips, at an angle. Tips sit
-- at whole multiples of SPIKE_ANGLE plus the offset, valleys halfway between
local function star_radius(angle, valley, tips, offset)
    local position = (angle - offset) / SPIKE_ANGLE % SPIKES
    local spike = math.floor(position)
    local fraction = position - spike
    local tip = tips[spike + 1]

    if fraction < 0.5 then
        return tip + (valley - tip) * fraction * 2
    end

    return valley + (tips[(spike + 1) % SPIKES + 1] - valley) * (fraction - 0.5) * 2
end

-- Distance in glyph units from a point to the nearest stroke of "POW!"
local glyphs = {}

local function stroke_distance(u, v)
    local nearest = math.huge

    for _, glyph in ipairs(glyphs) do
        if u > glyph.left - 1 and u < glyph.right + 1 then
            for _, segment in ipairs(glyph.segments) do
                local ax, ay, bx, by = segment[1], segment[2], segment[3], segment[4]
                local dx, dy = bx - ax, by - ay
                local length_squared = dx * dx + dy * dy
                local t = 0

                if length_squared > 0 then
                    t = math.max(0, math.min(1, ((u - ax) * dx + (v - ay) * dy) / length_squared))
                end

                local px, py = ax + t * dx - u, ay + t * dy - v

                nearest = math.min(nearest, math.sqrt(px * px + py * py))
            end
        end
    end

    return nearest
end

-- Each glyph is a list of polylines in units, 4 tall, placed at its offset
local glyph_shapes = {
    { offset = 0, lines = {
        { 0, 4, 0, 0, 1.9, 0, 2.6, 0.5, 2.6, 1.6, 1.9, 2.1, 0, 2.1 }, -- P
    } },
    { offset = 3.8, lines = {
        { 0.6, 0, 2.0, 0, 2.6, 0.7, 2.6, 3.3, 2.0, 4, 0.6, 4, 0, 3.3, 0, 0.7, 0.6, 0 }, -- O
    } },
    { offset = 7.6, lines = {
        { 0, 0, 0.75, 4, 1.6, 1.4, 2.45, 4, 3.2, 0 }, -- W
    } },
    { offset = 12.3, lines = {
        { 0, 0, 0, 2.7 }, -- !
        { 0, 4, 0, 4 },
    } },
}

for _, shape in ipairs(glyph_shapes) do
    local glyph = { left = math.huge, right = -math.huge, segments = {} }

    for _, line in ipairs(shape.lines) do
        for index = 1, #line - 2, 2 do
            local ax, bx = line[index] + shape.offset, line[index + 2] + shape.offset

            table.insert(glyph.segments, { ax, line[index + 1], bx, line[index + 3] })
            glyph.left = math.min(glyph.left, ax, bx)
            glyph.right = math.max(glyph.right, ax, bx)
        end
    end

    table.insert(glyphs, glyph)
end

-- Outer red burst and inner yellow burst, with spike lengths jittered so every
-- run explodes differently
local outer_tips = {}
local inner_tips = {}

for spike = 1, SPIKES do
    outer_tips[spike] = math.random(270, 330)
    inner_tips[spike] = math.random(215, 250)
end

-- Speed lines start at a random distance beyond the burst
local speed_line_starts = {}

for line = 1, 40 do
    speed_line_starts[line] = math.random(15, 90)
end

-- Switching the port power off and on resets the display, because RESET is
-- tied to its 3V3. This switches every port off, not only the display's. The
-- waits below are the longest times inky_e673.py allows each step, which it
-- also uses when it cannot read BUSY
device.power.set_vout(0)
device.sleep(1)
device.power.set_vout(3.3)
device.sleep(0.3)

command(0xAA, "\x49\x55\x20\x08\x09\x18")
command(0x01, "\x3F") -- PWR
command(0x00, "\x5F\x69") -- PSR
command(0x05, "\x40\x1F\x1F\x2C") -- BTST1
command(0x08, "\x6F\x1F\x1F\x22") -- BTST3
command(0x06, "\x6F\x1F\x17\x17") -- BTST2
command(0x03, "\x00\x54\x00\x44") -- POFS
command(0x60, "\x02\x00") -- TCON
command(0x30, "\x08") -- PLL: dynamic frame rate
command(0x50, "\x3F") -- CDI: white border
command(0x61, "\x03\x20\x01\xE0") -- TRES: 800x480
command(0xE3, "\x2F") -- PWS
command(0x82, "\x01") -- VDCS

-- CS is released between transfers while the next rows are worked out, so
-- noise on SCLK during the pause can't clock stray bits into the picture. The
-- display keeps taking data across CS frames while DC stays high
device.digital.set_output(DC_PIN, false)
device.spi.write("\x10", SPI) -- DTM1
device.digital.set_output(DC_PIN, true)

local color_bytes = {}

for _, color in ipairs({ BLACK, WHITE, YELLOW, RED, BLUE }) do
    color_bytes[color] = string.char(color << 4 | color)
end

-- The picture is worked out in 2x2 pixel blocks, 400 across and 240 down, so
-- each block is one byte, repeated on both of its rows. Ten block rows make
-- 8000 bytes per transfer, under the 8191 byte SPI limit
local chunk = {}
local cos_tilt, sin_tilt = math.cos(TEXT_TILT), math.sin(TEXT_TILT)

for block_row = 0, 239 do
    local y = block_row * 2 + 1
    local dy = (y - CENTER_Y) * 1.35 -- the burst is 1.35 times wider than tall
    local row = {}

    for block_column = 0, 399 do
        local x = block_column * 2 + 1
        local dx = x - CENTER_X
        local radius = math.sqrt(dx * dx + dy * dy)
        local angle = math.atan(dy, dx)
        local color = nil

        -- Panel border
        if x < 10 or x > 790 or y < 10 or y > 470 then
            color = BLACK
        end

        -- "POW!", tilted about the center, with a black outline and a black
        -- drop shadow down and to the right
        if color == nil then
            local tilted_x = (x - CENTER_X) * cos_tilt - (y - CENTER_Y) * sin_tilt
            local tilted_y = (x - CENTER_X) * sin_tilt + (y - CENTER_Y) * cos_tilt
            local u = tilted_x / TEXT_UNIT + TEXT_WIDTH / 2
            local v = tilted_y / TEXT_UNIT + 2

            if u > -1 and u < TEXT_WIDTH + 1 and v > -1 and v < 5.5 then
                local distance = stroke_distance(u, v)

                if distance < STROKE then
                    color = RED
                elseif distance < STROKE + OUTLINE then
                    color = BLACK
                elseif stroke_distance(u - SHADOW, v - SHADOW) < STROKE + OUTLINE then
                    color = BLACK
                end
            end
        end

        -- Inner yellow burst inside an outer red burst, each outlined
        if color == nil then
            local inner = star_radius(angle, 175, inner_tips, SPIKE_ANGLE / 2)
            local outer = star_radius(angle, 215, outer_tips, 0)

            if radius < inner then
                color = YELLOW
            elseif radius < inner + 5 then
                color = BLACK
            elseif radius < outer then
                color = RED
            elseif radius < outer + 7 then
                color = BLACK
            else
                -- Speed lines: thin wedges that widen outwards
                local line_position = (angle + math.pi) / (2 * math.pi) * 40
                local line = math.floor(line_position)

                if line_position - line < 0.12 and radius > outer + speed_line_starts[line % 40 + 1] then
                    color = BLACK
                end
            end
        end

        -- Ben-Day dots on a 14 pixel grid, growing towards the corners
        if color == nil then
            local cell_x = x % 14 - 7
            local cell_y = y % 14 - 7
            local dot_radius = 1.5 + 4.5 * math.min(radius / 500, 1)

            if cell_x * cell_x + cell_y * cell_y < dot_radius * dot_radius then
                color = BLUE
            else
                color = WHITE
            end
        end

        row[block_column + 1] = color_bytes[color]
    end

    local line = table.concat(row)

    chunk[#chunk + 1] = line
    chunk[#chunk + 1] = line

    if #chunk == 20 then
        device.spi.write(table.concat(chunk), SPI)
        chunk = {}
    end
end

command(0x04) -- PON
device.sleep(0.3)

command(0x06, "\x6F\x1F\x17\x49") -- BTST2: second setting before refresh
command(0x12, "\x00") -- DRF: full refresh
device.sleep(40)

command(0x02, "\x00") -- POF
device.sleep(0.3)
command(0x00, "\x4F\x6E") -- PSR
device.sleep(0.3)

print("Refresh done")
```

The code runs once. Pimoroni gives the display's refresh time as 28 seconds, and the code waits 40 seconds for it, then logs `Refresh done`. The picture stays after the code ends. To draw a new explosion, run the code again with `superstack device start <imei>`.

The code sends nothing to a server, so it [spends credit](/pages/superstack/credit#what-spends-credit) only on the upload and its logs.

---

## How the code works

1. **SPI settings.** The `SPI` table puts SCLK on A0, MOSI on B1 and CS on A1, at 8000 kHz, the fastest clock that [`device.spi.write()`](/pages/superstack/lua#write-bytes-to-an-spi-device) allows. The display sends nothing back, so nothing connects to MISO. The code still names F0 for it, because the [SPI functions](/pages/superstack/lua#spi-communication) need all four pins.
1. **Commands.** `command()` sends a command byte with DC low, using [`device.digital.set_output`](/pages/superstack/lua#set-or-clear-a-digital-output-on-a-pin). It then sets DC high and sends the parameters. `hold_cs` keeps CS active between the two.
1. **Reset.** [`device.power.set_vout(0)`](/pages/superstack/lua#set-the-io-voltage-for-all-ports) switches the power pins of every port off for 1 second, and `device.power.set_vout(3.3)` switches them back on at 3.3V. RESET is tied to 3V3, so the display resets as its power returns. Anything else on the S2's ports loses power too.
1. **Set up.** The commands after the reset follow `inky_e673.py` in Pimoroni's [inky library](https://github.com/pimoroni/inky/blob/main/inky/inky_e673.py). Among them, `0x61` sets the resolution to 800 × 480 and `0x50` sets a white border.
1. **Send the picture.** `0x10` starts the picture data. The code then works out the picture and sends it in 24 transfers of 8000 bytes, as the next section explains. It releases CS between transfers, so noise on SCLK while the code works out the next rows can't clock stray bits into the display. DC stays high, so the display takes each transfer as more picture data.
1. **Refresh.** `0x04` powers the display's panel on, `0x12` refreshes it, and `0x02` powers it off again. BUSY isn't connected, so the code can't tell when each step ends. It waits the longest time that `inky_e673.py` allows for each step instead, such as 40 seconds for the refresh.

---

## How the code draws the panel

The display takes one 4-bit colour code per pixel, two pixels to a byte. A whole picture is 192,000 bytes, more than the [memory Lua has](/pages/superstack/lua#memory-and-speed), so the code works out the picture a few rows at a time and sends each part as soon as it is ready.

| Colour | Code |
| --- | --- |
| Black | 0 |
| White | 1 |
| Yellow | 2 |
| Red | 3 |
| Blue | 5 |
| Green | 6 |

Code 4 is not a colour. This picture uses every colour except green.

### Blocks of 2 × 2 pixels

The code works in blocks of 2 × 2 pixels, 400 across and 240 down. Each block has one colour, so the byte `color << 4 | color` holds both of a block's pixels on one row. The code builds a block row as 400 bytes and sends it twice, once for each of its two pixel rows. Ten block rows make 8000 bytes, under the 8191-byte limit of one [`device.spi.write()`](/pages/superstack/lua#write-bytes-to-an-spi-device).

### Layers, from front to back

For each block, the code tests the block's centre against each layer in turn. The first layer that claims the block sets its colour:

1. **Border.** Black within 10 pixels of the display's edge.
1. **"POW!"** Red within `STROKE`, 0.45 glyph units, of a letter's centre line. Black for the next `OUTLINE`, 0.2 units. Black where the outlined letter, moved `SHADOW`, 0.3 units, down and to the right, covers the block, which draws a drop shadow.
1. **Explosion.** A yellow star with a 5-pixel black outline, inside a red star with a 7-pixel black outline.
1. **Speed lines.** Black wedges outside the red star.
1. **Dots.** Blue Ben-Day dots on a 14-pixel grid, with white between them.

### Shapes

- **Letters.** `glyph_shapes` lists each letter of "POW!" as lines between points, in glyph units 4 units tall. `stroke_distance()` returns the distance from a point to the nearest line. Before the test, the code turns each block's position by `TEXT_TILT`, -0.14 radians, so the text slopes down to the right, and divides it by `TEXT_UNIT`, 22 pixels per glyph unit.
- **Explosion.** `star_radius()` returns the distance from the centre to a star's edge at any angle, along straight lines between each spike's tip and the valleys either side. Each star has 16 spikes. At the start, `math.random` picks each tip's distance, from 270 to 330 pixels for the red star and from 215 to 250 pixels for the yellow one, so every run draws a different explosion. The code multiplies vertical distances by 1.35, which makes the explosion 1.35 times wider than it is tall.
- **Speed lines.** The angle around the centre splits into 40 equal slots. A wedge fills the first 12% of each slot, so it widens outwards. Each wedge starts a random 15 to 90 pixels beyond the red star.
- **Dots.** A dot's radius grows with its distance from the centre, from 1.5 pixels to 6 pixels at 500 pixels out, so the dots grow towards the corners.

To draw your own picture, replace the layer tests inside the `for block_column` loop. Each block must end with one colour code, which `color_bytes` turns into the byte to send.

---

## Errors

The code logs only `Refresh done`. It can't detect a missing or miswired display, because the display sends nothing back and BUSY isn't connected.

| What you see | Cause |
| --- | --- |
| `Refresh done` is logged, but the display doesn't change | The display got no picture or no reset. Check each wire against the table, and the jumper from header pin 13 to pin 17. |
| Other parts on the S2's ports stop or reset when the code starts | The reset switches the power pins of every port off for 1 second. |
