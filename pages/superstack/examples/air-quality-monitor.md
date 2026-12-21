---
title: Air quality monitor
parent: S2 examples
grand_parent: "S2 & Superstack"
description: Measure indoor air quality with an S2 Module, an ENS160 and an SHT45, switch a fan with a relay when the air gets bad, and post the readings as JSON.
image: /assets/images/s2-module-annotated-masthead.png
nav_order: 11
---

# Build an air quality monitor that controls a fan
{: .no_toc }

---

This application measures temperature, humidity, equivalent CO<sub>2</sub> (eCO<sub>2</sub>), total volatile organic compounds (TVOC) and an air quality index every 3 seconds. It switches a fan on through a relay when the air gets bad, and off once the air recovers. It posts every reading to your server as JSON.

An S2 in a workshop, classroom or meeting room can log its air quality and run an extractor fan when the air gets stale.

---

## Contents
{: .no_toc}

1. TOC
{:toc}

---

## What you need

- An S2 Module paired with a fleet. [Get started](/pages/s2-superstack) pairs one.
- A [SparkFun Indoor Air Quality Sensor - ENS160 (Qwiic)](https://www.digikey.com/en/products/detail/sparkfun-electronics/20844/17051399). The [ENS160 datasheet](https://cdn.sparkfun.com/assets/3/c/7/5/5/SC-001224-DS-7-ENS160-Datasheet.pdf) lists its registers.
- An [Adafruit Sensirion SHT45 temperature and humidity sensor](https://www.digikey.com/en/products/detail/adafruit-industries-llc/5665/17831054). The [SHT4x datasheet](https://cdn-shop.adafruit.com/product-files/5665/5665_Datasheet_SHT4x.pdf) lists its commands.
- An [Adafruit Power Relay FeatherWing](https://www.digikey.com/en/products/detail/adafruit-industries-llc/3191/6193590). Its relay is an Omron G5LE, and the [G5LE datasheet](https://cdn-shop.adafruit.com/product-files/3191/G5LE-14-DC3-Omron-datasheet-10841140.pdf) lists its contact ratings.
- Two [Stemma QT or Qwiic cables](https://www.digikey.com/en/products/detail/adafruit-industries-llc/4210/10230021).
- A [Stemma QT or Qwiic cable with male header pins](https://www.digikey.com/en/products/detail/adafruit-industries-llc/4209/10230003) on the other end.
- A fan and its power supply.
- A server with a public address that accepts a `POST`.

---

## Connect the sensors and the relay

1. Plug one Stemma QT cable into **PORTF** on the S2 and into either Qwiic connector on the ENS160.
1. Plug the other Stemma QT cable into **PORTE** on the S2 and into either Stemma QT connector on the SHT45.
1. Plug the header cable into **PORTA** on the S2. Solder its black, red and blue wires to the FeatherWing's **GND**, **3V** and **Signal** pads. Leave the yellow wire unconnected.
1. Wire the fan's supply through the relay's **COM** and **NO** terminals, so the fan runs while the relay is on.

{% include diagrams/s2-examples-air-quality-monitor-wiring.svg title="Air quality monitor wiring: a Stemma QT or Qwiic cable connects S2 PORTF to the ENS160: pin 1 GND to GND, pin 2 VOUT2 to 3V3, pin 3 F0 to SDA and pin 4 F1 to SCL. A second Stemma QT or Qwiic cable connects S2 PORTE to the SHT45: pin 1 GND to GND, pin 2 VOUT2 to VIN, pin 3 E0 to SDA and pin 4 E1 to SCL. A Stemma QT to male header cable connects S2 PORTA to the Power Relay FeatherWing: the black wire from pin 1 GND to the GND pad, the red wire from pin 2 VOUT1 to the 3V pad, and the blue wire from pin 3 A0 to the Signal pad. The yellow wire from pin 4 A1 is not connected." %}

To use jumper wires for the sensors instead, connect their header pins:

| S2 PORTF pin | S2 signal | ENS160 header pin |
| --- | --- | --- |
| 1 | GND | GND |
| 2 | V<sub>OUT2</sub> | 3V3 |
| 3 | F0, I2C SDA | SDA |
| 4 | F1, I2C SCL | SCL |

| S2 PORTE pin | S2 signal | SHT45 header pin |
| --- | --- | --- |
| 1 | GND | GND |
| 2 | V<sub>OUT2</sub> | VIN |
| 3 | E0, I2C SDA | SDA |
| 4 | E1, I2C SCL | SCL |

Leave the other header pins unconnected.

The relay connects to PORTA:

| S2 PORTA pin | S2 signal | Cable wire | FeatherWing pad |
| --- | --- | --- | --- |
| 1 | GND | Black | GND |
| 2 | V<sub>OUT1</sub> | Red | 3V |
| 3 | A0 | Blue | Signal |
| 4 | A1 | Yellow | Not connected |

The Signal pad drives the relay directly, so leave the FeatherWing's pin selection jumpers open. The relay turns on while A0 is high, which connects COM to NO and lights the FeatherWing's red LED.

While the relay is on, its coil draws about 100mA from V<sub>OUT1</sub>. That is the most V<sub>OUT1</sub> supplies across PORTA, PORTB and PORTC, as the [S2 power outputs](/pages/s2-module#power-outputs) table lists, so connect nothing else to those ports. The sensors use V<sub>OUT2</sub> on PORTE and PORTF.

{: .warning }
> The relay can switch mains voltage, which can kill. Have a qualified electrician wire a mains fan.

---

## Upload the code

Save this code as `main.lua`, set `SERVER_URL` to an endpoint on your server, and upload it with `superstack dev <imei> main.lua`.

```lua
-- Air quality monitor using an SHT45 (temperature / humidity) on port E and
-- an ENS160 (eCO2 / TVOC / AQI) on port F, with a fan relay on pin A0.
--
-- The SHT45 readings are fed into the ENS160 so its gas measurements are
-- compensated for ambient conditions. The fan switches on when the air gets
-- bad and off once it recovers, with hysteresis so it doesn't flap around
-- the thresholds. All readings are sent to a web service

-- Set this to the address of the web service that receives the readings
local SERVER_URL = "https://example.com/readings"

local SHT45_ADDRESS = 0x44
local ENS160_ADDRESS = 0x53

local SHT45_PORT = { port = "PORTE" }
local ENS160_PORT = { port = "PORTF" }

local FAN_PIN = "A0"

-- The fan turns on when either level rises above its on threshold, and off
-- again only once both have fallen below their off thresholds
local ECO2_FAN_ON = 800 -- ppm
local ECO2_FAN_OFF = 700
local TVOC_FAN_ON = 2200 -- ppb
local TVOC_FAN_OFF = 2000

-- Seconds between readings
local SAMPLE_INTERVAL = 3

-- Set the IO to 3.3V
device.power.set_vout(3.3)
device.sleep(0.1)

-- Start with the fan off to match the fan_running state below
device.digital.set_output(FAN_PIN, false)

-- Read register(s) from the ENS160
local function ens160_read(reg, len)
    local response = device.i2c.write_read(ENS160_ADDRESS, string.char(reg), len, ENS160_PORT)
    if not response.success then return nil end
    return response.data
end

-- Probe the PART_ID register (0x00), which always reads 0x60 0x01
local part_id = ens160_read(0x00, 2)

if not part_id then
    error("No response from the ENS160 at address 0x53 on port F. Check the wiring")
end

print(string.format("ENS160 part ID: 0x%02X 0x%02X", string.byte(part_id, 1), string.byte(part_id, 2)))

-- In the format, < is little-endian and I2 is a uint16_t
if string.unpack("<I2", part_id) ~= 0x0160 then
    error("Unexpected ENS160 part ID. Expected 0x60 0x01")
end

-- OPMODE 0x02 = standard gas sensing mode
if not device.i2c.write(ENS160_ADDRESS, "\x10\x02", ENS160_PORT).success then
    error("Failed to start ENS160 gas sensing")
end

-- Sensirion CRC-8: polynomial 0x31, initial value 0xFF
local function crc8(data)
    local crc = 0xFF
    for i = 1, #data do
        crc = crc ~ string.byte(data, i)
        for _ = 1, 8 do
            if crc & 0x80 ~= 0 then
                crc = ((crc << 1) & 0xFF) ~ 0x31
            else
                crc = (crc << 1) & 0xFF
            end
        end
    end
    return crc
end

-- Measure temperature and humidity in high precision mode
local function read_sht45()
    device.i2c.write(SHT45_ADDRESS, "\xFD", SHT45_PORT)
    device.sleep(0.01)
    local response = device.i2c.read(SHT45_ADDRESS, 6, SHT45_PORT)
    if not response.success then return nil end

    local d = response.data
    if crc8(d:sub(1, 2)) ~= string.byte(d, 3) or crc8(d:sub(4, 5)) ~= string.byte(d, 6) then
        print(string.format("SHT45 CRC check failed on: 0x%02X 0x%02X 0x%02X 0x%02X 0x%02X 0x%02X", d:byte(1, 6)))
        return nil
    end

    -- Two big-endian uint16_t readings, each followed by its CRC byte
    local raw_temperature = string.unpack(">I2", d, 1)
    local raw_humidity = string.unpack(">I2", d, 4)

    local temperature = -45 + (175 * (raw_temperature / 65535))
    local humidity = -6 + (125 * (raw_humidity / 65535))

    if humidity < 0 then humidity = 0 end
    if humidity > 100 then humidity = 100 end

    return temperature, humidity
end

-- Feed the ambient conditions to the ENS160 so its gas measurements are
-- compensated. TEMP_IN (0x13) is Kelvin x 64 and RH_IN (0x15) is %RH x 512,
-- each written as the register (B, a uint8_t) then a little-endian uint16_t
local function write_ens160_ambient(temperature, humidity)
    local kelvin = math.floor((temperature + 273.15) * 64 + 0.5)
    local rh = math.floor(humidity * 512 + 0.5)

    device.i2c.write(ENS160_ADDRESS, string.pack("<B I2", 0x13, kelvin), ENS160_PORT)
    device.i2c.write(ENS160_ADDRESS, string.pack("<B I2", 0x15, rh), ENS160_PORT)
end

-- Read the air quality data if a fresh measurement is ready. Returns the
-- readings (or nil) along with the validity flag from DEVICE_STATUS:
-- 0 = normal, 1 = warm-up, 2 = initial start-up, 3 = output invalid
local function read_ens160()
    local status = ens160_read(0x20, 1)
    if not status then return nil end

    local validity = (string.byte(status, 1) >> 2) & 0x03

    -- Skip the cycle when NEWDAT (bit 1) shows no new measurement, or when
    -- the sensor flags its output as invalid
    if string.byte(status, 1) & 0x02 == 0 or validity == 3 then
        return nil, validity
    end

    -- DATA_AQI, DATA_TVOC and DATA_ECO2 sit at consecutive registers 0x21-0x25
    -- as a uint8_t followed by two little-endian uint16_t values
    local data = ens160_read(0x21, 5)
    if not data then return nil end

    local aqi, tvoc, eco2 = string.unpack("<B I2 I2", data)
    aqi = aqi & 0x07

    return { aqi = aqi, tvoc = tvoc, eco2 = eco2 }, validity
end

local fan_running = false

-- Switch the fan with hysteresis, only touching the pin when the state changes
local function update_fan(eco2, tvoc)
    if fan_running then
        if eco2 < ECO2_FAN_OFF and tvoc < TVOC_FAN_OFF then
            fan_running = false
            device.digital.set_output(FAN_PIN, false)
        end
    elseif eco2 > ECO2_FAN_ON or tvoc > TVOC_FAN_ON then
        fan_running = true
        device.digital.set_output(FAN_PIN, true)
    end
end

print("Air quality monitor running")

local last_validity

while true do
    local temperature, humidity = read_sht45()

    if temperature then
        write_ens160_ambient(temperature, humidity)
    else
        print("SHT45 read failed")
    end

    local air, validity = read_ens160()

    -- Report warm-up states once when they change rather than every reading
    if validity and validity ~= last_validity then
        if validity == 1 then
            print("ENS160 warming up, readings may be inaccurate for a few minutes")
        elseif validity == 2 then
            print("ENS160 in initial start-up phase, readings may be inaccurate")
        elseif validity == 3 then
            print("ENS160 output invalid, skipping readings")
        elseif last_validity then
            print("ENS160 ready")
        end
        last_validity = validity
    end

    if air then
        update_fan(air.eco2, air.tvoc)

        -- Send the values to the web service as JSON. Temperature and
        -- humidity are omitted if the SHT45 read failed this cycle
        local body = json.encode {
            temperature = temperature,
            humidity = humidity,
            air_quality_index = air.aqi,
            carbon_dioxide = air.eco2,
            volatile_compounds = air.tvoc,
            fan_running = fan_running
        }

        local post_response, err = network.post(SERVER_URL, body, {
            headers = { ["Content-Type"] = "application/json" }
        })

        if not post_response then
            print("Send failed: " .. err)
        end
    elseif not validity then
        print("ENS160 read failed")
    end

    device.sleep(SAMPLE_INTERVAL)
end
```

The S2 logs `ENS160 part ID: 0x60 0x01`, then `Air quality monitor running`. For its first 3 minutes after power-on, the ENS160 warms up, and the S2 logs `ENS160 warming up, readings may be inaccurate for a few minutes`, then `ENS160 ready`. After that, the S2 logs only when something changes or fails.

About every 3 seconds, your server receives a `POST` with these fields:

| Field | Value |
| --- | --- |
| `temperature` | Temperature in °C. Absent if the SHT45 read failed |
| `humidity` | Relative humidity in %. Absent if the SHT45 read failed |
| `air_quality_index` | The ENS160's air quality index, from 1 for excellent to 5 for unhealthy |
| `carbon_dioxide` | eCO<sub>2</sub> in ppm |
| `volatile_compounds` | TVOC in ppb |
| `fan_running` | `true` while the relay is on |

---

## How the code works

1. **Power.** [`device.power.set_vout(3.3)`](/pages/superstack/lua#set-the-io-voltage-for-all-ports) raises the port supply from its 1.8V default to 3.3V, for both sensors and the relay coil. [`device.digital.set_output`](/pages/superstack/lua#set-or-clear-a-digital-output-on-a-pin) then sets A0 low, so the fan starts off.
1. **Check the ENS160.** The code reads the `PART_ID` register, `0x00`, which always holds `0x60 0x01` on an ENS160. A missing answer or another value stops the code with an error. Every [`device.i2c`](/pages/superstack/lua#i2c-communication) call passes `port`, because the sensors are not on the default PORTA.
1. **Start gas sensing.** Writing `0x02` to the `OPMODE` register, `0x10`, puts the ENS160 in standard gas sensing mode.
1. **Measure temperature and humidity.** Each cycle, the code sends the SHT45 command `0xFD`, which starts a high precision measurement, waits 10ms and reads 6 bytes. They hold the raw temperature, its CRC byte, the raw humidity and its CRC byte. `crc8()` checks each CRC byte, and a mismatch discards the reading. The code then converts the raw values with the SHT45 formulas, `temperature = -45 + 175 × raw / 65535` in °C and `humidity = -6 + 125 × raw / 65535` in %, and limits humidity to 0 to 100%.
1. **Compensate the gas readings.** `write_ens160_ambient()` writes the temperature and humidity to the ENS160, so its gas readings account for the conditions in the room. See [Ambient compensation](#ambient-compensation).
1. **Read the air quality.** `read_ens160()` reads the `DEVICE_STATUS` register, `0x20`. When it shows a new measurement, the code reads 5 bytes from `0x21`: the air quality index, then TVOC and eCO<sub>2</sub> as little-endian 16-bit values. See [Warm-up and validity](#warm-up-and-validity).
1. **Switch the fan.** `update_fan()` compares eCO<sub>2</sub> and TVOC with the thresholds and switches A0. See [Fan control](#fan-control).
1. **Send.** [`network.post`](/pages/superstack/lua#send-a-post-put-or-patch-request-to-a-web-service) sends the readings to `SERVER_URL` as JSON and waits for the answer, then the loop waits `SAMPLE_INTERVAL` seconds.

### Ambient compensation

The ENS160's gas readings depend on temperature and humidity, and the ENS160 compensates for the values written to two of its registers. Every cycle, the code writes the SHT45's latest reading into them:

| Register | Value | At 25°C and 50% |
| --- | --- | --- |
| `TEMP_IN`, `0x13` | `(temperature + 273.15) × 64`, the temperature in kelvin × 64 | `19082` |
| `RH_IN`, `0x15` | `humidity × 512` | `25600` |

`string.pack("<B I2", register, value)` builds each write: the register address as one byte, then the value as a little-endian 16-bit integer. If the SHT45 read fails, the code skips the update for that cycle and logs `SHT45 read failed`.

Place the SHT45 close to the ENS160, so that both measure the same air.

### Warm-up and validity

Bits 2 and 3 of `DEVICE_STATUS` hold the ENS160's validity flag, and bit 1, `NEWDAT`, shows a new measurement:

| Validity | Meaning | What the code does |
| --- | --- | --- |
| 0 | Operating normally | Sends each new reading |
| 1 | Warm-up, for the first 3 minutes after power-on | Logs `ENS160 warming up, readings may be inaccurate for a few minutes`, and sends each new reading |
| 2 | Initial start-up, for the first hour of a new sensor | Logs `ENS160 in initial start-up phase, readings may be inaccurate`, and sends each new reading |
| 3 | No valid output | Logs `ENS160 output invalid, skipping readings`, and sends nothing |

The code logs each state once, when it changes, and logs `ENS160 ready` when a later state returns to 0. A cycle without a new measurement sends nothing.

A new ENS160 records the end of its initial start-up only after 24 hours of continuous operation. Powered off before then, it starts its initial start-up again at the next power-on.

To ignore readings until the ENS160 is ready, send only when `validity` is 0.

### Fan control

The fan turns on when eCO<sub>2</sub> rises above `ECO2_FAN_ON` or TVOC rises above `TVOC_FAN_ON`. It turns off only once eCO<sub>2</sub> has fallen below `ECO2_FAN_OFF` and TVOC below `TVOC_FAN_OFF`:

| Reading | Fan on above | Fan off below |
| --- | --- | --- |
| eCO<sub>2</sub> | 800 ppm | 700 ppm |
| TVOC | 2200 ppb | 2000 ppb |

The gap between each pair of thresholds is hysteresis. A reading that hovers around one threshold would otherwise switch the fan on and off every few seconds. With the gap, the fan stays on until the air has clearly improved.

`fan_running` holds the fan's state, and the code changes A0 only when the state changes.

To adapt the fan control:

- Change the four constants. Keep each off threshold below its on threshold. A wider gap switches the fan less often. The ENS160 datasheet rates 800 to 1000 ppm eCO<sub>2</sub> as fair air, where it suggests optional ventilation, and above 1000 ppm as poor.
- To control a heater, a light or a pump instead, wire it to the relay in place of the fan.

---

## Errors

Errors that stop the code appear in the log after `Code crashed: main.lua:` and a line number, such as `Code crashed: main.lua:48: No response from the ENS160 at address 0x53 on port F. Check the wiring`. Fix the cause, then start the code again with `superstack device start <imei>`.

| Log | Cause |
| --- | --- |
| `No response from the ENS160 at address 0x53 on port F. Check the wiring` | Nothing answered on PORTF. Check the cable and that it is in PORTF. If the ENS160's address jumper is set to `0x52`, set `ENS160_ADDRESS` to `0x52`. |
| `Unexpected ENS160 part ID. Expected 0x60 0x01` | A different chip answered at `0x53` on PORTF. |
| `Failed to start ENS160 gas sensing` | The ENS160 stopped answering after the check. Check the cable. |
| `SHT45 CRC check failed on: ` and 6 bytes | The SHT45's answer was corrupted, such as by a loose cable or electrical noise. The code logs `SHT45 read failed` and tries again next cycle. |
| `SHT45 read failed` | The SHT45 did not answer or failed its CRC check. Check the cable and that it is in PORTE. The code sends the cycle's gas readings without temperature and humidity. |
| `ENS160 output invalid, skipping readings` | The ENS160 flagged its readings as invalid, because its sensor signals are out of range. The code sends nothing until the flag clears. |
| `ENS160 read failed` | One ENS160 read failed. The code tries again next cycle. |
| `Send failed: ` and a reason | The `POST` failed, such as with `timeout` or `no credit`. |

If the fan never switches, check that the relay's LED lights when A0 is high, and that the fan is wired through COM and NO.

---

## Spend less credit

Every `POST`, its response and every log line [spend credit](/pages/superstack/credit#what-spends-credit). This code posts every 3 seconds, and logs only on a change or a failure. To spend less, raise `SAMPLE_INTERVAL`, such as to `60`. The fan then reacts within a minute of a change in the air.
