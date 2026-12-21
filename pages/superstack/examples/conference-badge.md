---
title: Conference badge
parent: S2 examples
grand_parent: "S2 & Superstack"
description: Build a wearable NFC conference badge with the S2 Module that counts phone scans and shows temperature and eCO2 on a transparent OLED.
image: /assets/images/s2-module-annotated-masthead.png
nav_order: 12
---

# Build an NFC conference badge
{: .no_toc }

---

This example turns an S2 into a wearable badge. Its NFC tag opens a web address on any phone tapped against it. Each scan lights a transparent OLED that thanks the person, shows the scan count, then shows the temperature and the air quality as equivalent CO<sub>2</sub> (eCO<sub>2</sub>). Every 10 minutes the S2 posts the readings and the scan count to your server as JSON.

A badge like this at a trade show hands each visitor a link to your product and counts how many people tapped it.

---

## Contents
{: .no_toc}

1. TOC
{:toc}

---

## What you need

- An S2 Module paired with a fleet. [Get started](/pages/s2-superstack) pairs one.
- An [Adafruit ST25DV16K I2C RFID EEPROM Breakout - STEMMA QT / Qwiic](https://www.digikey.com/en/products/detail/adafruit-industries-llc/4701/13688447), the NFC tag. The [ST25DV datasheet](https://cdn-learn.adafruit.com/assets/assets/000/093/906/original/st25dv04k.pdf) lists its registers and memory.
- An [Adafruit MCP9808 High Accuracy I2C Temperature Sensor Breakout - STEMMA QT / Qwiic](https://www.digikey.com/en/products/detail/adafruit-industries-llc/5027/14291401). The [MCP9808 datasheet](https://cdn-shop.adafruit.com/datasheets/MCP9808.pdf) lists its registers.
- A [SparkFun Indoor Air Quality Sensor - ENS160 (Qwiic)](https://www.digikey.com/en/products/detail/sparkfun-electronics/20844/17051399). The [ENS160 datasheet](https://cdn.sparkfun.com/assets/3/c/7/5/5/SC-001224-DS-7-ENS160-Datasheet.pdf) lists its registers.
- A [SparkFun Transparent Graphical OLED Breakout (Qwiic)](https://github.com/sparkfun/Qwiic_Transparent_Graphical_OLED), whose display is driven by an SSD1309 controller. The [SSD1309 datasheet](https://www.hpinfotech.ro/SSD1309.pdf) lists its commands.
- Four [Stemma QT or Qwiic cables](https://www.digikey.com/en/products/detail/adafruit-industries-llc/4210/10230021).
- A single-cell lithium polymer battery on the S2's battery port, to wear the badge.
- A server with a public address that accepts a `POST`.

---

## Connect the boards

Chain the ST25DV16, the MCP9808 and the OLED breakout on **PORTF**, in any order, and plug the ENS160 into **PORTE**. Each breakout has two Stemma QT or Qwiic connectors, so a cable from PORTF reaches the first board and each next cable continues from the free connector to the next board.

{% include diagrams/s2-examples-conference-badge-wiring.svg title="Conference badge wiring: a Stemma QT or Qwiic cable joins S2 PORTF to the MCP9808, a second joins the MCP9808 to the ST25DV16 NFC tag, and a third joins the ST25DV16 to the transparent OLED breakout. A fourth cable joins S2 PORTE to the ENS160. Each cable connects port pin 1 GND to the board's GND, pin 2 VOUT2 to its power pin, pin 3 to SDA and pin 4 to SCL. The OLED's glass panel, on a ribbon from the top of its breakout, is not shown." %}

The ENS160 must not share PORTF with the ST25DV16, because both answer at I2C address 0x53. [Keep the ENS160 off the NFC tag's port](#keep-the-ens160-off-the-nfc-tags-port) explains why.

To use jumper wires instead, connect every board on PORTF to the same four S2 pins:

| S2 PORTF pin | S2 signal | ST25DV16 header pin | MCP9808 header pin | OLED header pin |
| --- | --- | --- | --- | --- |
| 1 | GND | GND | GND | GND |
| 2 | V<sub>OUT2</sub> | VIN | VIN | 3V3 |
| 3 | F0, I2C SDA | SDA | SDA | SDA |
| 4 | F1, I2C SCL | SCL | SCL | SCL |

Connect the ENS160 to PORTE:

| S2 PORTE pin | S2 signal | ENS160 header pin |
| --- | --- | --- |
| 1 | GND | GND |
| 2 | V<sub>OUT2</sub> | 3V3 |
| 3 | E0, I2C SDA | SDA |
| 4 | E1, I2C SCL | SCL |

Leave the other header pins unconnected. The boards answer at these I2C addresses as they ship: the OLED at 0x3C, the MCP9808 at 0x18, the ST25DV16 at 0x53, and the ENS160 at 0x53.

{: .warning }
> SparkFun asks for a 3.3V supply that can give the transparent OLED around 400mA, and the ENS160 draws about 29mA while it measures. PORTD, PORTE and PORTF share 100mA from V<sub>OUT2</sub>, as the [S2 power outputs](/pages/s2-module#power-outputs) table lists, so the badge can draw more than V<sub>OUT2</sub> supplies. Measure the current on V<sub>OUT2</sub> while the display shows text before you rely on the badge.

---

## Upload the code

Save this code as `main.lua` and change these lines before you upload it:

- `SERVER_URL`: an endpoint on your server.
- `NFC_URL`: the address that phones open, without its scheme, such as `example.com/my-product`. The NFC record adds `https://`, as [Serve a web address from the ST25DV16 NFC tag](#serve-a-web-address-from-the-st25dv16-nfc-tag) explains. Keep the address to 244 characters or fewer, because the ST25DV16 takes at most 256 bytes in one I2C write, and the message adds 12 bytes to the address.
- `device.power.battery.set_charger_cv_cc(4.2, 700)`: your battery's charge voltage and charge current in mA, from its datasheet. The code charges at up to 700mA, which can damage a smaller cell.

Then upload it with `superstack dev <imei> main.lua`.

```lua
-- Conference badge with an SSD1309 128x32 OLED (0x3C), an ST25DV NFC tag
-- (0x53) and an MCP9808 temperature sensor (0x18) on port F, plus an ENS160
-- air quality sensor on port E. The ENS160 also responds at 0x53, so it must
-- live on a different port to the NFC tag. The tag serves a URL, scans are
-- counted and shown on the display along with temperature and eCO2 warnings,
-- and everything is reported to a web service every 10 minutes

-- Set this to the address of the web service that receives the readings
local SERVER_URL = "https://example.com/readings"

local OLED_ADDRESS = 0x3C
local ST25DV_ADDRESS = 0x53
local MCP9808_ADDRESS = 0x18
local ENS160_ADDRESS = 0x53

local PORT_F = { port = "PORTF" }
local PORT_E = { port = "PORTE" }

-- URL served by the NFC tag. The https:// prefix is encoded in the NDEF record
local NFC_URL = "linkedin.com/in/siliconwitch"

-- Blink the readings on the display above these levels
local TEMPERATURE_WARNING = 26 -- C
local ECO2_WARNING = 1000 -- ppm

-- The main loop runs on a 0.1 second tick. After a scan the display stays on
-- for 200 ticks (20 seconds), showing a sleep countdown over the last 50, and
-- a report is sent to the web service every 6000 ticks (10 minutes)
local TICK_SECONDS = 0.1
local POWER_SAVE_TICKS = 200
local COUNTDOWN_TICKS = 50
local DATA_LOG_TICKS = 6000

-- Charge the battery at 4.2V and up to 700mA, and power the devices at 3.3V
device.power.battery.set_charger_cv_cc(4.2, 700)
device.power.set_vout(3.3)

-- Give the devices time to boot
device.sleep(3)

-- SSD1309 display commands
local DISPLAY_OFF = "\xAE"
local DISPLAY_ON = "\xAF"
local SET_CLK = "\xD5\x80" -- default clock divider and oscillator frequency
local SET_MULTIPLEX = "\xA8\x1F" -- 32 rows
local SET_OFFSET = "\xD3\x00"
local SET_START_LINE = "\x40"
local EN_CHARGE_PUMP = "\x8D\x14" -- generate the panel voltage internally
local SET_MEMADDR_MODE = "\x20\x00" -- horizontal addressing
local SET_SEG_REMAP = "\xA0"
local SET_COMSCAN_DIR = "\xC0"
local SET_COMPIN_CONFIG = "\xDA\x02" -- sequential COM pins for a 32 row panel
local SET_CONTRAST = "\x81\xCF"
local SET_PRE_CHARGE = "\xD9\xF1"
local SET_VCOMH = "\xDB\x40"
local NORMAL_MODE = "\xA4" -- show the RAM contents rather than all pixels on
local SET_DISPLAY_NORMAL = "\xA6" -- non inverted

-- Commands and pixel data are prefixed with a control byte: 0x00 marks the
-- bytes that follow as commands, 0x40 marks them as display data
local function oled_command(command)
    return device.i2c.write(OLED_ADDRESS, "\x00" .. command, PORT_F)
end

-- Point the write window at the full display width across a range of pages,
-- where each page is an 8 pixel tall row. These window commands only apply
-- once the controller is in horizontal addressing mode
local function oled_set_window(first_page, last_page)
    oled_command("\x21\x00\x7F") -- columns 0 to 127
    oled_command(string.char(0x22, first_page, last_page))
end

-- One blank page of pixel data behind the 0x40 data control byte. Built once
-- because the S2 has very little RAM to spare for string churn
local BLANK_PAGE = "\x40" .. string.rep("\x00", 128)

local function oled_clear()
    oled_set_window(0, 3)

    for _ = 1, 4 do
        device.i2c.write(OLED_ADDRESS, BLANK_PAGE, PORT_F)
    end
end

-- Configure the controller for the 128x32 panel, leaving the panel itself
-- switched off
local function oled_init()
    oled_command(DISPLAY_OFF)
    oled_command(SET_CLK)
    oled_command(SET_MULTIPLEX)
    oled_command(SET_OFFSET)
    oled_command(SET_START_LINE)
    oled_command(EN_CHARGE_PUMP)
    oled_command(SET_MEMADDR_MODE)
    oled_command(SET_SEG_REMAP)
    oled_command(SET_COMSCAN_DIR)
    oled_command(SET_COMPIN_CONFIG)
    oled_command(SET_CONTRAST)
    oled_command(SET_PRE_CHARGE)
    oled_command(SET_VCOMH)
    oled_command(NORMAL_MODE)
    oled_command(SET_DISPLAY_NORMAL)
end

local function oled_power(on)
    oled_command(on and DISPLAY_ON or DISPLAY_OFF)
end

-- 5x7 pixel font, one column per byte
local font = {
    ["0"] = "\x3E\x51\x49\x45\x3E",
    ["1"] = "\x00\x42\x7F\x40\x00",
    ["2"] = "\x42\x61\x51\x49\x46",
    ["3"] = "\x21\x41\x45\x4B\x31",
    ["4"] = "\x18\x14\x12\x7F\x10",
    ["5"] = "\x27\x45\x45\x45\x39",
    ["6"] = "\x3C\x4A\x49\x49\x30",
    ["7"] = "\x01\x71\x09\x05\x03",
    ["8"] = "\x36\x49\x49\x49\x36",
    ["9"] = "\x06\x49\x49\x29\x1E",
    ["C"] = "\x3E\x41\x41\x41\x22",
    ["G"] = "\x3E\x41\x41\x49\x7A",
    ["O"] = "\x3E\x41\x41\x41\x3E",
    ["S"] = "\x46\x49\x49\x49\x31",
    ["T"] = "\x01\x01\x7F\x01\x01",
    ["V"] = "\x1F\x20\x40\x20\x1F",
    ["W"] = "\x3F\x40\x38\x40\x3F",
    ["a"] = "\x20\x54\x54\x54\x78",
    ["c"] = "\x38\x44\x44\x44\x20",
    ["e"] = "\x38\x54\x54\x54\x18",
    ["f"] = "\x08\x7E\x09\x01\x02",
    ["h"] = "\x7F\x08\x04\x04\x78",
    ["i"] = "\x00\x44\x7D\x40\x00",
    ["k"] = "\x7F\x10\x28\x44\x00",
    ["l"] = "\x00\x41\x7F\x40\x00",
    ["m"] = "\x7C\x04\x18\x04\x78",
    ["n"] = "\x7C\x08\x04\x04\x78",
    ["o"] = "\x38\x44\x44\x44\x38",
    ["p"] = "\x7C\x14\x14\x14\x08",
    ["r"] = "\x7C\x08\x04\x04\x08",
    ["s"] = "\x48\x54\x54\x54\x20",
    ["t"] = "\x04\x3F\x44\x40\x20",
    ["u"] = "\x3C\x40\x40\x20\x7C",
    ["y"] = "\x0C\x50\x50\x50\x3C",
    [" "] = "\x00\x00\x00\x00\x00",
    ["*"] = "\x06\x09\x09\x06\x00",
    ["."] = "\x00\x60\x60\x00\x00",
    [":"] = "\x00\x36\x36\x00\x00",
    ["'"] = "\x00\x00\x07\x00\x00",
    ["!"] = "\x00\x00\x5F\x00\x00",
    ["%"] = "\x23\x13\x08\x64\x62"
}

-- Write a line of text to one of the four display rows. Each glyph is 5
-- columns plus a 1 column gap, so up to 21 characters fit the width. Pixel
-- data is collected in a table and concatenated once at the end: growing a
-- string with .. inside a loop copies it every iteration, which exhausts
-- the S2's small Lua heap
local function oled_write_text(text, row)
    local parts = { "\x40" }

    for i = 1, 21 do
        parts[2 * i] = font[text:sub(i, i)] or font[" "]
        parts[2 * i + 1] = "\x00"
    end

    oled_set_window(row, row)
    device.i2c.write(OLED_ADDRESS, table.concat(parts), PORT_F)
end

-- Render text shifted down by a number of pixels into two page buffers so it
-- straddles rows 0 and 1, splitting each glyph column across the two pages.
-- Building these strings is comparatively expensive, so callers should cache
-- the result rather than render every tick
local function render_offset_text(text, offset)
    local top = { "\x40" }
    local bottom = { "\x40" }

    for i = 1, 21 do
        local glyph = font[text:sub(i, i)] or font[" "]
        local b1, b2, b3, b4, b5 = glyph:byte(1, 5)

        top[i + 1] = string.char(
            (b1 << offset) & 0xFF,
            (b2 << offset) & 0xFF,
            (b3 << offset) & 0xFF,
            (b4 << offset) & 0xFF,
            (b5 << offset) & 0xFF,
            0x00)

        bottom[i + 1] = string.char(
            b1 >> (8 - offset),
            b2 >> (8 - offset),
            b3 >> (8 - offset),
            b4 >> (8 - offset),
            b5 >> (8 - offset),
            0x00)
    end

    return table.concat(top), table.concat(bottom)
end

-- The idle banner never changes, so render it once at startup instead of
-- rebuilding it on every 0.1 second tick
local BANNER_TOP, BANNER_BOTTOM = render_offset_text("   Silicon Witchery", 4)

local function oled_write_banner()
    oled_set_window(0, 0)
    device.i2c.write(OLED_ADDRESS, BANNER_TOP, PORT_F)

    oled_set_window(1, 1)
    device.i2c.write(OLED_ADDRESS, BANNER_BOTTOM, PORT_F)
end

-- Write an NDEF message to the start of the ST25DV user memory so that any
-- phone tapped against the antenna opens the URL
local function setup_nfc()
    local ndef = "\xE1\x40\x40\x00" -- capability container: NDEF magic, version 1.0 with open access, 512 bytes of memory
        .. "\x03" -- NDEF message TLV
        .. string.char(#NFC_URL + 5) -- message length: 5 byte record header plus the URL
        .. "\xD1\x01" -- single short record, well known type, type length 1
        .. string.char(#NFC_URL + 1) -- payload length: prefix code plus the URL
        .. "\x55\x04" -- type "U" for URI, prefix code 4 meaning https://
        .. NFC_URL
        .. "\xFE" -- terminator TLV

    -- The first two bytes are the 16 bit destination address in user memory
    if not device.i2c.write(ST25DV_ADDRESS, "\x00\x00" .. ndef, PORT_F).success then
        error("No response from the ST25DV at address 0x53 on port F. Check the wiring")
    end
end

-- True when a phone's RF field has been seen since the last call. IT_STS is
-- a dynamic register at 0x2005 which clears itself once read, and bit 4 of
-- it latches whenever an RF field appears
local function read_phone()
    device.i2c.write(ST25DV_ADDRESS, "\x20\x05", PORT_F)

    local result = device.i2c.read(ST25DV_ADDRESS, 1, PORT_F)

    return result.success and (result.value & 0x10) ~= 0
end

-- Read the MCP9808 ambient temperature register (0x05). The reading is a 13
-- bit two's complement value in units of 0.0625C
local function read_temperature()
    local result = device.i2c.write_read(MCP9808_ADDRESS, "\x05", 2, PORT_F)
    if not result.success then
        return nil
    end

    local value = string.unpack(">I2", result.data) -- big-endian uint16_t

    -- The top three bits are alarm flags, and bit 12 is the sign
    local temperature = (value & 0x0FFF) / 16.0

    if value & 0x1000 ~= 0 then
        temperature = temperature - 256.0
    end

    return temperature
end

-- Put the ENS160 into gas sensing mode and give it a calibration point
local function init_ens160(temperature)
    -- Probe the PART_ID register (0x00), which always reads 0x60 0x01
    local response = device.i2c.write_read(ENS160_ADDRESS, "\x00", 2, PORT_E)

    if not response.success then
        error("No response from the ENS160 at address 0x53 on port E. Check the wiring")
    end

    print(string.format("ENS160 part ID: 0x%02X 0x%02X",
        response.data:byte(1), response.data:byte(2)))

    if response.data ~= "\x60\x01" then
        error("Unexpected ENS160 part ID. Expected 0x60 0x01")
    end

    -- Standard gas sensing operating mode (OPMODE register)
    device.i2c.write(ENS160_ADDRESS, "\x10\x02", PORT_E)

    -- The badge has no humidity sensor, so assume 50% relative humidity
    local humidity = 50

    -- TEMP_IN is Kelvin x 64 and RH_IN is %RH x 512, each written as the
    -- register (B, a uint8_t) then a little-endian uint16_t
    local temperature_calibration = math.floor(temperature + 273)
    local humidity_calibration = humidity << 9

    device.i2c.write(ENS160_ADDRESS, string.pack("<B I2", 0x13, temperature_calibration << 6), PORT_E)
    device.i2c.write(ENS160_ADDRESS, string.pack("<B I2", 0x15, humidity_calibration), PORT_E)
end

-- Read the air quality index (1 to 5), TVOC in ppb and eCO2 in ppm, or nil
-- if a read fails or the sensor is not yet producing valid data
local function read_ens160()
    -- Bits 3:2 of the DATA_STATUS register (0x20) are the validity flag:
    -- 0 is normal operation, 1 is warm-up, 2 is initial start-up and 3 is
    -- invalid output. Only accept readings taken in normal operation
    local response = device.i2c.write_read(ENS160_ADDRESS, "\x20", 1, PORT_E)
    if not response.success or (response.value >> 2) & 0x03 ~= 0 then
        return nil
    end

    response = device.i2c.write_read(ENS160_ADDRESS, "\x21", 1, PORT_E)
    if not response.success then
        return nil
    end
    local aqi = response.value & 0x07

    response = device.i2c.write_read(ENS160_ADDRESS, "\x22", 2, PORT_E)
    if not response.success then
        return nil
    end
    local tvoc = string.unpack("<I2", response.data) -- little-endian uint16_t

    response = device.i2c.write_read(ENS160_ADDRESS, "\x24", 2, PORT_E)
    if not response.success then
        return nil
    end
    local eco2 = string.unpack("<I2", response.data)

    return aqi, tvoc, eco2
end

-- The SSD1309 has no ID register, so check that it acknowledges a command
if not oled_command(DISPLAY_OFF).success then
    error("No response from the SSD1309 at address 0x3C on port F. Check the wiring")
end

-- Configure the controller and clear its RAM while the panel is still off so
-- that it never shows uninitialized pixels. The clear has to come after the
-- init because the write window only works in horizontal addressing mode.
-- The panel then stays off (power save) until the first scan turns it on
oled_init()
oled_clear()

-- Probe the MCP9808 manufacturer ID register (0x06), which always reads
-- 0x00 0x54
local response = device.i2c.write_read(MCP9808_ADDRESS, "\x06", 2, PORT_F)

if not response.success then
    error("No response from the MCP9808 at address 0x18 on port F. Check the wiring")
end

print(string.format("MCP9808 manufacturer ID: 0x%02X 0x%02X",
    response.data:byte(1), response.data:byte(2)))

if response.data ~= "\x00\x54" then
    error("Unexpected MCP9808 manufacturer ID. Expected 0x00 0x54")
end

local temperature = read_temperature()
if not temperature then
    error("Failed to read the MCP9808")
end

init_ens160(temperature)
setup_nfc()

print("Badge running. NFC tag is serving https://" .. NFC_URL)

local phone_previously_present = false
local total_scans = 0

local power_save_counter = 0
local temperature_blink_count = 0
local eco2_blink_count = 0
local data_log_counter = 0

-- Air quality values stay nil until the ENS160 has warmed up and produced
-- its first valid reading, then hold the last valid reading
local aqi, tvoc, eco2

while true do
    -- Turn the display off once the power save countdown expires
    if power_save_counter == 1 then
        oled_power(false)
    end

    local phone_present = read_phone()

    local new_temperature = read_temperature()
    if new_temperature then
        temperature = new_temperature
    end

    local new_aqi, new_tvoc, new_eco2 = read_ens160()
    if new_aqi then
        aqi, tvoc, eco2 = new_aqi, new_tvoc, new_eco2
    end

    if phone_present then
        if not phone_previously_present then
            total_scans = total_scans + 1
            print("NFC scan number " .. total_scans)

            oled_power(true)
            oled_clear()
            oled_write_text(" Thanks for the scan!", 1)
            oled_write_text(string.format("    Total scans: %d", total_scans), 3)

            -- Give the user a moment to see that the scan was registered
            device.sleep(1.5)

            oled_clear()
            power_save_counter = POWER_SAVE_TICKS
        end
        phone_previously_present = true
    else
        phone_previously_present = false

        if power_save_counter > COUNTDOWN_TICKS then
            oled_write_banner()

            -- Blink the temperature at 1Hz while it is over the warning level
            if temperature > TEMPERATURE_WARNING then
                temperature_blink_count = temperature_blink_count + 1

                if temperature_blink_count % 10 < 5 then
                    oled_write_text(string.format("    Temp: %0.2f *C", temperature), 2)
                else
                    oled_write_text(" ", 2)
                end
            else
                temperature_blink_count = 0
                oled_write_text(string.format("    Temp: %0.2f *C", temperature), 2)
            end

            -- And the same for the eCO2 reading. The row stays blank until
            -- the ENS160 has produced a valid reading
            if eco2 then
                if eco2 > ECO2_WARNING then
                    eco2_blink_count = eco2_blink_count + 1

                    if eco2_blink_count % 10 < 5 then
                        oled_write_text(string.format("    eCO2: %d ppm", eco2), 3)
                    else
                        oled_write_text(" ", 3)
                    end
                else
                    eco2_blink_count = 0
                    oled_write_text(string.format("    eCO2: %d ppm", eco2), 3)
                end
            end

            power_save_counter = power_save_counter - 1
        elseif power_save_counter == COUNTDOWN_TICKS then
            oled_clear()
            power_save_counter = power_save_counter - 1
        elseif power_save_counter >= 1 then
            oled_write_text("    Goin' to sleep", 1)
            oled_write_text(string.format("        in %d", power_save_counter // 10), 2)
            power_save_counter = power_save_counter - 1
        end
    end

    -- Report to the web service as JSON every 10 minutes. The counter starts
    -- at zero so that the first report goes out right away, and the air
    -- quality fields are omitted until the ENS160 has produced a valid reading
    if data_log_counter == 0 then
        print(string.format(
            "Reporting: %.2f C | %s | %d scans",
            temperature,
            eco2 and string.format("eCO2 %d ppm | TVOC %d ppb | AQI %d", eco2, tvoc, aqi)
                or "air quality warming up",
            total_scans))

        local body = json.encode {
            temperature = temperature,
            air_quality_index = aqi,
            carbon_dioxide = eco2,
            volatile_compounds = tvoc,
            total_scans = total_scans
        }

        local post_response, err = network.post(SERVER_URL, body, {
            headers = { ["Content-Type"] = "application/json" }
        })

        if not post_response then
            print("Send failed: " .. err)
        end

        data_log_counter = DATA_LOG_TICKS
    end

    data_log_counter = data_log_counter - 1

    device.sleep(TICK_SECONDS)
end
```

The S2 logs `MCP9808 manufacturer ID: 0x00 0x54` and `ENS160 part ID: 0x60 0x01`, then `Badge running. NFC tag is serving https://` followed by `NFC_URL`. It logs a line that starts `Reporting:` straight away and about every 10 minutes after, and `NFC scan number` with the count each time a phone scans the tag.

Your server receives a `POST` about every 10 minutes with these fields:

| Field | Value |
| --- | --- |
| `temperature` | Temperature in °C, from the MCP9808 |
| `air_quality_index` | Air quality index from 1 to 5, from the ENS160 |
| `carbon_dioxide` | eCO<sub>2</sub> in ppm, from the ENS160 |
| `volatile_compounds` | Total volatile organic compounds (TVOC) in ppb, from the ENS160 |
| `total_scans` | Phone scans since the code started |

The three ENS160 fields are left out until the ENS160 gives its first valid reading, and the `Reporting:` line says `air quality warming up` until then. The [ENS160 datasheet](https://cdn.sparkfun.com/assets/3/c/7/5/5/SC-001224-DS-7-ENS160-Datasheet.pdf) gives 3 minutes of warm-up after each power-on. A new ENS160 also needs an hour of initial start-up, which it repeats at each power-on until it has run for 24 hours without a break.

---

## How the code works

### Power and battery charging

[`device.power.battery.set_charger_cv_cc(4.2, 700)`](/pages/superstack/lua#configure-the-battery-charger) sets the charger to 4.2V and 700mA. A charge current above 150mA also lets the S2 draw up to 1A from the battery, as the [battery charger](/pages/s2-module#battery-charger) section explains. [`device.power.set_vout(3.3)`](/pages/superstack/lua#set-the-io-voltage-for-all-ports) raises the port supply from its 1.8V default to 3.3V, and the code waits 3 seconds for the boards to start.

`PORT_F` and `PORT_E` hold the `port` option that every I2C call passes, so each call reaches the right port. The [I2C functions](/pages/superstack/lua#i2c-communication) list the options.

### Check each board

The code checks each board before the main loop, and stops with an error if one is missing or wrong:

1. **OLED.** The SSD1309 has no ID register, so the code checks only that it acknowledges a display off command.
1. **MCP9808.** Register `0x06` holds the manufacturer ID, which always reads `0x00 0x54`.
1. **ENS160.** Register `0x00` holds the part ID, which always reads `0x60 0x01`.
1. **ST25DV16.** The first write to the tag's memory must succeed.

### Serve a web address from the ST25DV16 NFC tag

`setup_nfc()` writes an NDEF message, the format that phones read from an NFC tag, to the start of the ST25DV16's user memory. The first two bytes of the [I2C write](/pages/superstack/lua#write-bytes-to-an-i2c-device) are the memory address, `0x0000`. The message holds, in order:

1. A 4-byte capability container, `E1 40 40 00`, which marks the memory as holding NDEF data.
1. An NDEF message block, `03`, and its length.
1. One URI record. `D1 01` and the payload length start the record, `55` is the URI type, and `04` is the prefix code for `https://`, which the phone puts before `NFC_URL`.
1. `NFC_URL`.
1. A terminator, `FE`.

The tag keeps the message in its memory, so the code writes it once at start.

### Count phone scans

A phone's NFC field sets bit 4 of the ST25DV16's interrupt status register, `IT_STS_Dyn` at address `0x2005`. `read_phone()` writes the register address, then reads one byte. Reading the register clears it, so each read reports whether a field appeared since the last one.

The main loop counts a scan when a read reports a field and the read before it did not.

### Read the temperature from the MCP9808

`read_temperature()` reads 2 bytes from register `0x05`. They are a big-endian 13-bit two's complement value in units of 0.0625°C. The top three bits are alarm flags, so the code keeps the low 12 bits, divides by 16, and subtracts 256 when bit 12, the sign, is set. A failed read returns `nil`, and the loop keeps the last good temperature.

### Read air quality from the ENS160

`init_ens160()` starts the ENS160 and gives it the conditions to correct its readings for:

1. Writing `0x02` to the `OPMODE` register, `0x10`, starts standard gas sensing.
1. Register `0x13`, `TEMP_IN`, takes the temperature in Kelvin times 64. The code writes the MCP9808's first reading once.
1. Register `0x15`, `RH_IN`, takes the relative humidity in percent times 512. The badge has no humidity sensor, so the code writes 50%.

Each pass of the main loop, `read_ens160()` reads register `0x20`, `DEVICE_STATUS`. Its bits 3 and 2 are 0 only in normal operation, so the code skips any reading taken during warm-up or start-up. It then reads the air quality index from `0x21`, TVOC in ppb from `0x22`, and eCO<sub>2</sub> in ppm from `0x24`. The last two are 16-bit little-endian values. The loop keeps the last valid reading.

### Keep the ENS160 off the NFC tag's port

The ENS160 and the ST25DV16 both answer at I2C address 0x53, and the ST25DV16 also answers at 0x57 and 0x2D. Two devices with the same address on one port would both answer every transaction, and their replies would corrupt each other. Each S2 port has its own SDA and SCL pins, so the ENS160 on PORTE never sees the traffic for the tag on PORTF.

To put all four boards on PORTF, change the SparkFun ENS160's ADDR jumper to select 0x52. Then set `ENS160_ADDRESS` to `0x52` and `PORT_E` to `{ port = "PORTF" }`.

### Draw text on the SSD1309 OLED

The code writes straight to the SSD1309's memory over I2C. Every write starts with a control byte: `0x00` marks the bytes after it as commands, and `0x40` as pixel data.

- **Setup.** `oled_init()` sends the commands at the top of the code. They set the SSD1309 to drive 32 rows of pixels, as for a 128 × 32 panel, and to horizontal addressing, where each data byte moves the write position one column right. The panel stays off until the first scan, so it never shows random pixels. The SparkFun breakout's panel has 128 × 64 pixels, of which 128 × 56 are transparent, and SparkFun's library drives it with 64 rows and COM pins setting `0x12`, where this code uses 32 rows and `0x02`.
- **Rows.** The code treats the display as four text rows, numbered 0 to 3. Each row is a page of the SSD1309's memory: 128 columns, each one byte, which is a column of 8 pixels with bit 0 at the top. `oled_set_window()` points the write position at a range of pages.
- **Font.** `font` holds a 5 by 7 pixel glyph for each character the code prints, as 5 column bytes. `oled_write_text()` writes each glyph and a blank column, so a row fits 21 characters. A character missing from `font` shows as a space, so add a glyph for any new character you print. `*` draws a degree sign.
- **Banner.** `render_offset_text()` shifts text 4 pixels down, so it straddles rows 0 and 1. The code renders the `Silicon Witchery` banner once at start, because building it takes too long to repeat every 0.1 seconds. Change the text in the `BANNER_TOP, BANNER_BOTTOM` line to show your own name.
- **Memory.** The S2 has little memory for Lua. The code builds each row in a table and joins it once with `table.concat`, and builds the blank page once, instead of growing strings with `..` in a loop.

### What the display shows

The main loop runs every 0.1 seconds, plus the time its I2C transfers take. A scan turns the display on for 200 passes, about 20 seconds:

1. `Thanks for the scan!` and `Total scans:` with the count, for 1.5 seconds.
1. The `Silicon Witchery` banner, the temperature, such as `Temp: 23.50 *C`, and the eCO<sub>2</sub>, such as `eCO2: 600 ppm`, for 150 passes. The temperature blinks once a second above `TEMPERATURE_WARNING`, 26°C, and the eCO<sub>2</sub> blinks above `ECO2_WARNING`, 1000 ppm. The eCO<sub>2</sub> row stays blank until the ENS160 gives a valid reading.
1. `Goin' to sleep` and a countdown from `in 4` to `in 0`, for the last 50 passes.

The display then turns off until the next scan. `POWER_SAVE_TICKS` and `COUNTDOWN_TICKS` set how long it stays on.

### Report to your server

`data_log_counter` starts at 0, so the first report goes out as soon as the loop starts. The code then sets it to `DATA_LOG_TICKS`, 6000 passes, about 10 minutes. Each report logs a `Reporting:` line, and [`network.post`](/pages/superstack/lua#send-a-post-put-or-patch-request-to-a-web-service) sends the readings and the scan count to `SERVER_URL` as JSON.

---

## Errors

Errors that stop the code appear in the log after `Code crashed: main.lua:` and a line number, such as `Code crashed: main.lua:329: No response from the SSD1309 at address 0x3C on port F. Check the wiring`. Fix the cause, then start the code again with `superstack device start <imei>`.

| Log | Cause |
| --- | --- |
| `No response from the SSD1309 at address 0x3C on port F. Check the wiring` | Nothing answered at 0x3C on PORTF. Check the OLED's cable and that the chain starts at PORTF. |
| `No response from the MCP9808 at address 0x18 on port F. Check the wiring` | Nothing answered at 0x18 on PORTF. Check the MCP9808's cable. If you changed its address jumpers, set `MCP9808_ADDRESS` to match. |
| `Unexpected MCP9808 manufacturer ID. Expected 0x00 0x54` | A different device answered at 0x18. |
| `Failed to read the MCP9808` | The MCP9808 answered the check, then its first temperature read failed. Check the cable. |
| `No response from the ENS160 at address 0x53 on port E. Check the wiring` | Nothing answered at 0x53 on PORTE. Check that the ENS160's cable is in PORTE. If its ADDR jumper selects 0x52, set `ENS160_ADDRESS` to `0x52`. |
| `Unexpected ENS160 part ID. Expected 0x60 0x01` | A different device answered at 0x53 on PORTE. |
| `No response from the ST25DV at address 0x53 on port F. Check the wiring` | The NDEF write to the ST25DV16 failed. Check its cable. |
| `Send failed: ` and a reason | The `POST` failed, such as with `timeout` or `no credit`. The code tries again at the next report. |

---

## Spend less credit

Every `POST`, its response and every log line [spend credit](/pages/superstack/credit#what-spends-credit). This code posts and logs about every 10 minutes, and logs each scan. To spend less, raise `DATA_LOG_TICKS`, such as to `36000` for about an hour, and remove the `print` of each scan, because each report already carries the scan count.
