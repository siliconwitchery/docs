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

Each example is complete. Its page lists the parts, shows the wiring, gives the code to upload and explains how it works. With [Superstack in your AI app](/pages/s2-superstack#step-1-add-superstack-to-your-ai-app), ask it to build any of them for you, or to adapt one to your own parts. The [Lua reference](/pages/superstack/lua) shows how to call each function on its own.

---

## Sensor examples

Each sensor example reads one sensor and posts the readings to your server as JSON.

| Example | Reads | Sensor |
| --- | --- | --- |
| [BMP280 pressure](/pages/superstack/examples/bmp280) | Temperature and air pressure | [Adafruit BMP280](https://www.adafruit.com/product/2651) |
| [INA237 power](/pages/superstack/examples/ina237) | Bus voltage, current and power | [Adafruit INA237](https://www.adafruit.com/product/6340) |
| [MCP9808 temperature](/pages/superstack/examples/mcp9808) | Temperature | [Adafruit MCP9808](https://www.adafruit.com/product/5027) |
| [MLX90393 magnetic](/pages/superstack/examples/mlx90393) | Magnetic field in X, Y and Z | [Adafruit MLX90393](https://www.adafruit.com/product/4022) |
| [VL53L0X distance](/pages/superstack/examples/vl53l0x) | Distance in millimetres | [Adafruit VL53L0X](https://www.adafruit.com/product/3317) |
| [AS7343 spectrum](/pages/superstack/examples/as7343) | Light on 12 wavelength channels | [SparkFun Spectral Sensor AS7343 (Qwiic)](https://www.sparkfun.com/sparkfun-spectral-sensor-as7343-qwiic.html) |
| [CAP1203 touch](/pages/superstack/examples/cap1203) | Touches on three pads | [SparkFun Capacitive Touch Slider CAP1203 (Qwiic)](https://www.sparkfun.com/sparkfun-capacitive-touch-slider-cap1203-qwiic.html) |
| [VCNL4040 light](/pages/superstack/examples/vcnl4040) | Ambient light in lux | [SparkFun Proximity Sensor Breakout VCNL4040 (Qwiic)](https://www.sparkfun.com/sparkfun-proximity-sensor-breakout-20cm-vcnl4040-qwiic.html) |

---

## Display examples

Each display example draws on an SPI display.

| Example | Draws | Display |
| --- | --- | --- |
| [Comic panel](/pages/superstack/examples/comic-panel) | A comic book "POW!" panel | [Pimoroni Inky Impression 7.3"](https://shop.pimoroni.com/products/inky-impression?variant=55186435244411) |
| [Sunset animation](/pages/superstack/examples/sunset-animation) | A sun setting over the sea, with stars and shooting stars | [Adafruit 1.9" 320x170 ST7789 display](https://www.adafruit.com/product/5394) |

---

## Applications

Each application combines several devices into a complete project.

| Example | Does | Devices |
| --- | --- | --- |
| [Air quality monitor](/pages/superstack/examples/air-quality-monitor) | Measures air quality and switches a fan through a relay | [SparkFun ENS160](https://www.sparkfun.com/sparkfun-indoor-air-quality-sensor-ens160-qwiic.html), [Adafruit SHT45](https://www.adafruit.com/product/5665), [Adafruit Power Relay FeatherWing](https://www.adafruit.com/product/3191) |
| [Conference badge](/pages/superstack/examples/conference-badge) | Counts NFC phone scans and shows temperature and eCO2 | [Adafruit ST25DV16K](https://www.adafruit.com/product/4701), [Adafruit MCP9808](https://www.adafruit.com/product/5027), [SparkFun ENS160](https://www.sparkfun.com/sparkfun-indoor-air-quality-sensor-ens160-qwiic.html), [SparkFun Transparent Graphical OLED](https://github.com/sparkfun/Qwiic_Transparent_Graphical_OLED) |
| [Weather station](/pages/superstack/examples/weather-station) | Reports the weather and forecasts storms from the pressure trend | [Adafruit SHT45](https://www.adafruit.com/product/5665), [Adafruit BMP280](https://www.adafruit.com/product/2651) |
| [VU meter](/pages/superstack/examples/vu-meter) | Lights an LED ring with the sound level from a microphone | [Adafruit PDM Microphone with JST SH](https://www.adafruit.com/product/4346), [Adafruit NeoPixel Ring 12 RGBW](https://www.adafruit.com/product/2853) |
