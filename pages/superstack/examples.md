---
title: S2 examples
parent: "S2 & Superstack"
description: Complete S2 Module examples, each with the parts to buy, the wiring, the Lua code and how it works.
image: /assets/images/s2-module-annotated-masthead.png
nav_order: 2
has_children: true
has_toc: false
---

# S2 Module examples
{: .no_toc }

---

Each example is complete. Its page lists the parts, shows the wiring, gives the code to upload and explains how it works. Each part links to DigiKey where DigiKey sells it, so the S2 and the parts for a project fit in one order. The [S2 datasheet](/pages/s2-module#cables-antennas-and-batteries) lists the cables, antennas and batteries that fit each S2 connector. With [Superstack in your AI app](/pages/s2-superstack#step-1-add-superstack-to-your-ai-app), ask it to build any of them for you, or to adapt one to your own parts. The [Lua reference](/pages/superstack/lua) shows how to call each function on its own.

---

## Sensor examples

Each sensor example reads one sensor and posts the readings to your server as JSON.

| Example | Reads | Sensor |
| --- | --- | --- |
| [BMP280 pressure](/pages/superstack/examples/bmp280) | Temperature and air pressure | [Adafruit BMP280](https://www.digikey.com/en/products/detail/adafruit-industries-llc/2651/5604371) |
| [INA237 power](/pages/superstack/examples/ina237) | Bus voltage, current and power | [Adafruit INA237](https://www.digikey.com/en/products/detail/adafruit-industries-llc/6340/26761415) |
| [MCP9808 temperature](/pages/superstack/examples/mcp9808) | Temperature | [Adafruit MCP9808](https://www.digikey.com/en/products/detail/adafruit-industries-llc/5027/14291401) |
| [MLX90393 magnetic](/pages/superstack/examples/mlx90393) | Magnetic field in X, Y and Z | [Adafruit MLX90393](https://www.digikey.com/en/products/detail/adafruit-industries-llc/4022/9924180) |
| [VL53L0X distance](/pages/superstack/examples/vl53l0x) | Distance in millimetres | [Adafruit VL53L0X](https://www.digikey.com/en/products/detail/adafruit-industries-llc/3317/6569762) |
| [AS7343 spectrum](/pages/superstack/examples/as7343) | Light on 12 wavelength channels | [SparkFun Spectral Sensor AS7343 (Qwiic)](https://www.digikey.com/en/products/detail/sparkfun-electronics/SEN-23220/26769973) |
| [CAP1203 touch](/pages/superstack/examples/cap1203) | Touches on three pads | [SparkFun Capacitive Touch Slider CAP1203 (Qwiic)](https://www.digikey.com/en/products/detail/sparkfun-electronics/SEN-15344/10244126) |
| [VCNL4040 light](/pages/superstack/examples/vcnl4040) | Ambient light in lux | [SparkFun Proximity Sensor Breakout VCNL4040 (Qwiic)](https://www.digikey.com/en/products/detail/sparkfun-electronics/SEN-15177/9953916) |

---

## Display examples

Each display example draws on an SPI display.

| Example | Draws | Display |
| --- | --- | --- |
| [Comic panel](/pages/superstack/examples/comic-panel) | A comic book "POW!" panel | [Pimoroni Inky Impression 7.3"](https://www.digikey.com/en/products/detail/pimoroni-ltd/PIM773/30814213) |
| [Sunset animation](/pages/superstack/examples/sunset-animation) | A sun setting over the sea, with stars and shooting stars | [Adafruit 1.9" 320x170 ST7789 display](https://www.digikey.com/en/products/detail/adafruit-industries-llc/5394/21283798) |

---

## Applications

Each application combines several devices into a complete project.

| Example | Does | Devices |
| --- | --- | --- |
| [Air quality monitor](/pages/superstack/examples/air-quality-monitor) | Measures air quality and switches a fan through a relay | [SparkFun ENS160](https://www.digikey.com/en/products/detail/sparkfun-electronics/20844/17051399), [Adafruit SHT45](https://www.digikey.com/en/products/detail/adafruit-industries-llc/5665/17831054), [Adafruit Power Relay FeatherWing](https://www.digikey.com/en/products/detail/adafruit-industries-llc/3191/6193590) |
| [Conference badge](/pages/superstack/examples/conference-badge) | Counts NFC phone scans and shows temperature and eCO2 | [Adafruit ST25DV16K](https://www.digikey.com/en/products/detail/adafruit-industries-llc/4701/13688447), [Adafruit MCP9808](https://www.digikey.com/en/products/detail/adafruit-industries-llc/5027/14291401), [SparkFun ENS160](https://www.digikey.com/en/products/detail/sparkfun-electronics/20844/17051399), [SparkFun Transparent Graphical OLED](https://github.com/sparkfun/Qwiic_Transparent_Graphical_OLED) |
| [Weather station](/pages/superstack/examples/weather-station) | Reports the weather and forecasts storms from the pressure trend | [Adafruit SHT45](https://www.digikey.com/en/products/detail/adafruit-industries-llc/5665/17831054), [Adafruit BMP280](https://www.digikey.com/en/products/detail/adafruit-industries-llc/2651/5604371) |
| [VU meter](/pages/superstack/examples/vu-meter) | Lights an LED ring with the sound level from a microphone | [Adafruit PDM Microphone with JST SH](https://www.digikey.com/en/products/detail/adafruit-industries-llc/4346/10447003), [Adafruit NeoPixel Ring 12 RGBW](https://www.digikey.com/en/products/detail/adafruit-industries-llc/2853/5878293) |
| [Voice notes](/pages/superstack/examples/voice-notes) | Sends speech to your computer while you hold a button, and saves each note as a sound file | [Adafruit PDM Microphone with JST SH](https://www.digikey.com/en/products/detail/adafruit-industries-llc/4346/10447003), [Adafruit 16mm Pushbutton](https://www.digikey.com/en/products/detail/adafruit-industries-llc/1505/26744537) |
| [Telemetry dashboard](/pages/superstack/examples/telemetry-dashboard) | Shows live readings from every S2 in a fleet on a web page, and switches an LED on each | [Bourns 10K potentiometer](https://www.digikey.com/en/products/detail/bourns-inc/PDB181-E420K-103B/3780676) |
