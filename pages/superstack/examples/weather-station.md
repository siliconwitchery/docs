---
title: Weather station
parent: S2 examples
grand_parent: "S2 & Superstack"
description: Build a weather station with an S2 Module, an SHT45 and a BMP280 that reports dew point and sea level pressure, and forecasts storms from pressure trends.
image: /assets/images/s2-module-annotated-masthead.png
nav_order: 13
---

# Build a weather station that forecasts storms
{: .no_toc }

---

This application measures temperature, humidity and air pressure every 10 seconds, and works out the dew point and the sea level pressure. It keeps 3 hours of pressure history, and forecasts the weather from how fast the pressure is changing. It posts every reading and the forecast to your server as JSON.

An S2 at a remote site, such as a farm, a mooring or a building site, can report the local weather and warn when a storm is on its way.

---

## Contents
{: .no_toc}

1. TOC
{:toc}

---

## What you need

- An S2 Module paired with a fleet. [Get started](/pages/s2-superstack) pairs one.
- An [Adafruit Sensirion SHT45 temperature and humidity sensor](https://www.digikey.com/en/products/detail/adafruit-industries-llc/5665/17831054). The [SHT4x datasheet](https://cdn-shop.adafruit.com/product-files/5665/5665_Datasheet_SHT4x.pdf) lists its commands.
- An [Adafruit BMP280 breakout](https://www.digikey.com/en/products/detail/adafruit-industries-llc/2651/5604371). The [BMP280 datasheet](https://cdn-shop.adafruit.com/datasheets/BST-BMP280-DS001-11.pdf) lists its registers.
- Two [Stemma QT or Qwiic cables](https://www.digikey.com/en/products/detail/adafruit-industries-llc/4210/10230021).
- A server with a public address that accepts a `POST`.

---

## Connect the sensors

Both sensors share the I2C bus on **PORTA**, at different addresses. Plug one cable into PORTA on the S2 and into either Stemma QT connector on the BMP280. Plug the other cable into the BMP280's free connector and into either connector on the SHT45. Either sensor can come first in the chain.

{% include diagrams/s2-examples-weather-station-wiring.svg title="Weather station wiring: a Stemma QT or Qwiic cable connects S2 PORTA to the BMP280, and a second cable connects the BMP280 to the SHT45. Both sensors share PORTA: pin 1 GND connects to GND, pin 2 VOUT1 to VIN, pin 3 A0 to SDA and pin 4 A1 to SCL." %}

To use jumper wires instead, connect both sensors' header pins to the same S2 pins:

| S2 PORTA pin | S2 signal | BMP280 header pin | SHT45 header pin |
| --- | --- | --- | --- |
| 1 | GND | GND | GND |
| 2 | V<sub>OUT1</sub> | VIN | VIN |
| 3 | A0, I2C SDA | SDI | SDA |
| 4 | A1, I2C SCL | SCK | SCL |

Leave the other header pins unconnected.

Mount the sensors in the shade, where air can flow around them, and out of the rain. Sunlight on the SHT45 raises its temperature reading.

---

## Upload the code

Save this code as `main.lua` and set `SERVER_URL` to an endpoint on your server. Set `ALTITUDE_M` to the site's elevation in meters. Upload it with `superstack dev <imei> main.lua`.

```lua
-- Weather station using an SHT45 (temperature / humidity) and a BMP280
-- (barometric pressure) connected to port A.
--
-- Along with the live readings, the app keeps a rolling history of the
-- pressure and watches its trend to forecast the weather. The thresholds
-- follow the standard meteorological rules of thumb for the 3 hour pressure
-- tendency: a fall of more than 1.5 hPa means deteriorating weather, more
-- than 3 hPa means rain is likely, and more than 6 hPa (or a fast fall on
-- top of already low pressure) is a strong storm signal. The data collected
-- is sent to a web service

-- Set this to the address of the web service that receives the readings
local SERVER_URL = "https://example.com/readings"

local SHT45_ADDRESS = 0x44

local PORT = { port = "PORTA" }

-- Set this to your elevation in meters so that the pressure can be converted
-- to its sea level equivalent. The forecast thresholds assume sea level values
local ALTITUDE_M = 0

-- Seconds between readings, and readings averaged into each history point.
-- Together these give one pressure history point per minute
local SAMPLE_INTERVAL = 10
local SAMPLES_PER_POINT = 6

-- Set the IO to 3.3V
device.power.set_vout(3.3)
device.sleep(0.1)

-- The BMP280 can sit at 0x77 or 0x76 depending on the SDO pin. Find it by
-- checking for its chip ID (0x58)
local BMP280_ADDRESS

for _, address in ipairs({ 0x77, 0x76 }) do
    local response = device.i2c.write_read(address, "\xD0", 1, PORT)
    if response.success and string.byte(response.data, 1) == 0x58 then
        BMP280_ADDRESS = address
        break
    end
end

if not BMP280_ADDRESS then
    error("No response with a valid chip ID from 0x77 or 0x76 on port A. Check the wiring")
end

print(string.format("BMP280 found at address 0x%02X", BMP280_ADDRESS))

-- Read register(s) from the BMP280
local function read_reg(reg, len)
    local response = device.i2c.write_read(BMP280_ADDRESS, string.char(reg), len or 1, PORT)
    if not response.success then return nil end
    return response.data
end

-- Soft reset
device.i2c.write(BMP280_ADDRESS, "\xE0\xB6", PORT)
device.sleep(0.1)

-- Read calibration data (24 bytes)
local cal = read_reg(0x88, 24)
if not cal then
    error("Failed to read BMP280 calibration data")
end

-- Temperature then pressure calibration, twelve little-endian 16-bit words.
-- In the format, < is little-endian, I2 is a uint16_t and i2 is an int16_t,
-- so only T1 and P1 are unsigned
local T1, T2, T3, P1, P2, P3, P4, P5, P6, P7, P8, P9 =
    string.unpack("<I2 i2 i2 I2 i2 i2 i2 i2 i2 i2 i2 i2", cal)

-- IIR filter x4 to smooth out door slams and gusts, which matters when we are
-- looking for hPa scale changes over hours
device.i2c.write(BMP280_ADDRESS, "\xF5\x08", PORT)

-- Compensation algorithm (Bosch datasheet)
local function compensate(adc_T, adc_P)
    -- Temperature compensation
    local var1 = (adc_T / 16384.0 - T1 / 1024.0) * T2
    local var2 = ((adc_T / 131072.0 - T1 / 8192.0) ^ 2) * T3
    local t_fine = var1 + var2
    local temp = t_fine / 5120.0

    -- Pressure compensation
    var1 = t_fine / 2.0 - 64000.0
    var2 = var1 * var1 * P6 / 32768.0
    var2 = var2 + var1 * P5 * 2.0
    var2 = var2 / 4.0 + P4 * 65536.0
    var1 = (P3 * var1 * var1 / 524288.0 + P2 * var1) / 524288.0
    var1 = (1.0 + var1 / 32768.0) * P1

    local press = 0
    if var1 ~= 0 then
        press = 1048576.0 - adc_P
        press = (press - var2 / 4096.0) * 6250.0 / var1
        var1 = P9 * press * press / 2147483648.0
        var2 = press * P8 / 32768.0
        press = press + (var1 + var2 + P7) / 16.0
    end

    return temp, press / 100.0 -- hPa
end

-- Trigger a one shot measurement and return temperature and pressure
local function read_bmp280()
    -- Forced mode, temperature oversampling x2, pressure oversampling x16
    device.i2c.write(BMP280_ADDRESS, "\xF4\x55", PORT)
    device.sleep(0.05)

    local raw = read_reg(0xF7, 6)
    if not raw then return nil end

    -- Pressure then temperature, 20 bits each across 6 bytes
    local press_msb, press_lsb, press_xlsb, temp_msb, temp_lsb, temp_xlsb = raw:byte(1, 6)
    local adc_P = (press_msb << 12) | (press_lsb << 4) | (press_xlsb >> 4)
    local adc_T = (temp_msb << 12) | (temp_lsb << 4) | (temp_xlsb >> 4)

    return compensate(adc_T, adc_P)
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
    device.i2c.write(SHT45_ADDRESS, "\xFD", PORT)
    device.sleep(0.01)
    local response = device.i2c.read(SHT45_ADDRESS, 6, PORT)
    if not response.success then return nil end

    local d = response.data
    if crc8(d:sub(1, 2)) ~= string.byte(d, 3) or crc8(d:sub(4, 5)) ~= string.byte(d, 6) then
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

-- Convert the station pressure to its sea level equivalent using the
-- international barometric formula
local function sea_level_pressure(pressure, temperature)
    return pressure /
        (1 - 0.0065 * ALTITUDE_M / (temperature + 0.0065 * ALTITUDE_M + 273.15)) ^ 5.257
end

-- Dew point using the Magnus formula. It has no value at 0% humidity, and
-- json.encode raises an error on the NaN the formula would give, so the dew
-- point is left out instead
local function dew_point(temperature, humidity)
    if humidity == 0 then return nil end

    local gamma = (17.62 * temperature) / (243.12 + temperature) + math.log(humidity / 100)
    return (243.12 * gamma) / (17.62 - gamma)
end

-- Rolling pressure history, one point per minute, 3 hours deep
local history = {}
local HISTORY_MAX = 181

-- Pressure change compared to a number of minutes ago, or nil if we don't
-- have enough history yet
local function tendency(minutes)
    if #history <= minutes then return nil end
    return history[#history] - history[#history - minutes]
end

-- Forecast from the sea level pressure and its 1 and 3 hour tendencies.
-- Returns a severity level from 0 (settled) to 4 (storm) and a description
local function forecast(pressure, change_1h, change_3h)
    local falling_fast_1h = change_1h ~= nil and change_1h <= -1.2
    local falling_fast_3h = change_3h ~= nil and change_3h <= -3.0

    if (change_3h ~= nil and change_3h <= -6.0) or (falling_fast_1h and pressure <= 1000) then
        return 4, "Storm warning: pressure falling very fast"
    end

    if falling_fast_3h or falling_fast_1h then
        if pressure <= 1006 then
            return 4, "Storm likely: fast fall from already low pressure"
        end
        return 3, "Rain likely soon: pressure falling fast"
    end

    if change_3h ~= nil and change_3h <= -1.5 then
        return 2, "Deteriorating: pressure falling steadily"
    end

    if change_3h ~= nil and change_3h >= 1.5 then
        return 1, "Improving: pressure rising"
    end

    -- Pressure is steady, or we don't have enough history yet
    if pressure >= 1022 then return 0, "Settled and fair" end
    if pressure <= 1000 then return 2, "Staying unsettled" end
    return 1, "No significant change"
end

print("Weather station running. Forecasts improve after 3 hours of data")

local accumulated_pressure = 0
local accumulated_samples = 0

while true do
    local temperature, humidity = read_sht45()
    local _, pressure = read_bmp280()

    if temperature and pressure then
        local sea_level = sea_level_pressure(pressure, temperature)
        local dew = dew_point(temperature, humidity)

        -- Average readings into one history point per minute
        accumulated_pressure = accumulated_pressure + sea_level
        accumulated_samples = accumulated_samples + 1

        if accumulated_samples >= SAMPLES_PER_POINT then
            table.insert(history, accumulated_pressure / accumulated_samples)
            if #history > HISTORY_MAX then
                table.remove(history, 1)
            end
            accumulated_pressure = 0
            accumulated_samples = 0
        end

        local change_1h = tendency(60)
        local change_3h = tendency(180)

        local level, description = forecast(sea_level, change_1h, change_3h)

        print(string.format(
            "%.2f hPa raw, %.2f hPa at sea level | history %d/%d | 3h change: %s | %s",
            pressure, sea_level, #history, HISTORY_MAX,
            change_3h and string.format("%+.2f hPa", change_3h) or "n/a",
            description))

        -- Send the values to the web service as JSON. The tendencies are
        -- omitted until enough history has been collected
        local body = json.encode {
            temperature = temperature,
            humidity = humidity,
            dew_point = dew,
            pressure = pressure,
            sea_level_pressure = sea_level,
            pressure_change_1h = change_1h,
            pressure_change_3h = change_3h,
            forecast_level = level,
            forecast = description
        }

        local post_response, err = network.post(SERVER_URL, body, {
            headers = { ["Content-Type"] = "application/json" }
        })

        if not post_response then
            print("Send failed: " .. err)
        end
    else
        print("Sensor read failed")
    end

    device.sleep(SAMPLE_INTERVAL)
end
```

The S2 logs `BMP280 found at address 0x77`, then `Weather station running. Forecasts improve after 3 hours of data`. Every 10 seconds it then logs a line with the measured pressure, the sea level pressure, the number of history points, the 3 hour change and the forecast. With `ALTITUDE_M` set to `40`, a line from the first minutes looks like this:

```
1008.42 hPa raw, 1013.21 hPa at sea level | history 12/181 | 3h change: n/a | No significant change
```

Every 10 seconds, your server receives a `POST` with these fields:

| Field | Value |
| --- | --- |
| `temperature` | Temperature in °C, from the SHT45 |
| `humidity` | Relative humidity in %, from the SHT45 |
| `dew_point` | Dew point in °C. Absent at 0% humidity |
| `pressure` | Pressure at the sensor in hPa |
| `sea_level_pressure` | Pressure converted to sea level in hPa |
| `pressure_change_1h` | Sea level pressure change over the last hour in hPa. Absent for the first hour |
| `pressure_change_3h` | Sea level pressure change over the last 3 hours in hPa. Absent for the first 3 hours |
| `forecast_level` | From 0 for settled to 4 for a storm |
| `forecast` | The forecast as text |

---

## How the code works

1. **Power.** [`device.power.set_vout(3.3)`](/pages/superstack/lua#set-the-io-voltage-for-all-ports) raises the port supply from its 1.8V default to 3.3V.
1. **Find the BMP280.** A BMP280 answers at `0x77`, or at `0x76` if its SDO pin is pulled low. The code reads the chip ID register, `0xD0`, at each address with [`device.i2c.write_read`](/pages/superstack/lua#write-then-read-bytes-from-an-i2c-device), and uses the first that holds `0x58`.
1. **Set up the BMP280.** The code resets the BMP280 and reads its calibration, as the [BMP280 example](/pages/superstack/examples/bmp280#how-the-code-works) does. Writing `0x08` to the config register, `0xF5`, turns on the BMP280's filter with a coefficient of 4. The filter smooths out short pressure changes, such as a door slamming or a gust of wind, which would hide a slow trend.
1. **Measure pressure.** `read_bmp280()` writes `0x55` to register `0xF4`, which starts one measurement in forced mode, with 2 samples per temperature reading and 16 per pressure reading. After 50ms it reads the raw values and converts them to °C and hPa with `compensate()`, the same formula as the BMP280 example. The BMP280 then sleeps until the next measurement.
1. **Measure temperature and humidity.** `read_sht45()` sends the SHT45 command `0xFD`, which starts a high precision measurement, waits 10ms and reads 6 bytes. They hold the raw temperature, its CRC byte, the raw humidity and its CRC byte. `crc8()` checks each CRC byte, and a mismatch discards the reading. The code then converts the raw values with the SHT45 formulas, `temperature = -45 + 175 × raw / 65535` in °C and `humidity = -6 + 125 × raw / 65535` in %, and limits humidity to 0 to 100%.
1. **Derive the dew point and the sea level pressure.** See [Sea level pressure and dew point](#sea-level-pressure-and-dew-point).
1. **Record the pressure.** The code adds the sea level pressure to the history. See [Pressure history](#pressure-history).
1. **Forecast.** `forecast()` turns the pressure and its changes over 1 and 3 hours into a level and a description. See [Storm forecast](#storm-forecast).
1. **Send.** [`network.post`](/pages/superstack/lua#send-a-post-put-or-patch-request-to-a-web-service) sends the readings and the forecast to `SERVER_URL` as JSON, then the loop waits `SAMPLE_INTERVAL` seconds. A field whose value is `nil` is left out of the JSON.

Both sensors measure temperature. The code uses the BMP280's temperature only inside `compensate()`, and the SHT45's temperature for everything else.

### Sea level pressure and dew point

Pressure falls with height, by about 1 hPa for every 8 meters near sea level. Weather maps and the forecast rules use pressure at sea level, so `sea_level_pressure()` converts the measured pressure with the international barometric formula:

```
sea level pressure = pressure / (1 - 0.0065 × ALTITUDE_M / (temperature + 0.0065 × ALTITUDE_M + 273.15)) ^ 5.257
```

With `ALTITUDE_M` at its default of `0`, the sea level pressure equals the measured pressure. Set it to the site's elevation, or the forecast reads every site above sea level as low pressure.

`dew_point()` uses the Magnus formula, with `γ = 17.62 × T / (243.12 + T) + ln(RH / 100)`:

```
dew point = 243.12 × γ / (17.62 - γ)
```

The formula has no value at 0% humidity, so the code leaves `dew_point` out of the JSON then.

### Pressure history

The code adds the sea level pressure of 6 readings and stores their average as one point in `history`. `history` keeps the latest 181 points. `tendency(minutes)` returns the newest point minus the point that many points older, or `nil` until the history is long enough.

Each pass of the loop takes 10 seconds plus the time the sensors and the `POST` take, because `network.post` waits for the answer. A point therefore spans a little more than a minute, and the 1 and 3 hour changes cover a little more than 1 and 3 hours. A slow web service stretches them further, because Superstack [waits up to 8 seconds](/pages/superstack/api#receive-requests-from-a-device) for its answer.

The history lives in memory, so it starts empty each time the code starts. The 1 hour change appears after an hour, and the 3 hour change after 3 hours.

To change how often the S2 measures, keep `SAMPLE_INTERVAL × SAMPLES_PER_POINT` at 60 seconds, because `tendency()` counts points as minutes. For one reading a minute, set `SAMPLE_INTERVAL` to `60` and `SAMPLES_PER_POINT` to `1`.

### Storm forecast

The forecast follows the meteorological rules of thumb for how fast pressure falls. The code checks these rules in order, and the first one that matches sets the forecast. Pressure is the sea level pressure:

| Level | `forecast` | Rule |
| --- | --- | --- |
| 4 | `Storm warning: pressure falling very fast` | Pressure fell 6 hPa or more in 3 hours, or fell 1.2 hPa or more in 1 hour to 1000 hPa or lower |
| 4 | `Storm likely: fast fall from already low pressure` | Pressure fell 3 hPa or more in 3 hours, or 1.2 hPa or more in 1 hour, and is 1006 hPa or lower |
| 3 | `Rain likely soon: pressure falling fast` | Pressure fell 3 hPa or more in 3 hours, or 1.2 hPa or more in 1 hour |
| 2 | `Deteriorating: pressure falling steadily` | Pressure fell 1.5 hPa or more in 3 hours |
| 1 | `Improving: pressure rising` | Pressure rose 1.5 hPa or more in 3 hours |
| 0 | `Settled and fair` | Pressure is 1022 hPa or higher |
| 2 | `Staying unsettled` | Pressure is 1000 hPa or lower |
| 1 | `No significant change` | Any other case |

Until the history is long enough, a rule that needs a change doesn't match. For the first hour, the forecast comes from the pressure alone.

To adapt the forecast, change the thresholds in `forecast()`. Your server can act on `forecast_level`, such as by sending an alert at level 3 or 4.

---

## Errors

Errors that stop the code appear in the log after `Code crashed: main.lua:` and a line number, such as `Code crashed: main.lua:45: No response with a valid chip ID from 0x77 or 0x76 on port A. Check the wiring`. Fix the cause, then start the code again with `superstack device start <imei>`.

| Log | Cause |
| --- | --- |
| `No response with a valid chip ID from 0x77 or 0x76 on port A. Check the wiring` | No BMP280 answered on PORTA. Check the cables and that the chain starts at PORTA. A BME280 has chip ID `0x60`, so this code doesn't find one. |
| `Failed to read BMP280 calibration data` | The BMP280 stopped answering after it was found. Check the cables. |
| `Sensor read failed` | The SHT45 or the BMP280 did not answer, or the SHT45's CRC check failed. The code sends nothing that cycle and tries again 10 seconds later. If every reading fails, check the cables. |
| `Send failed: ` and a reason | The `POST` failed, such as with `timeout` or `no credit`. |

---

## Spend less credit

Every `POST`, its response and every log line [spend credit](/pages/superstack/credit#what-spends-credit). This code posts and logs every 10 seconds. To spend less, set `SAMPLE_INTERVAL` to `60` and `SAMPLES_PER_POINT` to `1`, which keeps about one history point a minute, and remove the `print` of each reading. Pressure changes over hours, so the forecast stays as good.
