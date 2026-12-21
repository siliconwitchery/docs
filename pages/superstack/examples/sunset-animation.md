---
title: Sunset animation
parent: S2 examples
grand_parent: "S2 & Superstack"
description: Animate a sunset over the sea on an Adafruit 1.9-inch 320x170 ST7789 IPS display from the S2 Module over SPI, with the wiring and the Lua code.
image: /assets/images/s2-module-annotated-masthead.png
nav_order: 10
---

# Animate a sunset on an ST7789 display
{: .no_toc }

---

This example animates a sun setting over a shimmering sea on a 320 × 170 pixel colour display. The sky darkens as the sun sets, stars come out and twinkle, and shooting stars cross the night sky. Then the sun rises again, and the cycle repeats.

The same drawing approach lets an S2 show readings or a status screen on a small display beside the equipment it monitors.

---

## Contents
{: .no_toc}

1. TOC
{:toc}

---

## What you need

- An S2 Module paired with a fleet. [Get started](/pages/s2-superstack) pairs one.
- An [Adafruit 1.9" 320x170 Color IPS TFT Display - ST7789](https://www.digikey.com/en/products/detail/adafruit-industries-llc/5394/21283798), with an 11-pin male header soldered into its header holes. The [ST7789V datasheet](https://newhavendisplay.com/content/datasheets/ST7789V.pdf) lists the display controller's commands.
- Two [Adafruit STEMMA QT / Qwiic JST SH 4-pin Cable with Premium Female Sockets](https://www.digikey.com/en/products/detail/adafruit-industries-llc/4397/10824270), or other Stemma QT or Qwiic cables that end in female jumper sockets.
- A soldering iron.

---

## Connect the display

Plug one cable into **PORTA** and the other into **PORTB** on the S2. Push each cable's sockets onto the display's header pins as the table shows. The header pins are labelled on the board.

{% include diagrams/s2-examples-sunset-animation-wiring.svg title="Sunset animation wiring. The diagram shows only the header end of the display, turned so that its header faces the S2. A Stemma QT cable with socket ends in S2 PORTA connects pin 1 GND, black, to the display's Gnd pin, pin 2 VOUT1, red, to Vin, pin 3 A0, blue, to SCK, and pin 4 A1, yellow, to MOSI. A second cable in PORTB connects pin 3 B0, blue, to TCS, and pin 4 B1, yellow, to DC. Its black and red wires are unconnected." %}

| S2 port | S2 pin | S2 signal | Cable wire | Display header pin |
| --- | --- | --- | --- | --- |
| PORTA | 1 | GND | Black | Gnd |
| PORTA | 2 | V<sub>OUT1</sub> | Red | Vin |
| PORTA | 3 | A0, SPI clock | Blue | SCK |
| PORTA | 4 | A1, SPI data | Yellow | MOSI |
| PORTB | 3 | B0, SPI chip select | Blue | TCS |
| PORTB | 4 | B1, data or command | Yellow | DC |

Leave the PORTB cable's black and red wires unconnected. Keep their sockets from touching anything, because the red wire carries the port's power.

Leave the display's 3V, MISO, RST, SDCS and Lite pins unconnected. The display resets itself when its power comes on, and its backlight is on unless Lite is pulled low. MISO and SDCS serve the display's microSD card slot, which this example doesn't use.

---

## Upload the code

Save this code as `main.lua` and upload it with `superstack dev <imei> main.lua`.

```lua
-- Animates a sun setting and rising over a shimmering sea, with a darkening
-- sky, twinkling stars and shooting stars, on an Adafruit 1.9" 320x170 ST7789
-- display.
--
-- Wiring: SCK to A0, MOSI to A1, TCS to B0, DC to B1, VIN to a port's VOUT and
-- GND to GND. RST and Lite are not connected, because the display resets
-- itself at power on and its backlight defaults to on.

local DC_PIN = "B1"

local SPI = {
    sclk_pin = "A0",
    mosi_pin = "A1",
    miso_pin = "F0", -- not wired. The display is write only
    cs_pin = "B0",
    mode = 0,
    frequency = 8000,
}

local SPI_HOLD_CS = { hold_cs = true }

for key, value in pairs(SPI) do
    SPI_HOLD_CS[key] = value
end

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

local function rgb565(red, green, blue)
    local color = (red >> 3) << 11 | (green >> 2) << 5 | blue >> 3

    return string.char(color >> 8, color & 0xFF)
end

local function draw(x, y, width, height, row)
    -- The 170 visible rows sit 35 rows into the controller's 240 row memory
    local top = y + 35
    local bottom = top + height - 1

    command(0x2A, string.char(x >> 8, x & 0xFF, (x + width - 1) >> 8, (x + width - 1) & 0xFF)) -- CASET
    command(0x2B, string.char(top >> 8, top & 0xFF, bottom >> 8, bottom & 0xFF)) -- RASET

    device.digital.set_output(DC_PIN, false)
    device.spi.write("\x2C", SPI_HOLD_CS) -- RAMWR
    device.digital.set_output(DC_PIN, true)

    -- One row per transfer keeps memory use to a single row of pixels
    for line = y, y + height - 2 do
        device.spi.write(row(line), SPI_HOLD_CS)
    end

    device.spi.write(row(y + height - 1), SPI)
end

device.power.set_vout(3.3)
device.sleep(0.1)

command(0x01) -- SWRESET
device.sleep_ms(150)
command(0x11) -- SLPOUT
device.sleep_ms(120)
command(0x3A, "\x55") -- COLMOD: 16 bits per pixel
command(0x36, "\x60") -- MADCTL: landscape, 320 columns by 170 rows
command(0x21) -- INVON: the IPS panel needs inverted colors
command(0x13) -- NORON
command(0x29) -- DISPON

local sun = rgb565(255, 220, 90)
local sea = rgb565(20, 30, 80)
local glint = rgb565(255, 170, 60)

local sea_row = string.rep(sea, 320)

draw(0, 105, 320, 65, function()
    return sea_row
end)

print("Sunset animation started")

-- The sky darkens in 16 levels as the sun sets, from the sunset colors at
-- level 0 to night at level 15, in bands of 3 rows down to the horizon on row
-- 105
local function sky_color(y, level)
    local band = y // 3
    local red = 40 + band * 6
    local green = 20 + band * 3
    local blue = 90 - band * 2

    return rgb565(red + (5 + band - red) * level // 15,
        green + (5 + band // 2 - green) * level // 15,
        blue + (30 + band // 2 - blue) * level // 15)
end

local sun_y = 60
local step = 1
local sky_level = 0
local repaint_order = {} -- sky rows in random order, repainted from next_repaint onwards
local next_repaint = 106 -- past the last row, so nothing to repaint
local shown = {} -- the sky color on screen for each row

local shown_star = {} -- the star color on screen for each starry row, nil while hidden

for y = 0, 104 do
    shown[y] = sky_color(y, sky_level)
end

-- At most one star per row, in rows 0 to 90
local stars = {}
local star_rows = {}

for _ = 1, 35 do
    stars[math.random(0, 90)] = math.random(0, 319)
end

for y in pairs(stars) do
    star_rows[#star_rows + 1] = y
end

-- Stars brighten towards white as the sky darkens, and twinkle between 40 and
-- 100 percent of that brightness
local function star_color(level)
    local brightness = (80 + (level - 8) * 25) * math.random(40, 100) // 100

    return rgb565(brightness, brightness, brightness)
end

local meteor = nil -- the shooting star in flight
local meteor_colors = { rgb565(255, 255, 255), rgb565(150, 150, 170), rgb565(70, 70, 90) } -- head, then tail
local lit = {} -- shooting star pixels on screen, as lit[y][x] = color

local function pixel_color(x, y)
    if lit[y] ~= nil and lit[y][x] ~= nil then
        return lit[y][x]
    end

    if stars[y] == x and shown_star[y] ~= nil then
        return shown_star[y]
    end

    return shown[y]
end

local function sky_row(line, left, width)
    local row = string.rep(shown[line], width)
    local distance = sun_y - line

    if distance <= 45 and distance >= -45 then
        local half_width = math.floor(math.sqrt(45 * 45 - distance * distance))

        row = string.rep(shown[line], 160 - half_width - left)
            .. string.rep(sun, half_width * 2 + 1)
            .. string.rep(shown[line], left + width - 161 - half_width)
    end

    local star_x = stars[line]

    if shown_star[line] ~= nil and star_x >= left and star_x < left + width then
        local offset = (star_x - left) * 2

        row = string.sub(row, 1, offset) .. shown_star[line] .. string.sub(row, offset + 3)
    end

    for x, color in pairs(lit[line] or {}) do
        if x >= left and x < left + width then
            local offset = (x - left) * 2

            row = string.sub(row, 1, offset) .. color .. string.sub(row, offset + 3)
        end
    end

    return row
end

draw(0, 0, 320, 105, function(line)
    return sky_row(line, 0, 320)
end)

-- Each frame redraws the 91 pixel wide column around the sun, centred on
-- x=160: the sky and sun above the horizon, then the reflection below it.
-- When the sky changes level, 18 random rows per frame take the new color
-- across the full width, so no single frame redraws the whole sky
while true do
    local level = math.min((sun_y - 60) * 15 // 90, 15)

    if level ~= sky_level then
        sky_level = level
        next_repaint = 1

        for index = 1, 105 do
            repaint_order[index] = index - 1
        end

        for index = 105, 2, -1 do
            local other = math.random(index)

            repaint_order[index], repaint_order[other] = repaint_order[other], repaint_order[index]
        end
    end

    for index = next_repaint, math.min(next_repaint + 17, 105) do
        local y = repaint_order[index]

        shown[y] = sky_color(y, sky_level)
        shown_star[y] = nil

        -- Stars come out from level 8, rows 0 to 49 first, then 6 rows nearer
        -- the horizon with each level. The sun's top edge stays below a
        -- star's row while it shows, including the frames the rising sun
        -- takes to repaint the star away
        if stars[y] ~= nil and sky_level >= math.max(8, (y - 8) // 6 + 2) then
            shown_star[y] = star_color(sky_level)
        end

        draw(0, y, 320, 1, function(line)
            return sky_row(line, 0, 320)
        end)
    end

    next_repaint = next_repaint + 18

    for _ = 1, 5 do
        local y = star_rows[math.random(#star_rows)]

        if shown_star[y] ~= nil then
            shown_star[y] = star_color(sky_level)

            draw(stars[y], y, 1, 1, function()
                return pixel_color(stars[y], y)
            end)
        end
    end

    -- A shooting star starts on about 1 in 100 dark frames, in rows 2 to 25
    -- so it never reaches the sun
    if meteor == nil and sky_level >= 10 and math.random(100) == 1 then
        local direction = math.random(0, 1) * 2 - 1
        local start_x = math.random(0, 240)

        if direction < 0 then
            start_x = math.random(79, 319)
        end

        meteor = { x = start_x, y = math.random(2, 25), direction = direction, frame = 0 }
    end

    -- It crosses 8 segments of 9 pixels, one per frame, dropping a row every 3
    -- pixels. Behind the head, the tail dims over 2 segments, and the segment
    -- after that is erased
    if meteor ~= nil then
        for age = 0, 3 do
            local segment = meteor.frame - age

            if segment >= 0 and segment < 8 then
                for run = 0, 2 do
                    local y = meteor.y + segment * 3 + run
                    local left = meteor.x + meteor.direction * (segment * 9 + run * 3)

                    if meteor.direction < 0 then
                        left = left - 2
                    end

                    lit[y] = lit[y] or {}

                    for x = left, left + 2 do
                        lit[y][x] = meteor_colors[age + 1]
                    end

                    draw(left, y, 3, 1, function()
                        return pixel_color(left, y) .. pixel_color(left + 1, y) .. pixel_color(left + 2, y)
                    end)
                end
            end
        end

        meteor.frame = meteor.frame + 1

        if meteor.frame > 10 then
            meteor = nil
        end
    end

    local top = math.min(math.max(sun_y - 46, 0), 104) -- one row above the sun clears its previous top edge

    draw(115, top, 91, 105 - top, function(line)
        return sky_row(line, 115, 91)
    end)

    -- Reflection stripes every 6 rows shrink with distance from the horizon
    -- and with how much of the sun is still above it
    local visible = math.min(math.max(150 - sun_y, 0), 45)

    draw(115, 106, 91, 64, function(line)
        if visible == 0 or line < 108 or line > 165 or (line - 108) % 6 >= 2 then
            return string.rep(sea, 91)
        end

        local half_width = (45 - (line - 105) * 3 // 5) * visible // 45 + math.random(-3, 3)
        half_width = math.max(math.min(half_width, 45), 0)

        return string.rep(sea, 45 - half_width)
            .. string.rep(glint, half_width * 2 + 1)
            .. string.rep(sea, 45 - half_width)
    end)

    -- The sun sinks 45 rows past the horizon, so the night lasts as long as
    -- the sunset, then rises back
    sun_y = sun_y + step

    if sun_y >= 195 or sun_y <= 60 then
        step = -step
    end

    device.sleep_ms(20)
end
```

The display fills with the sea and a sunset sky, and the S2 logs `Sunset animation started`. The animation then runs until the code is stopped.

The code sends nothing to a server, so it [spends credit](/pages/superstack/credit#what-spends-credit) only on the upload and its logs.

---

## How the code works

1. **SPI settings.** The `SPI` table puts the SPI clock on A0, MOSI on A1 and chip select on B0, at 8000 kHz, the fastest clock that [`device.spi.write()`](/pages/superstack/lua#write-bytes-to-an-spi-device) allows. The display sends nothing back, so nothing connects to MISO. The code still names F0 for it, because the [SPI functions](/pages/superstack/lua#spi-communication) need all four pins. `SPI_HOLD_CS` is a copy of `SPI` with `hold_cs` set, which keeps chip select active after a write.
1. **Commands.** `command()` sends a command byte with DC low, using [`device.digital.set_output`](/pages/superstack/lua#set-or-clear-a-digital-output-on-a-pin). For a command with parameters, it then sets DC high and sends them, with chip select held between the two writes.
1. **Power.** [`device.power.set_vout(3.3)`](/pages/superstack/lua#set-the-io-voltage-for-all-ports) raises the port supply from its 1.8V default to 3.3V, and the code waits 0.1 seconds for the display to start.
1. **Set up the display.** `0x01` resets the ST7789 and `0x11` wakes it from sleep, and the code waits 150 ms and 120 ms after them. `0x3A` sets 16 bits per pixel, and `0x36` turns the picture to landscape, 320 columns by 170 rows. `0x21` inverts the colours, which this IPS panel needs to show them correctly. `0x13` selects normal display mode and `0x29` switches the display on.
1. **Draw the first frame.** The code fills the sea, rows 105 to 169, and logs `Sunset animation started`. It then draws the whole sky and the sun, rows 0 to 104.
1. **Animate.** Each pass of the `while` loop draws one frame, moves the sun one row, and waits 20 ms with [`device.sleep_ms(20)`](/pages/superstack/lua#sleep-for-a-short-duration). The sun's centre moves from row 60 down to row 195, 90 rows below the horizon, then back up to row 60.

---

## How the code draws the scene

### Colours and drawing

The display takes 2 bytes per pixel in RGB565: 5 bits of red, 6 of green and 5 of blue. `rgb565()` turns red, green and blue values from 0 to 255 into those 2 bytes.

`draw(x, y, width, height, row)` fills a rectangle of the screen. It sets the rectangle's columns with the `0x2A` command and its rows with `0x2B`, then starts the pixel data with `0x2C`. It then calls `row(line)` for each row of the rectangle and sends the string it returns, one row per [`device.spi.write()`](/pages/superstack/lua#write-bytes-to-an-spi-device). Sending one row at a time keeps only one row of pixels in memory. The display's 170 visible rows start 35 rows into the controller's 240-row memory, so `draw()` adds 35 to each row number.

A full redraw of the screen takes at least 109 ms at 8000 kHz, as [Write fast code](/pages/superstack/lua#write-fast-code) explains. To animate faster, each frame redraws only what changes.

### What each frame redraws

- **The column around the sun.** Every frame redraws the 91-pixel-wide column from x 115 to x 205, which the sun moves down and up in. Above the horizon, `sky_row()` builds each row from the sky colour, the sun, any star and any shooting star. Below the horizon, the code redraws the sun's reflection.
- **The sky, when it changes colour.** The sky has 16 levels, from the sunset colours at level 0 to night at level 15, and darkens as the sun sinks. `sky_color()` gives each band of 3 rows its colour at a level. When the level changes, the code shuffles the 105 sky rows and repaints 18 of them across the full width in each frame, so no single frame redraws the whole sky.
- **Twinkling stars.** Each frame picks 5 stars at random, and gives each one that is out a new brightness by redrawing its single pixel.
- **The shooting star.** Each frame redraws only the segments of the shooting star that change.

### Scene elements

- **Sun.** A disc of radius 45 pixels, centred on x 160. `sky_row()` works out its width on each row from the circle's equation.
- **Sea and reflection.** The sea is one dark blue. The reflection is a stripe of 2 rows in every 6, from row 108 to row 165. Each stripe narrows with its distance from the horizon and with how much of the sun is still above it. In each frame, its width also changes at random by up to 3 pixels on each side, which makes the sea shimmer.
- **Stars.** At the start, the code places up to 35 stars at random, at most one in each row from row 0 to row 90. The stars come out from level 8, the upper rows first and rows nearer the horizon as the sky darkens. Each star brightens towards white as the sky darkens, and twinkles between 40% and 100% of that brightness.
- **Shooting stars.** From level 10, a shooting star starts on about 1 frame in 100, in rows 2 to 25, heading left or right. It crosses 8 segments of 9 pixels, one segment per frame, and drops a row every 3 pixels. Its tail dims over the 2 segments behind the head, and the segment after that is erased. `lit` holds the shooting star's pixels on screen, so redraws of the sky keep them.

To draw your own scene, change the colours in `sun`, `sea`, `glint` and `sky_color()`, or change what `sky_row()` returns for each row.

---

## Errors

The code logs only `Sunset animation started`. It can't detect a missing or miswired display, because the display sends nothing back.

| What you see | Cause |
| --- | --- |
| The display stays dark | The display has no power. Check the Vin and Gnd wires, and that the PORTA cable is in PORTA. |
| The backlight is on, but the picture doesn't appear | The display gets no commands. Check the SCK, MOSI, TCS and DC wires against the table, and that the PORTB cable is in PORTB. |
