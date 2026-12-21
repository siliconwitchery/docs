---
title: VU meter
parent: S2 examples
grand_parent: "S2 & Superstack"
description: Build a sound level meter on the S2 Module that lights a 12-LED RGBW NeoPixel ring from a PDM microphone, with the wiring and the Lua code.
image: /assets/images/s2-module-annotated-masthead.png
nav_order: 14
---

# Build a VU meter with a microphone and an LED ring
{: .no_toc }

---

This example lights a ring of 12 RGBW LEDs with the sound level from a PDM microphone, measured over every 10 ms of audio. A rainbow swirls around the ring, faster when it's loud. The LEDs fade out behind the level, and loud peaks flash white.

A microphone on an S2 can watch the noise level at a building site or a venue, and an LED ring shows that level to the people there.

---

## Contents
{: .no_toc}

1. TOC
{:toc}

---

## What you need

- An S2 Module paired with a fleet. [Get started](/pages/s2-superstack) pairs one.
- An [Adafruit PDM Microphone Breakout with JST SH Connector](https://www.digikey.com/en/products/detail/adafruit-industries-llc/4346/10447003). Adafruit's [PDM microphone guide](https://learn.adafruit.com/adafruit-pdm-microphone-breakout) describes its pins.
- An [Adafruit NeoPixel Ring - 12 x 5050 RGBW LEDs w/ Integrated Drivers - Cool White](https://www.digikey.com/en/products/detail/adafruit-industries-llc/2853/5878293). The [SK6812RGBW datasheet](https://cdn-shop.adafruit.com/product-files/2853/P2853_SK6812RGBW_REV01.pdf) describes its LEDs.
- A [Stemma QT or Qwiic cable](https://www.digikey.com/en/products/detail/adafruit-industries-llc/4210/10230021), for the microphone.
- An [Adafruit STEMMA QT / Qwiic JST SH 4-pin to Premium Male Headers Cable](https://www.digikey.com/en/products/detail/adafruit-industries-llc/4209/10230003), for the ring.
- A soldering iron.

---

## Connect the microphone and the ring

1. Plug the Stemma QT cable into **PORTA** on the S2 and into the microphone's connector.
1. Plug the male headers cable into **PORTB** on the S2. Solder its black wire's pin to the ring's GND pad, its red wire's pin to the PWR pad, and its blue wire's pin to the IN pad.

{% include diagrams/s2-examples-vu-meter-wiring.svg title="VU meter wiring. A Stemma QT cable connects S2 PORTA pin 1 GND to the PDM microphone's GND, pin 2 VOUT1 to 3V, pin 3 A0 to DAT and pin 4 A1 to CLK. A Stemma QT to male headers cable in S2 PORTB connects pin 1 GND, black, to the NeoPixel ring's GND pad, pin 2 VOUT1, red, to PWR, and pin 3 B0, blue, to IN. Its yellow wire, pin 4 B1, is unconnected, and so is the ring's OUT pad." %}

| S2 port | S2 pin | S2 signal | Connects to |
| --- | --- | --- | --- |
| PORTA | 1 | GND | Microphone GND |
| PORTA | 2 | V<sub>OUT1</sub> | Microphone 3V |
| PORTA | 3 | A0, PDM data | Microphone DAT |
| PORTA | 4 | A1, PDM clock | Microphone CLK |
| PORTB | 1 | GND | Ring GND, black wire |
| PORTB | 2 | V<sub>OUT1</sub> | Ring PWR, red wire |
| PORTB | 3 | B0, LED data | Ring IN, blue wire |
| PORTB | 4 | B1 | Unconnected, yellow wire |

Keep the yellow wire's pin from touching anything. Leave the ring's OUT pad unconnected. It feeds the data on to another ring.

Adafruit powers the ring from 5V, and the SK6812RGBW datasheet gives a supply of 3.5V to 5.5V. The S2's ports supply at most 3.3V, so this example runs the ring below that range. The code keeps the LEDs dim, because PORTA to PORTC share 100mA.

---

## Upload the code

Save this code as `main.lua` and upload it with `superstack dev <imei> main.lua`.

```lua
-- VU meter. A PDM microphone on PORTA lights a ring of 12 RGBW LEDs on B0
-- with the sound level. A rainbow swirls around the ring, faster when it's
-- loud, every LED fades out behind the meter, and loud peaks flash white

device.power.set_vout(3.3)

local LED_COUNT = 12

local colors = {}
local glows = {}

for index = 1, LED_COUNT do
    colors[index] = { 0, 0, 0, 0 }
    glows[index] = 0
end

-- The color wheel at full brightness in 72 steps, worked out once because the sums are too slow
-- to do for every LED in every block
local WHEEL = {}

for step = 0, 71 do
    local wheel = step / 12
    WHEEL[step + 1] = {
        math.max(0, math.min(math.abs(wheel - 3) - 1, 1)),
        math.max(0, math.min(2 - math.abs(wheel - 2), 1)),
        math.max(0, math.min(2 - math.abs(wheel - 4), 1)),
    }
end

local level = 0
local flash = 0
local rotation = 0 -- the LED the meter starts from, which drifts around the ring
local hue = 0 -- the color at the start of the meter, in steps around WHEEL

-- Each block of 160 samples is 10 ms of audio
device.pdm.assign_read_event(160, function(block)
    local sum = 0

    -- Unpacking eight samples a call takes a third of the time of one a call
    for position = 1, #block, 16 do
        local a, b, c, d, e, f, g, h = string.unpack("<i2i2i2i2i2i2i2i2", block, position)
        sum = sum + a * a + b * b + c * c + d * d + e * e + f * f + g * g + h * h
    end

    local rms = math.sqrt(sum / 160)
    local decibels = 20 * math.log(math.max(rms, 1) / 32768, 10)
    local target = (decibels + 55) / 35 * LED_COUNT -- -55 dBFS, just above a quiet room, lights no LEDs and -20 dBFS lights all of them

    -- Rise at once and fall by a quarter of an LED a block, so the ring doesn't flicker
    level = math.max(target, level - 0.25)

    local loudness = math.min(level / LED_COUNT, 1)

    if target > 0.9 * LED_COUNT then
        flash = 1
    end

    flash = flash * 0.9
    rotation = (rotation + 0.01 + 0.08 * loudness) % LED_COUNT
    hue = (hue + 0.072 + 0.432 * loudness) % 72

    for index = 1, LED_COUNT do
        local position = (index - 1 - rotation) % LED_COUNT
        local fill = level - position

        if fill > 1 then
            fill = 1
        end

        -- An LED lights as fast as the meter reaches it and fades by a tenth a block after
        local glow = glows[index] * 0.9

        if fill > glow then
            glow = fill
        end

        glows[index] = glow

        -- The meter spans half the color wheel, 36 steps, from start to end
        local rgb = WHEEL[(hue + position * 3) // 1 % 72 + 1]

        -- PORTA to PORTC share 100 mA, so the LEDs stay dim
        local brightness = glow * 24
        local color = colors[index]
        color[1] = (rgb[1] * brightness + 0.5) // 1
        color[2] = (rgb[2] * brightness + 0.5) // 1
        color[3] = (rgb[3] * brightness + 0.5) // 1
        color[4] = (flash * glow * 16 + 0.5) // 1
    end

    device.ws2812.write("B0", colors, { order = "GRBW" })
end)

-- device.sleep() hands over events only every 100 ms, which drops blocks
while true do
    device.sleep_ms(1)
end
```

The ring lights as soon as the code starts, and follows the sound around the microphone. The code prints nothing and sends nothing to a server, so it [spends credit](/pages/superstack/credit#what-spends-credit) only on the upload and the logs that say the code started or stopped.

---

## How the code works

1. **Power.** [`device.power.set_vout(3.3)`](/pages/superstack/lua#set-the-io-voltage-for-all-ports) raises the port supply from its 1.8V default to 3.3V, for the microphone and the ring. The LEDs' data then swings to 3.3V as well.
1. **Colour wheel.** `WHEEL` holds 72 colours around the colour wheel at full brightness, as red, green and blue from 0 to 1. The code works them out once at the start, because working them out for every LED in every block would be too slow.
1. **Record.** [`device.pdm.assign_read_event(160, ...)`](/pages/superstack/lua#assign-an-event-handler-for-microphone-audio) records the microphone on PORTA without a break, and calls the handler with each block of 160 samples. At the default 16000 samples per second, a block is 10 ms of audio, and the handler updates the ring once per block. The code records the left channel, the default. The microphone's L/R jumper selects the channel it sends.
1. **Measure the level.** The handler unpacks eight samples per `string.unpack` call, which takes a third of the time of one sample per call, and adds up their squares. It turns the sum into the RMS level, then into dBFS, decibels relative to the largest sample value, 32768. -55 dBFS, just above a quiet room, lights no LEDs, and -20 dBFS lights all 12.
1. **Smooth the meter.** The meter rises at once to a louder level, and falls by a quarter of an LED per block, so the ring doesn't flicker. Each LED lights as soon as the meter reaches it, and fades by a tenth per block after the meter drops below it.
1. **Colours.** The meter starts from an LED that drifts around the ring, and its colours span half the colour wheel from start to end. Both the drift and the colours move faster when it's loud. A sound loud enough to light more than 90% of the ring sets a white flash, which fades by a tenth per block. `glow * 24` keeps each colour at or below 24 out of 255, and `flash * glow * 16` keeps the white below 16, to stay within the ports' shared current.
1. **Show it.** [`device.ws2812.write("B0", colors, { order = "GRBW" })`](/pages/superstack/lua#set-the-colors-of-addressable-leds) sends the 12 colours to the ring, in the green, red, blue, white order its LEDs take.
1. **Wait.** The main loop calls [`device.sleep_ms(1)`](/pages/superstack/lua#sleep-for-a-short-duration) over and over, and the handler runs between the calls. [`device.sleep()`](/pages/superstack/lua#sleep-for-a-duration) runs handlers only every 100 ms, and the S2 drops blocks once the code falls more than three blocks behind.

To change the meter's range, change -55 and 35 in the line that sets `target`. 35 is the span in dB from no LEDs to all 12.

---

## Errors

The code prints nothing, so a fault shows only on the ring.

| What you see | Cause |
| --- | --- |
| The ring stays dark | The ring gets no power or no data. Check the GND, PWR and IN joints, and that the male headers cable is in PORTB. |
| The ring stays dark while you talk | The meter is below -55 dBFS. Check that the microphone's cable is in PORTA, and that its L/R jumper selects the left channel. Speak closer to the microphone, or lower -55 in the line that sets `target`. |
