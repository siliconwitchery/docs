---
title: Lua reference
parent: "S2 & Superstack"
description: Lua library reference for Superstack IoT devices including the S2 Module
image: /assets/images/superstack-annotated-masthead.png
nav_order: 3
---

# Superstack Lua reference
{: .no_toc }

---

Superstack devices such as the S2 Module run Lua. You upload your code from your AI app or with the [Superstack CLI](/pages/superstack/cli), and the device runs it. This reference lists every function your code can call to read sensors, drive IO, make web requests, receive messages from your application and stream data to it.

Each function runs C code in the firmware. Lua can't reach the parts of the firmware that check in with Superstack and install updates, so no code you upload can stop the device from receiving new code.

Complete, ready-to-run code for sensors, displays and whole projects is in the [examples](/pages/superstack/examples). To write code with an AI app such as Claude or ChatGPT, [add the Superstack connector](/pages/s2-superstack#step-1-add-superstack-to-your-ai-app), which gives it this reference.

[Examples](/pages/superstack/examples){: .btn .btn-purple}

---

## Contents
{: .no_toc}

1. TOC
{:toc}

---

## Function summary

Every function and constant on this page, in page order. Each links to its full description.

| Function | What it does |
| --- | --- |
| [`device.digital.set_output()`](#set-or-clear-a-digital-output-on-a-pin) | Set or clear a digital output on a pin |
| [`device.digital.get_input()`](#get-the-digital-value-on-a-pin) | Get the digital value on a pin |
| [`device.digital.assign_input_event()`](#assign-an-event-handler-for-a-pin-input-change) | Assign an event handler for a pin input change |
| [`device.digital.unassign_input_event()`](#disable-an-input-event-handler-on-a-pin) | Disable an input event handler on a pin |
| [`device.pulse.start_counting()`](#start-counting-pulses-on-a-pin) | Start counting pulses on a pin |
| [`device.pulse.get_count()`](#get-the-pulse-count-on-a-pin) | Get the pulse count on a pin |
| [`device.pulse.stop_counting()`](#stop-counting-pulses-on-a-pin) | Stop counting pulses on a pin |
| [`device.pwm.set_output()`](#output-a-pwm-signal-on-a-pin) | Output a PWM signal on a pin |
| [`device.analog.get_input()`](#read-the-analog-value-on-a-pin) | Read the analog value on a pin |
| [`device.analog.get_differential_input()`](#read-the-differential-analog-value-across-two-pins) | Read the differential analog value across two pins |
| [`device.i2c.read()`](#read-bytes-from-an-i2c-device) | Read bytes from an I2C device |
| [`device.i2c.write()`](#write-bytes-to-an-i2c-device) | Write bytes to an I2C device |
| [`device.i2c.write_read()`](#write-then-read-bytes-from-an-i2c-device) | Write then read bytes from an I2C device |
| [`device.i2c.scan()`](#scan-for-i2c-devices) | Scan for I2C devices |
| [`device.spi.write_read()`](#write-then-read-bytes-from-an-spi-device) | Write then read bytes from an SPI device |
| [`device.spi.write()`](#write-bytes-to-an-spi-device) | Write bytes to an SPI device |
| [`device.spi.read()`](#read-bytes-from-an-spi-device) | Read bytes from an SPI device |
| [`device.spi.transact()`](#transact-bytes-with-an-spi-device-write-and-read-in-parallel) | Transact bytes with an SPI device (write and read in parallel) |
| [`device.uart.write()`](#write-uart-data) | Write UART data |
| [`device.uart.assign_read_event()`](#assign-an-event-handler-for-uart-data) | Assign an event handler for UART data |
| [`device.uart.unassign_read_event()`](#disable-the-uart-read-event-handler) | Disable the UART read event handler |
| [`device.pdm.read()`](#record-audio-from-a-pdm-microphone) | Record audio from a PDM microphone |
| [`device.pdm.assign_read_event()`](#assign-an-event-handler-for-microphone-audio) | Assign an event handler for microphone audio |
| [`device.pdm.unassign_read_event()`](#disable-the-microphone-read-event-handler) | Disable the microphone read event handler |
| [`device.ws2812.write()`](#set-the-colors-of-addressable-leds) | Set the colors of addressable LEDs |
| [`dsp.spectrum()`](#measure-the-frequency-spectrum-of-samples) | Measure the frequency spectrum of samples |
| [`dsp.rms()`](#measure-the-rms-level-of-samples) | Measure the RMS level of samples |
| [`dsp.low_pass()`](#build-a-low-pass-or-high-pass-filter) | Build a low pass or high pass filter |
| [`dsp.high_pass()`](#build-a-low-pass-or-high-pass-filter) | Build a low pass or high pass filter |
| [`dsp.band_pass()`](#build-a-band-pass-filter) | Build a band pass filter |
| [`dsp.notch()`](#build-a-notch-filter) | Build a notch filter |
| [`dsp.median()`](#build-a-median-filter) | Build a median filter |
| [`network.get()`](#send-a-get-or-delete-request-to-a-web-service) | Send a GET or DELETE request to a web service |
| [`network.delete()`](#send-a-get-or-delete-request-to-a-web-service) | Send a GET or DELETE request to a web service |
| [`network.post()`](#send-a-post-put-or-patch-request-to-a-web-service) | Send a POST, PUT or PATCH request to a web service |
| [`network.put()`](#send-a-post-put-or-patch-request-to-a-web-service) | Send a POST, PUT or PATCH request to a web service |
| [`network.patch()`](#send-a-post-put-or-patch-request-to-a-web-service) | Send a POST, PUT or PATCH request to a web service |
| [`network.send_message()`](#send-a-message-to-other-devices) | Send a message to other devices |
| [`network.assign_message_event()`](#assign-an-event-handler-for-messages) | Assign an event handler for messages |
| [`network.unassign_message_event()`](#disable-the-message-event-handler) | Disable the message event handler |
| [`network.stream_open()`](#check-if-a-stream-is-open) | Check if a stream is open |
| [`network.send_stream()`](#send-a-message-on-the-stream) | Send a message on the stream |
| [`network.assign_stream_event()`](#assign-an-event-handler-for-the-stream) | Assign an event handler for the stream |
| [`network.unassign_stream_event()`](#disable-the-stream-event-handler) | Disable the stream event handler |
| [`network.connected()`](#check-if-the-network-is-connected) | Check if the network is connected |
| [`network.low_power_mode()`](#set-low-power-mode) | Set low power mode |
| [`location.gps.enable()`](#enable-gps) | Enable GPS |
| [`location.gps.get_latest()`](#get-the-latest-gps-data) | Get the latest GPS data |
| [`location.gps.disable()`](#disable-gps) | Disable GPS |
| [`location.cell.get_latest()`](#get-the-approximate-location-from-the-cell) | Get the approximate location from the cell |
| [`crypto.sha256()`](#hash-data-with-sha-256) | Hash data with SHA-256 |
| [`crypto.hmac_sha256()`](#sign-data-with-hmac-sha-256) | Sign data with HMAC-SHA-256 |
| [`crypto.encrypt()`](#encrypt-data) | Encrypt data |
| [`crypto.decrypt()`](#decrypt-data) | Decrypt data |
| [`crypto.random()`](#get-random-bytes) | Get random bytes |
| [`crypto.to_hex()`](#encode-data-as-hex) | Encode data as hex |
| [`crypto.from_hex()`](#decode-hex-text) | Decode hex text |
| [`crypto.to_base64()`](#encode-data-as-base64) | Encode data as base64 |
| [`crypto.from_base64()`](#decode-base64-text) | Decode base64 text |
| [`print()`](#post-log-to-superstack) | Post log to Superstack |
| [`device.sleep()`](#sleep-for-a-duration) | Sleep for a duration |
| [`device.sleep_ms()`](#sleep-for-a-short-duration) | Sleep for a short duration |
| [`device.power.battery.set_charger_cv_cc()`](#configure-the-battery-charger) | Configure the battery charger |
| [`device.power.battery.get_voltage()`](#get-the-battery-voltage) | Get the battery voltage |
| [`device.power.battery.get_current()`](#get-the-battery-current) | Get the current into or out of the battery |
| [`device.power.battery.get_charging_status()`](#get-the-battery-charging-status) | Get the battery charging status |
| [`device.power.battery.set_cell()`](#set-the-battery-cell) | Set the capacity and voltage curve of the battery cell |
| [`device.power.battery.get_level()`](#get-the-battery-level) | Get the battery level in percent |
| [`device.power.set_vout()`](#set-the-io-voltage-for-all-ports) | Set the IO voltage for all ports |
| [`require()`](#run-another-code-file) | Run another code file |
| [`dofile()`](#run-a-code-file-without-keeping-it) | Run a code file without keeping it |
| [`time.get_unix_time()`](#get-the-current-unix-timestamp) | Get the current Unix timestamp |
| [`time.get_time_date()`](#get-the-current-time-and-date) | Get the current time and date |
| [`device.HARDWARE_VERSION`](#hardware-version-constant) | Hardware version constant |
| [`device.FIRMWARE_VERSION`](#firmware-version-constant) | Firmware version constant |
| [`device.IMEI`](#imei-constant) | IMEI constant |
| [`json.encode()`](#encode-a-value-as-json) | Encode a value as JSON |
| [`json.decode()`](#decode-json-text) | Decode JSON text |

---

## Coding principles and notation

The functions described in this reference typically represent single, atomic operations. For example `device.digital.set_output()` will output a high, or low voltage on a specified pin. Unlike most hardware level programming, a separate configuration step isn't needed. All configuration is optional and is passed directly into this function if desired.

The functions may accept a combination of **positional** and **named** arguments. Positional arguments always come first, with the named arguments provided at the end as a Lua table of key-value pairs.

Most of the named arguments will take on a default value if not provided. These are marked as _optional_.

A pin name is the port letter and the pin number on that port: `A0`, `A1`, `B0`, `B1`, `C0` to `C4`, `D0` to `D4`, `E0`, `E1`, `F0` and `F1`. The [S2 pinout](/pages/s2-module#pinout) shows where each one is. Any other name raises an error, such as `invalid pin`.

```lua
-- Calling a function with only positional arguments
device.digital.set_output("A0", true)

-- Calling a function with both positional and named arguments
device.i2c.write(0x12, "\x4F\x01", { sda_pin="B0", scl_pin="B1" })

-- Calling a function with only named arguments. Note how the () can be omitted
location.gps.enable{ accuracy="LOW" }
```

Event handlers, such as those assigned with `device.digital.assign_input_event()`, run only while the code is running. Code that reaches the end of `main.lua` ends, and its handlers stop. To keep handling events, end `main.lua` with a loop:

```lua
while true do
    device.sleep(1)
end
```

An error that the code doesn't catch with `pcall` ends the code. The log shows `Code crashed:` followed by the error, and the code's run state becomes crashed. An error inside a handler or a request callback ends the code the same way. Handlers and callbacks can't call `coroutine.yield()`, and doing so raises an error. To run the code again, upload it or run `superstack device start <imei>`.

If the code makes the S2 restart, the S2 doesn't run it again after the restart. The log shows `Code crashed the device, so it was not started again`.

---

## Standard libraries

The device runs **Lua 5.5**. Most of the standard Lua libraries that you would find on the desktop installation of Lua are included:

- ✅ [Basic functions](https://www.lua.org/manual/5.5/manual.html#6.1)
- ✅ [Math functions](https://www.lua.org/manual/5.5/manual.html#6.7)
- ✅ [String manipulation](https://www.lua.org/manual/5.5/manual.html#6.4)
- ✅ [Table manipulation](https://www.lua.org/manual/5.5/manual.html#6.6)
- ✅ [UTF-8 support](https://www.lua.org/manual/5.5/manual.html#6.5)
- ✅ [Coroutine manipulation](https://www.lua.org/manual/5.5/manual.html#6.2)

The remaining standard libraries are not included:

- ❎ File IO functions - Lua has no file access beyond `require` and `dofile`
- ❎ Operating system functions - Replaced by the [timekeeping](#timekeeping) and [device information](#device-information) libraries
- ❎ Debug library
- ❎ Package library - `require` loads [code files](#code-files) without it

Three basic functions differ from desktop Lua:

- `require` and `dofile` run another code file. See [code files](#code-files)
- `load` accepts only text, not precompiled bytecode
- `loadfile` is not available. Use `require` or `dofile` instead

`math.random` starts from a seed that the hardware random number generator picks each time the code starts. Devices that power up together therefore pick different numbers, so a fleet can spread out its first reports after a power cut:

```lua
device.sleep(math.random(0, 60))
```

---

## Memory and speed

Lua has about 158 KB of RAM on the S2. The libraries take about 20 KB of it before your code runs. When the rest runs out, the code raises `not enough memory`.

### Save memory

- **Compiled code takes RAM.** A program's code stays in memory while it runs. In one program, an 11 KB `main.lua` took about 17 KB once loaded. A file loaded with `require` stays for the whole run. To run a program larger than memory, split it into files, run each part with [`dofile`](#run-a-code-file-without-keeping-it) when it is needed, drop its result, and call `collectgarbage()` to free it at once.
- **Every string operation makes a new string.** `..`, `string.sub`, `string.rep`, `string.format` and `table.concat` each copy, so a large string and its copies can exhaust memory. Build and send large data in parts, such as a display image sent a band of rows at a time, up to 8191 bytes per [`device.spi.write()`](#write-bytes-to-an-spi-device). To fill an area with one colour, use its `times` option instead of `string.rep`.
- **Keep the collector in its default mode.** `collectgarbage("generational")` is available, but in that mode Lua 5.5 undercounts strings over 512 bytes that library functions build, such as `table.concat` results, microphone blocks and `dsp` filter output. They pile up until the code raises `not enough memory`.
- **Some calls allocate each time.** `dsp.spectrum()` of 512 samples allocates about 4 KB. Call it once for each new block of samples, not once for each display frame.

### Write fast code

Approximate times measured on the S2:

| Operation | Time |
|---|---|
| Integer addition | 4 µs |
| Float addition | 12 µs |
| Read a table field | 7 µs |
| Call a Lua function | 15 µs |
| Create a table | 70 µs |
| `math.sin()` | 75 µs |
| `string.unpack()` of one value | 56 µs |
| `device.digital.set_output()` | 35 µs |
| `device.spi.write()` of 1 byte | 0.2 ms |
| Each further SPI byte at 8000 kHz | 1 µs |
| `dsp.rms()` of 512 samples | 0.35 ms |
| `dsp.spectrum()` of 512 samples | 2.5 ms |

- **Keep hot values in locals.** A table field read costs nearly two additions. Copy fields and functions that a loop uses into locals before the loop, such as `local write = device.spi.write`.
- **Prefer integers in hot loops.** Lua's floats are 64-bit, and the S2 computes them in software.
- **Make fewer calls that each do more.** A library call costs many additions. Read many samples with one `string.unpack()`, using a repeated format such as `"<" .. string.rep("i2", 32)`. Send one large SPI write instead of many small ones.
- **Reuse options tables.** Building a new options table for every `device.spi.write()` adds about 0.1 ms per call. Create it once and pass the same table each time.
- **Redraw only what changes.** At 8000 kHz, the fastest SPI clock, a full 320 × 170 display at 2 bytes per pixel takes at least 109 ms, so a full redraw manages about 9 frames per second.
- **Compute once and reuse.** Build images and lookup tables at the start, and recompute a result only when its input changes.
- **Use `dsp` instead of Lua loops.** A spectrum with 16 bands takes 2.1 ms with the `bands` option, against 6.1 ms to group the bins in Lua.

To time code, run it thousands of times between two calls to `time.get_unix_time()`, which counts milliseconds. Call `collectgarbage()` first, so the timing does not include collecting earlier garbage.

---

## Hardware libraries

### Digital IO

#### Set or clear a digital output on a pin
{: .no_toc}

```lua
device.digital.set_output(pin, value)
```

{: .note-title }

> Parameters
>
> - `pin` - **string** - The pin name. E.g. `"A0"`
> - `value` - **boolean** - The level to set. `true` for high, `false` for low

{: .note-title }

> Returns
>
> - **nil**

{: .note }

> Setting an output on a pin removes any input event handler assigned to the pin.

{: .note-title }

> Example
>
> ```lua
> -- Set pin B1 to a high value
> device.digital.set_output("B1", true)
> ```

---

#### Get the digital value on a pin
{: .no_toc}

```lua
device.digital.get_input(pin, { pull="PULL_DOWN" })
```

{: .note-title }

> Parameters
>
> - `pin` - **string** - The pin name. E.g. `"A0"`

{: .note-title }

> Optional parameters
>
> - `pull` - **string** - The pull mode on the pin. Can be `"PULL_UP"`, `"PULL_DOWN"`, or `"NO_PULL"`

{: .note-title }

> Returns
>
> - **boolean** - `true` if the pin is high, `false` if low

{: .note }

> Reading a pin removes any input event handler assigned to the pin.

{: .note-title }

> Example
>
> ```lua
> -- Print the value on pin D0
> local val = device.digital.get_input("D0")
> print(val)
> ```

---

#### Assign an event handler for a pin input change
{: .no_toc}

```lua
device.digital.assign_input_event(pin, handler, { pull="PULL_DOWN" })
```

{: .note-title }

> Parameters
>
> - `pin` - **string** - The pin name. E.g. `"A0"`
> - `handler` - **function** - The function to call when the pin goes high or low. Called with two arguments:
>     - `pin` - **string** - The pin name that generated the event. E.g. `"A0"`
>     - `state` - **boolean** - The pin value when the event occurred. `true` if high, `false` if low

{: .note-title }

> Optional parameters
>
> - `pull` - **string** - The pull mode on the pin. Can be `"PULL_UP"`, `"PULL_DOWN"`, or `"NO_PULL"`

{: .note-title }

> Returns
>
> - **nil**

{: .note }

> If the pin changes several times before the handler runs, the handler runs once, with the latest state. Using the pin for anything else, such as PWM, an analog read or I2C, stops the handler firing.
>
> If the pins with input events or pulse counting together change more than 40,000 times a second, the S2 turns off the pin with the most changes, so that a fast signal can't stop it working. Its handler stops firing until it is assigned again. See the [limit](#start-counting-pulses-on-a-pin).

{: .note-title }

> Example
>
> ```lua
> -- Assign a function that triggers when the input value of C3 changes
> function my_pin_handler(pin, state)
>     if state == true then
>         print(pin.." went high")
>     else
>         print(pin.." went low")
>     end
> end
>
> device.digital.assign_input_event("C3", my_pin_handler)
> ```

---

#### Disable an input event handler on a pin
{: .no_toc}

```lua
device.digital.unassign_input_event(pin)
```

{: .note-title }

> Parameters
>
> - `pin` - **string** - The pin name. E.g. `"A0"`

{: .note-title }

> Returns
>
> - **nil**

{: .note-title }

> Example
>
> ```lua
> -- Disable the event and detach the pin from the handler
> device.digital.unassign_input_event("C3")
> ```

---

### Pulse counting

#### Start counting pulses on a pin
{: .no_toc}

```lua
device.pulse.start_counting(pin, { edge="RISING", pull="PULL_DOWN", debounce=0 })
```

{: .note-title }

> Parameters
>
> - `pin` - **string** - The pin name. E.g. `"A0"`

{: .note-title }

> Optional parameters
>
> - `edge` - **string** - The edge that counts as a pulse. Can be `"RISING"` or `"FALLING"`
> - `pull` - **string** - The pull mode on the pin. Can be `"PULL_UP"`, `"PULL_DOWN"`, or `"NO_PULL"`
> - `debounce` - **integer** - An edge counts only if the pin was steady for this many milliseconds before it. From `0` to `1000`. Set it for a switch whose contacts bounce, such as the reed switch in a rain gauge or an anemometer. A value outside that range raises `debounce must be from 0 to 1000 ms`

{: .note-title }

> Returns
>
> - **nil**

{: .note }

> The S2 counts pulses without running any Lua, so it counts during `device.sleep()`, handlers and network requests. Starting again on a pin that is counting sets its count back to zero. Using the pin for anything else, such as `device.digital.get_input()` or PWM, stops counting.
>
> All the pins that count pulses or have an input event can together take up to 20,000 pulses a second, which is 40,000 changes. Above 10,000 a second, up to 1 pulse in 1,000 can be missed while the S2 sends data. When the pins go over the limit, the S2 turns off the pin with the most changes, so that a fast signal can't stop it working. Calling `device.pulse.get_count()` on that pin raises `pulses too fast`. Start counting again to turn it back on.
>
> The count is kept only while the code runs. It starts from zero each time the code starts, and when the S2 restarts. To keep a total, such as an energy meter reading, add each count to a total kept by your own project.

{: .note-title }

> Example
>
> ```lua
> -- Count the tips of a rain gauge on C0, a reed switch to ground that tips every 0.2 mm
> device.pulse.start_counting("C0", { edge="FALLING", pull="PULL_UP", debounce=50 })
>
> while true do
>     device.sleep(3600)
>     local tips = device.pulse.get_count("C0", { reset=true })
>     print("Rain in the last hour: " .. tips * 0.2 .. " mm")
> end
> ```

---

#### Get the pulse count on a pin
{: .no_toc}

```lua
device.pulse.get_count(pin, { reset=false })
```

{: .note-title }

> Parameters
>
> - `pin` - **string** - The pin name. E.g. `"A0"`

{: .note-title }

> Optional parameters
>
> - `reset` - **boolean** - If `true`, sets the count and its time back to zero. No pulse is lost between the read and the reset

{: .note-title }

> Returns
>
> - **integer** - The pulses counted since counting started or was last reset
> - **number** - The seconds over which they were counted. Use it to work out a rate, such as wind speed or flow, because a loop that sleeps runs a little longer than its sleep

{: .note }

> If the pin isn't counting, the call raises `pin is not counting`. If the S2 turned the pin off for changing too fast, it raises `pulses too fast`. See the [limit](#start-counting-pulses-on-a-pin).

{: .note-title }

> Example
>
> ```lua
> -- Report wind speed from a cup anemometer on C1, where one pulse per second is 2.4 km/h
> device.pulse.start_counting("C1", { edge="FALLING", pull="PULL_UP", debounce=5 })
>
> while true do
>     device.sleep(60)
>     local count, seconds = device.pulse.get_count("C1", { reset=true })
>     print("Wind: " .. count / seconds * 2.4 .. " km/h")
> end
> ```

---

#### Stop counting pulses on a pin
{: .no_toc}

```lua
device.pulse.stop_counting(pin)
```

{: .note-title }

> Parameters
>
> - `pin` - **string** - The pin name. E.g. `"A0"`

{: .note-title }

> Returns
>
> - **nil**

{: .note-title }

> Example
>
> ```lua
> -- Stop counting pulses on C0
> device.pulse.stop_counting("C0")
> ```

---

### PWM output

#### Output a PWM signal on a pin
{: .no_toc}

```lua
device.pwm.set_output(pin, duty_cycle, { frequency=1000 })
```

{: .note-title }

> Parameters
>
> - `pin` - **string** - The pin name. E.g. `"A0"`
> - `duty_cycle` - **number** - The percentage of each period that the pin is high. From `0` to `100`

{: .note-title }

> Optional parameters
>
> - `frequency` - **number** - The PWM frequency in Hz. From `4` to `5000000`

{: .note-title }

> Returns
>
> - **nil**

{: .note }

> Up to four pins can output PWM at once. Starting PWM on a fifth pin stops it on the pin that started first. Any other function that uses the pin, such as `device.digital.set_output()`, also stops it.

{: .note-title }

> Example
>
> ```lua
> -- Dim an LED on pin A0 to 25% brightness
> device.pwm.set_output("A0", 25, { frequency=2000 })
> ```

---

### Analog input

#### Read the analog value on a pin
{: .no_toc}

```lua
device.analog.get_input(pin, { acquisition_time=10 })
```

{: .note-title }

> Parameters
>
> - `pin` - **string** - The pin name. Must be an analog capable pin: `"C2"` to `"C4"`, or `"D0"` to `"D4"`

{: .note-title }

> Optional parameters
>
> - `acquisition_time` - **integer** - The measurement time in microseconds. Can be `3`, `5`, `10`, `15`, `20`, or `40`. Higher values support greater source resistances (10kΩ, 40kΩ, 100kΩ, 200kΩ, 400kΩ, 800kΩ respectively)

{: .note-title }

> Returns
>
> - **number** - The voltage present on the pin in volts

{: .note-title }

> Example
>
> ```lua
> -- Read the analog voltage on pin D0
> local voltage = device.analog.get_input("D0")
> print(voltage)
> ```

---

#### Read the differential analog value across two pins
{: .no_toc}

```lua
device.analog.get_differential_input(positive_pin, negative_pin, { acquisition_time=10 })
```

{: .note-title }

> Parameters
>
> - `positive_pin` - **string** - The pin name of the positive pin. Must be an analog capable pin. E.g. `"D0"`
> - `negative_pin` - **string** - The pin name of the negative pin. Must be an analog capable pin, and different from `positive_pin`. E.g. `"D1"`

{: .note-title }

> Optional parameters
>
> - `acquisition_time` - **integer** - The measurement time in microseconds. Can be `3`, `5`, `10`, `15`, `20`, or `40`. Higher values support greater source resistances (10kΩ, 40kΩ, 100kΩ, 200kΩ, 400kΩ, 800kΩ respectively)

{: .note-title }

> Returns
>
> - **number** - The voltage across the pins in volts. Negative when `negative_pin` is at the higher voltage

{: .note-title }

> Example
>
> ```lua
> -- Read the differential analog voltage across pins D0 and D1
> local voltage = device.analog.get_differential_input("D0", "D1")
> print(voltage)
> ```

---

### I2C communication

{: .note-title }

> Optional parameters for every I2C function
>
> - `port` - **string** - The 4-pin port the I2C device is connected to. Can be `"PORTA"`, `"PORTB"`, `"PORTE"`, or `"PORTF"`. Defaults to `"PORTA"`. Assumes the [Stemma QT](https://learn.adafruit.com/introducing-adafruit-stemma-qt/what-is-stemma)/[Qwiic](https://www.sparkfun.com/qwiic) pinout, with SDA on pin 3 and SCL on pin 4. Cannot be used with `scl_pin` and `sda_pin`
> - `scl_pin` - **string** - The pin name for the SCL signal, for any other pins or pin order. E.g. `"C3"`. Must be used with `sda_pin`
> - `sda_pin` - **string** - The pin name for the SDA signal. E.g. `"C4"`. Must be used with `scl_pin`
> - `frequency` - **integer** - The I2C frequency in kHz. Can be `100`, `250`, or `400`. Defaults to `100`

{: .note }

> A single I2C transaction may read or write at most **8191 bytes**. A transaction fails, and returns `success=false`, if the device does not acknowledge or does not finish within 2 seconds.

#### Read bytes from an I2C device
{: .no_toc}

```lua
device.i2c.read(address, length, { port="PORTA", frequency=100 })
```

{: .note-title }

> Parameters
>
> - `address` - **integer** - The 7-bit address of the I2C device
> - `length` - **integer** - The number of bytes to read

{: .note-title }

> Returns
>
> - **table** - A table of key-value pairs:
>     - `success` - **boolean** - `true` if the transaction was successful, `false` otherwise
>     - `data` - **string** - The bytes read. Always of size `length`. Absent if `success` is `false`
>     - `value` - **integer** - The first byte read, useful if only one byte was requested. Absent if `success` is `false` or `length` is `0`

{: .note-title }

> Example
>
> ```lua
> -- Read multiple bytes from the device and print the fourth byte
> local result = device.i2c.read(0x23, 4)
>
> if result.success then
>     print(string.byte(result.data, 4))
> end
> ```

---

#### Write bytes to an I2C device
{: .no_toc}

```lua
device.i2c.write(address, data, { port="PORTA", frequency=100 })
```

{: .note-title }

> Parameters
>
> - `address` - **integer** - The 7-bit address of the I2C device
> - `data` - **string** - The data to write to the device. Can be a hexadecimal string containing zeros. E.g. `"\x1A\x50\x00\xF1"`

{: .note-title }

> Returns
>
> - **table** - A table of key-value pairs:
>     - `success` - **boolean** - `true` if the transaction was successful, `false` otherwise

{: .note-title }

> Example
>
> ```lua
> -- Write 0x1234 to the register 0xF9
> device.i2c.write(0x23, "\xF9\x12\x34")
> ```

---

#### Write then read bytes from an I2C device
{: .no_toc}

```lua
device.i2c.write_read(address, write_data, read_length, { port="PORTA", frequency=100 })
```

{: .note-title }

> Parameters
>
> - `address` - **integer** - The 7-bit address of the I2C device
> - `write_data` - **string** - The data to write to the device. Can be a hexadecimal string containing zeros. E.g. `"\x1A\x50\x00\xF1"`
> - `read_length` - **integer** - The number of bytes to read

{: .note-title }

> Returns
>
> - **table** - A table of key-value pairs:
>     - `success` - **boolean** - `true` if both the write and the read were successful, `false` otherwise
>     - `data` - **string** - The bytes read. Always of size `read_length`. Absent if `success` is `false`
>     - `value` - **integer** - The first byte read, useful if only one byte was requested. Absent if `success` is `false` or `read_length` is `0`

{: .note-title }

> Example
>
> ```lua
> -- Read a byte from register 0x1F on a device with address 0x23
> local result = device.i2c.write_read(0x23, "\x1F", 1)
>
> if result.success then
>     print(result.value)
> end
> ```

---

#### Scan for I2C devices
{: .no_toc}

```lua
device.i2c.scan({ port="PORTA", frequency=100 })
```

{: .note-title }

> Returns
>
> - **nil** - The scan logs `Scanning for I2C devices`, then `Device found: 0x23` for each device it finds, then `I2C scan complete`

{: .note-title }

> Example
>
> ```lua
> -- Log the address of every device on PORTF
> device.i2c.scan({ port="PORTF" })
> ```

---

### SPI communication

{: .note-title }

> Optional parameters for every SPI function
>
> - `sclk_pin` - **string** - The pin name for the SCK signal. Defaults to `"C0"`
> - `mosi_pin` - **string** - The pin name for the MOSI signal. Defaults to `"C1"`
> - `miso_pin` - **string** - The pin name for the MISO signal. Defaults to `"C2"`
> - `cs_pin` - **string** - The pin name for the CS signal. Defaults to `"C3"`
> - `mode` - **integer** - The SPI mode. Can be `0`, `1`, `2`, or `3`. Defaults to `0`
> - `frequency` - **integer** - The SPI frequency in kHz. Can be `125`, `250`, `500`, `1000`, `2000`, `4000`, or `8000`. Defaults to `4000`
> - `bit_order` - **string** - The bit order for transactions. Can be `"MSB_FIRST"` or `"LSB_FIRST"`. Defaults to `"MSB_FIRST"`
> - `hold_cs` - **boolean** - If `true`, the CS pin remains held after the transaction completes. Useful for multi-step transactions. Defaults to `false`
> - `cs_active_high` - **boolean** - If `true`, the CS pin is set high during the transaction and low once completed. Defaults to `false`
> - `miso_pull` - **string** - The pull mode on the MISO pin. Can be `"PULL_UP"`, `"PULL_DOWN"`, or `"NO_PULL"`. Defaults to `"NO_PULL"`

{: .note }

> The pin options `sclk_pin`, `mosi_pin`, `miso_pin` and `cs_pin` must all be specified together. Providing only some of them raises an error. A single transfer may read or write at most **8191 bytes**. `device.spi.write()` can send more by repeating its data with `times`.

#### Write then read bytes from an SPI device
{: .no_toc}

```lua
device.spi.write_read(write_data, read_length, { mode=0, frequency=4000 })
```

{: .note-title }

> Parameters
>
> - `write_data` - **string** - The data to write to the device
> - `read_length` - **integer** - The number of bytes to read from the device after the write. CS stays active between the two

{: .note-title }

> Returns
>
> - **string** - The bytes read. Always of size `read_length`

{: .note-title }

> Example
>
> ```lua
> -- Read data from an SPI flash device
> local data = device.spi.write_read("\x03\x00\x00\x00", 11)
> print(data)
> ```

---

#### Write bytes to an SPI device
{: .no_toc}

```lua
device.spi.write(data, { mode=0, frequency=4000, times=1 })
```

{: .note-title }

> Parameters
>
> - `data` - **string** - The data to write to the device

{: .note-title }

> Optional parameters
>
> - `times` - **integer** - The number of times to write `data`, back to back with CS active throughout. Use it to fill a display area with one pixel value without building a long string. Defaults to `1`

{: .note-title }

> Returns
>
> - **nil**

{: .note }

> `times` below `1` raises the error `times must be at least 1`. `#data * times` can be at most `frequency * 125` bytes, which the SPI clock sends in one second, such as 500000 bytes at the default 4000 kHz. A longer write raises an error such as `#data * times cannot be more than 500000 bytes at 4000 kHz`.

{: .note-title }

> Example
>
> ```lua
> -- Wake up the flash with the 0xAB command
> device.spi.write("\xAB")
>
> -- Fill a 320x170 display with red, 2 bytes per pixel
> device.spi.write("\xF8\x00", { times=320*170, frequency=8000 })
> ```

---

#### Read bytes from an SPI device
{: .no_toc}

```lua
device.spi.read(length, { mode=0, frequency=4000 })
```

{: .note-title }

> Parameters
>
> - `length` - **integer** - The number of bytes to read from the device

{: .note-title }

> Returns
>
> - **string** - The bytes read. Always of size `length`

{: .note-title }

> Example
>
> ```lua
> -- Read 4 bytes from an SPI device
> local data = device.spi.read(4)
> print(data)
> ```

---

#### Transact bytes with an SPI device (write and read in parallel)
{: .no_toc}

```lua
device.spi.transact(write_data, read_length, { mode=0, frequency=4000 })
```

{: .note-title }

> Parameters
>
> - `write_data` - **string** - The data to write to the device
> - `read_length` - **integer** - The number of bytes to read from the device while writing

{: .note-title }

> Returns
>
> - **string** - The bytes read. Always of size `read_length`

{: .note-title }

> Example
>
> ```lua
> -- Write and read data simultaneously
> local data = device.spi.transact("\x9F", 3)
> print(data)
> ```

---

### UART communication

#### Write UART data
{: .no_toc}

```lua
device.uart.write(data, { tx_pin="A1", baudrate=9600, parity=false, stop_bits=1 })
```

{: .note-title }

> Parameters
>
> - `data` - **string** - The data to send

{: .note-title }

> Optional parameters
>
> - `tx_pin` - **string** - The pin name for the transmit signal. E.g. `"C1"`
> - `baudrate` - **integer** - The baudrate in bits-per-second. Can be `1200`, `2400`, `4800`, `9600`, `14400`, `19200`, `28800`, `31250`, `38400`, `56000`, `57600`, `76800`, `115200`, `230400`, `250000`, `460800`, `921600`, or `1000000`
> - `parity` - **boolean** - If `true`, enables the parity bit
> - `stop_bits` - **integer** - The number of stop bits. Can be `1` or `2`

{: .note-title }

> Returns
>
> - **nil** - Returns once all the data is sent

{: .note-title }

> Example
>
> ```lua
> -- Send UART data
> device.uart.write("Hello there. This is some data\n", { baudrate=19200 })
> ```

---

#### Assign an event handler for UART data
{: .no_toc}

```lua
device.uart.assign_read_event(terminator, handler, { rx_pin="A0", baudrate=9600, parity=false, stop_bits=1 })
```

{: .note-title }

> Parameters
>
> - `terminator` - **string** - The character to wait for before calling `handler`. E.g. `"\n"`. A string that isn't exactly one character raises an error. If `nil`, `handler` is called with whatever data has arrived
> - `handler` - **function** - The function to call when data is received. Called with one argument:
>     - `data` - **string** - The bytes received since the last call, including the terminator

{: .note-title }

> Optional parameters
>
> - `rx_pin` - **string** - The pin name for the receive signal. E.g. `"C0"`
> - `baudrate` - **integer** - The baudrate in bits-per-second. Takes the same values as `device.uart.write()`
> - `parity` - **boolean** - If `true`, enables the parity bit
> - `stop_bits` - **integer** - The number of stop bits. Can be `1` or `2`

{: .note-title }

> Returns
>
> - **nil**

{: .note }

> Only one UART read event can be assigned at a time. Assigning another replaces it. If 512 bytes arrive without a terminator, `handler` is called with them anyway. If more than 2048 bytes arrive before the code handles them, they are dropped.

{: .note-title }

> Example
>
> ```lua
> -- Log each line received
> device.uart.assign_read_event("\n", function(line)
>     print("Got a new line: " .. line)
> end, { baudrate=19200 })
> ```

---

#### Disable the UART read event handler
{: .no_toc}

```lua
device.uart.unassign_read_event()
```

{: .note-title }

> Returns
>
> - **nil**

{: .note-title }

> Example
>
> ```lua
> -- Stop receiving UART data
> device.uart.unassign_read_event()
> ```

---

### Microphone (PDM)

#### Record audio from a PDM microphone
{: .no_toc}

```lua
device.pdm.read(samples, { port="PORTA", channel="LEFT", sample_rate=16000, gain=0 })
```

{: .note-title }

> Parameters
>
> - `samples` - **integer** - The number of samples to record from each channel. E.g. `16000` for one second at the default sample rate

{: .note-title }

> Optional parameters
>
> - `port` - **string** - The 4-pin port the microphone is connected to. Can be `"PORTA"`, `"PORTB"`, `"PORTE"`, or `"PORTF"`. Defaults to `"PORTA"`. The clock is on pin 4 and the data on pin 3, the pins that carry SCL and SDA in the [Stemma QT](https://learn.adafruit.com/introducing-adafruit-stemma-qt/what-is-stemma)/[Qwiic](https://www.sparkfun.com/qwiic) pinout. Cannot be used with `clk_pin` and `data_pin`
> - `clk_pin` - **string** - The pin name for the clock. E.g. `"C0"`. Must be specified with `data_pin`
> - `data_pin` - **string** - The pin name for the data. E.g. `"C1"`. Must be specified with `clk_pin`
> - `channel` - **string** - The channel to record. Can be `"LEFT"`, `"RIGHT"`, or `"STEREO"`. A PDM microphone sends the left or the right channel, which a pin or jumper on the microphone selects. `"STEREO"` records two microphones that share the clock and data pins, one set to each channel. Defaults to `"LEFT"`
> - `sample_rate` - **integer** - The samples per second. Can be `12500`, `16000`, or `20000`. Defaults to `16000`
> - `gain` - **number** - The gain in dB. From `-20` to `20` in steps of `0.5`. Defaults to `0`

{: .note-title }

> Returns
>
> - **string** - The samples, each a signed 16-bit little-endian integer. Read one with `string.unpack("<i2", data, position)`. In stereo, left and right samples alternate, starting with the left. Returns once every sample is recorded

{: .note }

> Each read starts the microphone, which sends nothing for its start-up time, often tens of milliseconds. The S2 also filters out the steady level of the audio, and this filter takes about a second to settle after the start. Until it does, the audio sits on an offset that fades. The offset can't be heard, but code that measures the level in that first second includes it, and at a high gain the first samples can reach the limit of the range. To record without the start-up, keep a [read event](#assign-an-event-handler-for-microphone-audio) running.
>
> A read holds all its samples in memory, so one read can hold about 4 seconds of audio from one channel at 16000 samples per second. A larger read raises `not enough memory`. Only one read or read event can use the microphone at a time. Another raises `the microphone is already being read`.

{: .note-title }

> Example
>
> ```lua
> -- Record two seconds, and log the loudest sample once the start-up has settled
> local data = device.pdm.read(32000)
> local loudest = 0
>
> for position = 32001, #data, 2 do
>     loudest = math.max(loudest, math.abs(string.unpack("<i2", data, position)))
> end
>
> print("Loudest sample: " .. loudest)
> ```

---

#### Assign an event handler for microphone audio
{: .no_toc}

```lua
device.pdm.assign_read_event(samples, handler, { port="PORTA", channel="LEFT", sample_rate=16000, gain=0, format="pcm" })
```

{: .note-title }

> Parameters
>
> - `samples` - **integer** - The number of samples from each channel in every block. From `1` to `32767`, or `16383` in stereo. In ADPCM, 1 more than a multiple of 8, such as `2041`
> - `handler` - **function** - The function to call with each block. Called with one argument:
>     - `data` - **string** - The block's samples. In PCM, they have the same form that [`device.pdm.read()`](#record-audio-from-a-pdm-microphone) returns

{: .note-title }

> Optional parameters
>
> - `port`, `clk_pin`, `data_pin`, `channel`, `sample_rate`, and `gain` - The same options as [`device.pdm.read()`](#record-audio-from-a-pdm-microphone)
> - `format` - **string** - `"pcm"` gives each sample as 2 bytes. `"adpcm"` compresses the audio to about a quarter of that, with a small loss of quality, so it suits a [stream](#send-a-message-on-the-stream). Defaults to `"pcm"`

{: .note-title }

> Returns
>
> - **nil**

{: .note }

> The microphone records without a break until the event is unassigned or the code ends, so each block follows on from the last. The first second of blocks carries the start-up that [`device.pdm.read()`](#record-audio-from-a-pdm-microphone) describes. Only one PDM read event can be assigned at a time. Assigning another replaces it. If the code falls more than three blocks behind, the blocks waiting for it are dropped.
>
> ADPCM blocks are IMA ADPCM, in the layout that WAV files use. Each block decodes on its own, so a lost one costs only its own audio. It takes 4 bytes for each channel, then half a byte for each sample after the first. These sizes fill one 1024-byte stream message:
>
> | Channels | `samples` | Audio in each block at 12500 samples per second |
> | --- | --- | --- |
> | One | `2041` | 163 ms |
> | Stereo | `1017` | 81 ms |
>
> The [`dsp`](#measure-the-rms-level-of-samples) functions take only PCM, and give wrong results for an ADPCM block.
>
> Any other `format` raises `format must be "pcm" or "adpcm"`. In ADPCM, any other number of samples raises `samples must be 1 more than a multiple of 8 in adpcm`.

{: .note-title }

> Example
>
> ```lua
> -- Stream speech in ADPCM while an application is connected
> device.power.set_vout(3.3)
>
> device.pdm.assign_read_event(2041, function(block)
>     network.send_stream(block)
> end, { sample_rate = 12500, format = "adpcm" })
>
> while true do
>     device.sleep_ms(1)
> end
> ```
>
> This Python function turns the blocks an application receives into a WAV file that most players and audio libraries open:
>
> ```python
> import struct
>
>
> def adpcm_to_wav(blocks, sample_rate, channels=1):
>     data = b"".join(blocks)
>     block_size = len(blocks[0])
>     samples = (block_size // channels - 4) * 2 + 1
>     bytes_per_second = sample_rate * block_size // samples
>
>     header = struct.pack(
>         "<4sI4s4sIHHIIHHHH4sI",
>         b"RIFF", 40 + len(data), b"WAVE",
>         b"fmt ", 20, 17, channels, sample_rate, bytes_per_second, block_size, 4, 2, samples,
>         b"data", len(data),
>     )
>
>     return header + data
> ```

{: .note-title }

> Example
>
> ```lua
> -- Keep the most recent second of audio, ready for the moment it's needed
> local recent = {}
>
> device.pdm.assign_read_event(1600, function(block)
>     table.insert(recent, block)
>
>     if #recent > 10 then
>         table.remove(recent, 1)
>     end
> end)
>
> -- Later, such as when a button is pressed
> local audio = table.concat(recent)
> ```

---

#### Disable the microphone read event handler
{: .no_toc}

```lua
device.pdm.unassign_read_event()
```

{: .note-title }

> Returns
>
> - **nil**

{: .note-title }

> Example
>
> ```lua
> -- Stop recording
> device.pdm.unassign_read_event()
> ```

---

### Addressable LEDs (WS2812)

#### Set the colors of addressable LEDs
{: .no_toc}

```lua
device.ws2812.write(pin, colors, { order="GRB", frequency=800000 })
```

{: .note-title }

> Parameters
>
> - `pin` - **string** - The pin name connected to the data input of the first LED. E.g. `"B0"`
> - `colors` - **table** - One color for each LED, in the order the LEDs are chained. Each color is a table of red, green and blue values, then white when `order` includes `W`, each an integer from `0` to `255`. E.g. `{ { 255, 0, 0 }, { 0, 0, 255 } }`

{: .note-title }

> Optional parameters
>
> - `order` - **string** - The order in which the LEDs take each color's values, as the letters `R`, `G`, `B`, and optionally `W`, each once. E.g. `"GRB"` for most WS2812 and SK6812 LEDs, or `"GRBW"` for most RGBW LEDs. Check the LEDs' datasheet. Defaults to `"GRB"`
> - `frequency` - **integer** - The data rate in Hz. Can be `800000`, or `400000` for LEDs such as the WS2811 in its slow mode. Defaults to `800000`

{: .note-title }

> Returns
>
> - **nil** - Returns once every color is sent

{: .note }

> One write can set up to 1365 LEDs, or 1023 when `order` includes `W`. The LEDs keep their colors until the next write. A write uses one of the four PWM instances while it sends. When [PWM](#output-a-pwm-signal-on-a-pin) uses all four, the pin that started PWM first stops.
>
> The data swings to the IO voltage of the port, which starts at 1.8V, so call [`device.power.set_vout(3.3)`](#set-the-io-voltage-for-all-ports) first. PORTA to PORTC share 100mA, as do PORTD to PORTF, and a single LED at full brightness can draw tens of milliamps. Power more LEDs than that allows from a separate supply. Many addressable LEDs, such as the WS2812B and SK6812, are rated for a supply of 3.5V or more, so a port's 3.3V runs them below their rating.

{: .note-title }

> Example
>
> ```lua
> -- Light a ring of 12 RGBW LEDs dim red
> device.power.set_vout(3.3)
>
> local colors = {}
>
> for led = 1, 12 do
>     colors[led] = { 32, 0, 0, 0 }
> end
>
> device.ws2812.write("B0", colors, { order="GRBW" })
> ```

---

## Signal processing library

The `dsp` functions take samples in either of two forms: a table of numbers, or a string of signed 16-bit integers such as a [microphone](#record-audio-from-a-pdm-microphone) block. They work in single precision, so a result carries about 7 significant digits. Samples of any other type raise `samples must be a table or a string`. A table that holds anything other than numbers raises `samples must hold only numbers`, and a string with an odd number of bytes raises `samples must have an even number of bytes`. A `format` other than `"<i2"` or `">i2"` raises `format must be "<i2" or ">i2"`.

### Spectrum and level (DSP)

#### Measure the frequency spectrum of samples
{: .no_toc}

```lua
dsp.spectrum(samples, { window="hann", format="<i2", bands=nil })
```

{: .note-title }

> Parameters
>
> - `samples` - **table** or **string** - `32`, `64`, `128`, `256` or `512` samples, as a table of numbers or a string of signed 16-bit integers

{: .note-title }

> Optional parameters
>
> - `window` - **string** - `"hann"` tapers the samples to zero at both ends, so a sine between two bins spreads into fewer of them. `"none"` uses the samples as they are. Defaults to `"hann"`
> - `format` - **string** - The byte order of a string's samples. `"<i2"` is little-endian, as the microphone records, and `">i2"` is big-endian. Defaults to `"<i2"`
> - `bands` - **table** - Bin numbers that split the bins into bands, in increasing order from `1` up to one more than the number of bins. Each band runs from its bin number up to the bin before the next. E.g. `{ 1, 5, 17, 257 }` makes three bands from 512 samples: bins 1 to 4, 5 to 16 and 17 to 256

{: .note-title }

> Returns
>
> - **table** - The amplitude in each bin, half as many bins as samples. Bin `n` is centred on `(n - 1) * sample_rate / count` Hz, where `count` is the number of samples, so 512 samples at 16000 samples per second make bins 31.25 Hz apart. A sine centred on a bin reads its amplitude there, and the first bin holds the steady level, at 0 Hz
> - **table** - With `bands`, one value for each band instead: the amplitude of the loudest bin in the band

{: .note }

> A 512-sample spectrum takes about 2.5 ms. Any number of samples other than those listed raises `samples must hold 32, 64, 128, 256 or 512 values`, and any other `window` raises `window must be "hann" or "none"`. Band numbers that aren't increasing whole numbers within the bins raise `bands must hold 2 or more increasing bin numbers from 1 to 257`. The last number in the message is one more than the number of bins.

{: .note-title }

> Example
>
> ```lua
> -- Log the bass, middle and treble of each microphone block, as bands of
> -- 0 to 250 Hz, 250 Hz to 2 kHz and 2 kHz to 8 kHz. Bins are 31.25 Hz apart
> device.pdm.assign_read_event(512, function(block)
>     local levels = dsp.spectrum(block, { bands={ 1, 9, 65, 257 } })
>
>     print(string.format("Bass %.0f, middle %.0f, treble %.0f", levels[1], levels[2], levels[3]))
> end)
>
> while true do
>     device.sleep(1)
> end
> ```

---

#### Measure the RMS level of samples
{: .no_toc}

```lua
dsp.rms(samples, { format="<i2" })
```

{: .note-title }

> Parameters
>
> - `samples` - **table** or **string** - At least one sample, as a table of numbers or a string of signed 16-bit integers

{: .note-title }

> Optional parameters
>
> - `format` - **string** - The byte order of a string's samples, as in [`dsp.spectrum()`](#measure-the-frequency-spectrum-of-samples). Defaults to `"<i2"`

{: .note-title }

> Returns
>
> - **number** - The root mean square of the samples. A sine's RMS is its amplitude divided by 1.414

{: .note }

> The RMS includes any steady level in the samples. To measure only what changes, pass the samples through a [high pass filter](#build-a-low-pass-or-high-pass-filter) first. Empty samples raise `samples must hold at least one value`.

{: .note-title }

> Example
>
> ```lua
> -- Log the sound level of each tenth of a second, in dB below the loudest a
> -- 16-bit sample can be
> device.pdm.assign_read_event(1600, function(block)
>     local level = dsp.rms(block)
>
>     print(string.format("%.1f dB", 20 * math.log(math.max(level, 1) / 32767, 10)))
> end)
>
> while true do
>     device.sleep(1)
> end
> ```

---

### Filters (DSP)

#### Build a low pass or high pass filter
{: .no_toc}

```lua
dsp.low_pass(cutoff, sample_rate, { format="<i2" })
dsp.high_pass(cutoff, sample_rate, { format="<i2" })
```

{: .note-title }

> Parameters
>
> - `cutoff` - **number** - The frequency in Hz where the filter starts to cut, by 3 dB. Must be above `0` and below half of `sample_rate`
> - `sample_rate` - **number** - The samples per second of the samples the filter will take. Must be above `0`

{: .note-title }

> Optional parameters
>
> - `format` - **string** - The byte order of string samples, as in [`dsp.spectrum()`](#measure-the-frequency-spectrum-of-samples). Defaults to `"<i2"`

{: .note-title }

> Returns
>
> - **function** - The filter. Call it with a number, a table of numbers or a string of samples, and it returns the filtered samples in the same form. A string's results are rounded and limited to the range of a signed 16-bit integer. The filter keeps its state between calls, so samples split across calls filter the same as one call

{: .note }

> Both are second-order Butterworth filters. A low pass filter passes frequencies below `cutoff`, and cuts each tenfold rise in frequency above it by about 40 dB. A high pass filter does the reverse, and also removes a steady level. A `cutoff` out of range raises `cutoff must be above 0 and below half of sample_rate`, and a `sample_rate` of 0 or less raises `sample_rate must be above 0`.

{: .note-title }

> Example
>
> ```lua
> -- Smooth an analog reading taken 10 times a second, passing changes slower
> -- than 0.5 Hz
> local smooth = dsp.low_pass(0.5, 10)
>
> while true do
>     local reading = smooth(device.analog.get_input("D0"))
>
>     print(string.format("%.3f", reading))
>     device.sleep(0.1)
> end
> ```

---

#### Build a band pass filter
{: .no_toc}

```lua
dsp.band_pass(low, high, sample_rate, { format="<i2" })
```

{: .note-title }

> Parameters
>
> - `low` - **number** - The lowest frequency in Hz to pass. Must be above `0` and below `high`
> - `high` - **number** - The highest frequency in Hz to pass. Must be below half of `sample_rate`
> - `sample_rate` - **number** - The samples per second of the samples the filter will take. Must be above `0`

{: .note-title }

> Optional parameters
>
> - `format` - **string** - The byte order of string samples, as in [`dsp.spectrum()`](#measure-the-frequency-spectrum-of-samples). Defaults to `"<i2"`

{: .note-title }

> Returns
>
> - **function** - The filter, used as a [low pass filter](#build-a-low-pass-or-high-pass-filter) is

{: .note }

> The filter is second order. It passes `low` and `high` 3 dB down and the frequencies between them almost unchanged. A `low` that isn't below `high` raises `low must be below high`, and either out of range raises `low must be above 0 and below half of sample_rate` or the same for `high`.

{: .note-title }

> Example
>
> ```lua
> -- Keep only the speech band of each microphone block
> local speech = dsp.band_pass(300, 3400, 16000)
>
> device.pdm.assign_read_event(1600, function(block)
>     print(string.format("Speech level %.0f", dsp.rms(speech(block))))
> end)
>
> while true do
>     device.sleep(1)
> end
> ```

---

#### Build a notch filter
{: .no_toc}

```lua
dsp.notch(frequency, sample_rate, { format="<i2" })
```

{: .note-title }

> Parameters
>
> - `frequency` - **number** - The frequency in Hz to remove. Must be above `0` and below half of `sample_rate`
> - `sample_rate` - **number** - The samples per second of the samples the filter will take. Must be above `0`

{: .note-title }

> Optional parameters
>
> - `format` - **string** - The byte order of string samples, as in [`dsp.spectrum()`](#measure-the-frequency-spectrum-of-samples). Defaults to `"<i2"`

{: .note-title }

> Returns
>
> - **function** - The filter, used as a [low pass filter](#build-a-low-pass-or-high-pass-filter) is

{: .note }

> The notch is a fifth of `frequency` wide at 3 dB down, so a notch at 50 Hz cuts 45 Hz to 55 Hz, and passes frequencies away from it almost unchanged. A `frequency` out of range raises `frequency must be above 0 and below half of sample_rate`.

{: .note-title }

> Example
>
> ```lua
> -- Remove 50 Hz mains hum from a microphone block
> local no_hum = dsp.notch(50, 16000)
>
> device.pdm.assign_read_event(1600, function(block)
>     local clean = no_hum(block)
>
>     print(string.format("Level without hum %.0f", dsp.rms(clean)))
> end)
>
> while true do
>     device.sleep(1)
> end
> ```

---

#### Build a median filter
{: .no_toc}

```lua
dsp.median(width, { format="<i2" })
```

{: .note-title }

> Parameters
>
> - `width` - **integer** - The number of most recent samples each output is the median of. An odd number from `3` to `31`

{: .note-title }

> Optional parameters
>
> - `format` - **string** - The byte order of string samples, as in [`dsp.spectrum()`](#measure-the-frequency-spectrum-of-samples). Defaults to `"<i2"`

{: .note-title }

> Returns
>
> - **function** - The filter, used as a [low pass filter](#build-a-low-pass-or-high-pass-filter) is

{: .note }

> A median filter removes short spikes, such as a single bad reading, and keeps sharp steps. A spike shorter than half of `width` disappears. The filter starts as if every earlier sample equalled the first. Any other `width` raises `width must be an odd number from 3 to 31`.

{: .note-title }

> Example
>
> ```lua
> -- Ignore a distance sensor's single bad readings
> local steady = dsp.median(5)
>
> for _, reading in ipairs({ 120, 121, 900, 122, 121 }) do
>     print(steady(reading))
> end
> ```

---

## Networking libraries

### Networking (LTE)

#### Send a GET or DELETE request to a web service
{: .no_toc}

```lua
network.get(url, { headers=nil, callback=nil })
network.delete(url, { headers=nil, callback=nil })
```

{: .note-title }

> Parameters
>
> - `url` - **string** - The full address, starting with `https://` or `http://`, including any query string. E.g. `"https://example.com/api?city=Oslo"`. It must name a host, and any port must be a number. It can't contain control characters or invalid UTF-8, and outside the query a `%` must start an escape such as `%20`

{: .note-title }

> Optional parameters
>
> - `headers` - **table** - The request headers, as names mapped to values. E.g. `{ ["Authorization"]="Bearer abc" }`. A name can contain only letters, digits and ``!#$%&'*+-.^_`|~``. A value can't contain control characters other than tab, or invalid UTF-8
> - `callback` - **function** - If given, the call returns at once and this function is called when the request finishes. Called with the same `response` and `error` that the call would otherwise return

{: .note-title }

> Returns
>
> - `response` - **table** - A table of key-value pairs, or `nil` if `error` is set:
>     - `status` - **integer** - The HTTP status code. E.g. `200`
>     - `content` - **string** - The response body
> - `error` - **string** - `nil`, or the reason no response arrived:
>     - `"no network"` - The request did not reach Superstack, or Superstack did not accept it
>     - `"timeout"` - The web service did not answer in time, or its answer did not reach the device
>     - `"connection failed"` - Superstack could not connect to the web service
>     - `"too large"` - The response body was too long
>     - `"no credit"` - The fleet has no [credit](/pages/superstack/credit), so the device did not send the request
>
> With `callback`, the call returns only `error`, which is `nil`

{: .note }

> Superstack makes the request on the device's behalf. [Receive requests from a device](/pages/superstack/api#receive-requests-from-a-device) lists the limits the web service must meet, how Superstack follows redirects, and which responses reach Lua. Only one request can wait at a time, with or without `callback`, and making another raises an error.
>
> A `url` or `headers` that breaks a rule above raises an error that names the rule. The URL and headers fit in about 5000 bytes, and a longer request raises the error `url and headers are too long`.

{: .note-title }

> Example
>
> ```lua
> local response, err = network.get("https://example.com/api/weather?city=Oslo")
>
> if response then
>     print(response.status, response.content)
> else
>     print("Request failed: " .. err)
> end
> ```

---

#### Send a POST, PUT or PATCH request to a web service
{: .no_toc}

```lua
network.post(url, body, { headers=nil, callback=nil })
network.put(url, body, { headers=nil, callback=nil })
network.patch(url, body, { headers=nil, callback=nil })
```

{: .note-title }

> Parameters
>
> - `url` - **string** - The full address, with the same rules as [`network.get()`](#send-a-get-or-delete-request-to-a-web-service)
> - `body` - **string** - The request body, sent unchanged. At most 4096 bytes

{: .note-title }

> Optional parameters
>
> - `headers` - **table** - The request headers, with the same rules as [`network.get()`](#send-a-get-or-delete-request-to-a-web-service)
> - `callback` - **function** - Called with `response` and `error` when the request finishes

{: .note-title }

> Returns
>
> - `response` and `error` - The same as [`network.get()`](#send-a-get-or-delete-request-to-a-web-service)

{: .note }

> The URL and headers fit in about 980 bytes beside a 4096-byte body. A longer request raises the error `url and headers are too long`.

{: .note-title }

> Example
>
> ```lua
> -- Send a reading as JSON without waiting for the answer
> network.post("https://example.com/api/readings", json.encode{ temperature=21.5 }, {
>     headers={ ["Content-Type"]="application/json" },
>     callback=function(response, err)
>         print(err or response.status)
>     end,
> })
> ```

---

#### Send a message to other devices
{: .no_toc}

```lua
network.send_message(content, { imei=imei, expires_in=3600 })
```

{: .note-title }

> Parameters
>
> - `content` - **string** - The message, text or binary. At most 4096 bytes
> - `imei` - **string** or **table** - The 15-digit IMEI of a device in the same fleet, a table of IMEIs, or `"all"` for every device in the fleet except the one that sends the message and any that already have 100 messages queued. Leaving it out raises an error

{: .note-title }

> Optional parameters
>
> - `expires_in` - **integer** - How many seconds Superstack keeps the message for a device that has not collected it. From `30` to `1209600` (14 days)

{: .note-title }

> Returns
>
> - `error` - **string** - `nil` once Superstack has queued the message, or the reason it did not queue it:
>     - `"not in fleet"` - An `imei` names a device that is not paired with the same fleet
>     - `"queue full"` - An `imei` names a device that already has 100 messages queued
>     - `"busy"` - Another message or web request from this device is still waiting for its answer. Send again after it finishes
>     - `"too many messages"` - The devices in the fleet together sent more than 100 messages at once, or more than 20 a second. Wait before sending again
>     - `"no credit"` - The fleet has no [credit](/pages/superstack/credit)
>     - `"no network"` - The message did not reach Superstack, or Superstack did not accept it
>     - `"timeout"` - The answer did not reach the device. The message may have been queued

{: .note }

> `nil` means that the message is queued, not that a device has received it. The other devices receive it in the handler they assign with [`network.assign_message_event()`](#assign-an-event-handler-for-messages), and [How a message reaches a device](/pages/superstack/api#how-a-message-reaches-a-device) describes when. No fleet key is needed.
>
> The call waits for Superstack's answer. It shares the limit of one waiting request with `network.get()` and the other web requests. A handler can run while the main code waits for one of them, and a message sent from the handler then returns `"busy"`. Send from the main loop instead, as the [example that answers a message](#assign-an-event-handler-for-messages) does. About 60 IMEIs fit beside a 4096-byte message. A longer list raises the error `imei names too many devices`.

{: .note-title }

> Example
>
> ```lua
> -- Tell every other device in the fleet that a gate opened
> local err = network.send_message(json.encode{ gate="open" }, { imei="all" })
>
> if err then
>     print("Message not sent: " .. err)
> end
> ```

---

#### Assign an event handler for messages
{: .no_toc}

```lua
network.assign_message_event(handler)
```

{: .note-title }

> Parameters
>
> - `handler` - **function** - The function to call when a message arrives from your application or from another device in the fleet. Called with:
>     - `content` - **string** - The message exactly as it was sent
>     - `sender` - **string** - The IMEI of the device that sent the message, or `nil` if your application sent it. Superstack sets it, so the sending code cannot change it

{: .note-title }

> Returns
>
> - **nil**

{: .note }

> A message that arrives while no handler is assigned, or while the code is stopped, is discarded. [How a message reaches a device](/pages/superstack/api#how-a-message-reaches-a-device) describes when messages arrive and how many the device holds.

{: .note-title }

> Example
>
> ```lua
> -- Switch an output from a JSON message such as {"led":true}
> network.assign_message_event(function(content)
>     device.digital.set_output("B1", json.decode(content).led)
> end)
> ```

{: .note-title }

> Example
>
> ```lua
> -- Answer each device that asks for the battery voltage
> local waiting = {}
>
> network.assign_message_event(function(content, sender)
>     if sender and content == "voltage?" then
>         waiting[#waiting + 1] = sender
>     end
> end)
>
> while true do
>     local imei = table.remove(waiting, 1)
>
>     if imei then
>         local err = network.send_message(tostring(device.power.battery.get_voltage()), { imei=imei })
>
>         if err then
>             print("Answer not sent: " .. err)
>         end
>     end
>
>     device.sleep(1)
> end
> ```
>
> The handler only notes who asked, and the main loop answers. Check `sender` before replying. It is `nil` for a message from your application, and a reply to `nil` raises an error. Never answer every message, because two devices that answer each other never stop, and each message spends credit.

---

#### Disable the message event handler
{: .no_toc}

```lua
network.unassign_message_event()
```

{: .note-title }

> Returns
>
> - **nil**

{: .note-title }

> Example
>
> ```lua
> -- Stop handling messages. Later messages are discarded
> network.unassign_message_event()
> ```

---

#### Check if a stream is open
{: .no_toc}

```lua
network.stream_open()
```

{: .note-title }

> Returns
>
> - **boolean** - `true` while an application is connected to this device's stream, `false` otherwise

{: .note }

> A stream carries live data in both directions between the device and your application, such as a web page or a server. Your application opens it, as [Stream to and from a device](/pages/superstack/api#stream-to-and-from-a-device) describes. Lua can't open or close one. When the application leaves, `network.stream_open()` returns `false` within a second or two, or within 25 seconds if the device loses the network.

{: .warning }

> **A stream spends credit for as long as it is open**, about €0.05 an hour even when nothing is sent. Each message then costs its own size plus 69 bytes, so many small messages cost far more than their content. A 100-byte reading sent once a second costs about €0.61 an hour, and 10 times a second about €6.08 an hour. [What a stream costs](/pages/superstack/credit#what-a-stream-costs) has more examples and ways to spend less.

---

#### Send a message on the stream
{: .no_toc}

```lua
network.send_stream(content)
```

{: .note-title }

> Parameters
>
> - `content` - **string** - The message, text or binary. At most 1024 bytes. A longer one raises the error `stream message cannot be longer than 1024 bytes`

{: .note-title }

> Returns
>
> - `error` - **string** - `nil` once the device has sent the message, or the reason it did not:
>     - `"busy"` - The code is sending faster than about 32 KB a second, counting 69 bytes more than the length of each message. Drop the message, or wait a few milliseconds and send it again
>     - `"closed"` - No application is connected to the stream. Nothing is sent, so nothing is spent

{: .note }

> The call returns at once. Every application connected to the stream receives its own copy, and extra applications cost nothing more.
>
> `nil` does not mean that the message arrived. Neither the device nor Superstack stores a stream message or sends it again, so a message can be lost or arrive out of order. Data that must arrive belongs in [`network.post()`](#send-a-post-put-or-patch-request-to-a-web-service).
>
> 32 KB a second needs a good signal. With a weak signal, messages arrive later or are lost.
>
> A busy stream leaves [GPS](#enable-gps) almost no time, because both use the modem. In a test with 10 messages a second, GPS ran for 1 second in every 48.

{: .note-title }

> Example
>
> ```lua
> -- Send the voltage on D0 once a second, only while someone is watching
> while true do
>     if network.stream_open() then
>         network.send_stream(json.encode{ volts=device.analog.get_input("D0") })
>     end
>
>     device.sleep(1)
> end
> ```

{: .note-title }

> Example
>
> ```lua
> -- Measure 10 times a second, and send 10 readings in each message. This costs about a sixth of what
> -- sending each reading by itself costs
> local readings = {}
>
> while true do
>     if network.stream_open() then
>         readings[#readings + 1] = string.format("%.3f", device.analog.get_input("D0"))
>
>         if #readings == 10 then
>             network.send_stream(table.concat(readings, ","))
>             readings = {}
>         end
>     else
>         readings = {}
>     end
>
>     device.sleep(0.1)
> end
> ```

---

#### Assign an event handler for the stream
{: .no_toc}

```lua
network.assign_stream_event(handler)
```

{: .note-title }

> Parameters
>
> - `handler` - **function** - The function to call when a message arrives on the stream. Called with:
>     - `content` - **string** - The message exactly as your application sent it

{: .note-title }

> Returns
>
> - **nil**

{: .note }

> A message that arrives while no handler is assigned, or while the code is stopped, is discarded. The device holds stream messages that Lua has not handled yet, up to about 4 KB, and counts 17 bytes more than the length of each. While that is full, new ones are lost, so keep the handler short.
>
> A message on the stream can be lost. Send a command that must arrive as a [message](/pages/superstack/api#send-a-message) instead, which reaches the handler of [`network.assign_message_event()`](#assign-an-event-handler-for-messages).

{: .note-title }

> Example
>
> ```lua
> -- Set the brightness of an LED from a slider on a web page, which sends 0 to 100
> network.assign_stream_event(function(content)
>     device.pwm.set_output("B1", tonumber(content))
> end)
>
> while true do
>     device.sleep(1)
> end
> ```

---

#### Disable the stream event handler
{: .no_toc}

```lua
network.unassign_stream_event()
```

{: .note-title }

> Returns
>
> - **nil**

{: .note-title }

> Example
>
> ```lua
> -- Stop handling stream messages. Later ones are discarded, and still spend credit
> network.unassign_stream_event()
> ```

---

#### Check if the network is connected
{: .no_toc}

```lua
network.connected()
```

{: .note-title }

> Returns
>
> - **boolean** - `true` if the LTE network is connected, `false` otherwise

{: .note-title }

> Example
>
> ```lua
> if network.connected() then
>     print("Network is up")
> end
> ```

{: .note-title }

> Example
>
> ```lua
> -- Keep the newest 200 readings in RAM while the network is down
> local readings = {}
>
> while not network.connected() do
>     if #readings == 200 then
>         table.remove(readings, 1)
>     end
>
>     table.insert(readings, device.power.battery.get_voltage())
>     device.sleep(60)
> end
>
> -- Send the buffered readings once the network returns
> if #readings > 0 then
>     network.post("https://example.com/api/readings", table.concat(readings, "\n"))
> end
> ```

{: .note }

> A Lua table is held in RAM, so buffered readings are lost when the code ends, crashes, stops or restarts, or when the S2 restarts. A table that outgrows the free memory raises `not enough memory`. The example keeps 200 readings so that they fit in one 4096-byte request body.

---

#### Set low power mode
{: .no_toc}

```lua
network.low_power_mode(enabled)
```

{: .note-title }

> Parameters
>
> - `enabled` - **boolean** - `true` to turn low power mode on, `false` to turn it off

{: .note-title }

> Returns
>
> - **nil**

{: .warning }

> Low power mode introduces up to **15 minutes of latency** for code uploads, messages, opening a stream, and starting, stopping or restarting the code, because the S2 receives them only at its check-in every 15 minutes. To return to real-time updates, call `network.low_power_mode(false)` and wait up to 15 minutes for the modem to re-register.
>
> Low power mode turns off when the code ends, crashes or is stopped. The S2 always starts with it off.

{: .note }

> In low power mode, on battery or external power:
>
> - The modem uses PSM (Power Saving Mode), so it sleeps between check-ins.
> - When the S2 has no coverage, the modem searches often for 5 minutes, then every 15 minutes, and sleeps between searches.
> - Once the S2 has checked in after starting, the power LED stays off, and the network LED lights only for data and firmware updates. See [status LEDs](/pages/s2-module#status-leds--button).
> - The [battery level](#get-the-battery-level) is updated every minute, instead of every second.
>
> To save the most power, spend the time between measurements in [`device.sleep()`](#sleep-for-a-duration), and turn off sensors on the IO ports with [`device.power.set_vout(0)`](#set-the-io-voltage-for-all-ports).

{: .note-title }

> Example
>
> ```lua
> -- Enable low power mode when the network is not needed
> network.low_power_mode(true)
> ```

---

### Location

#### Enable GPS
{: .no_toc}

```lua
location.gps.enable{ accuracy="HIGH", power_saving="OFF", tracking_interval=1 }
```

{: .note-title }

> Optional parameters
>
> The table itself is required. Pass `{}` to use every default
>
> - `accuracy` - **string** - The accuracy of the fix. `"LOW"` requires three satellites, `"HIGH"` requires four satellites
> - `power_saving` - **string** - The power saving level. Can be `"OFF"`, `"MEDIUM"`, or `"MAX"`. Higher power saving reduces accuracy and increases time to fix
> - `tracking_interval` - **integer** - The period to poll for new location updates. `1` for continuous 1-second updates, or a value between `10` and `65535` seconds for slower updates to save power

{: .note-title }

> Returns
>
> - **nil**

{: .warning }

> `location.gps.enable()` automatically turns on [low power mode](#set-low-power-mode) to allow the modem to share hardware with the GPS. This introduces up to **15 minutes of latency** for code uploads, messages, opening a stream, and starting, stopping or restarting the code. To return to real-time updates, call `location.gps.disable()` followed by `network.low_power_mode(false)`, then wait up to 15 minutes.
>
> GPS and low power mode turn off when the code ends, crashes or is stopped.

{: .note-title }

> Example
>
> ```lua
> -- Start GPS with default settings
> location.gps.enable{}
>
> -- Start GPS with low accuracy to save power
> location.gps.enable{ accuracy="LOW", power_saving="MAX" }
> ```

---

#### Get the latest GPS data
{: .no_toc}

```lua
location.gps.get_latest()
```

{: .note-title }

> Returns
>
> - **table** - A table of key-value pairs. Every value except `satellites` is `nil` until the first fix since the S2 restarted. After that they hold the latest fix, even after `location.gps.disable()`, after the code ends, or after the fix is lost. Compare `time` with [`time.get_unix_time()`](#get-the-current-unix-timestamp) to see how old the fix is
>     - `latitude` - **number** - The latitude in degrees
>     - `longitude` - **number** - The longitude in degrees
>     - `accuracy` - **number** - The location accuracy in meters
>     - `time` - **integer** - When the fix was taken, in Unix milliseconds
>     - `altitude` - **number** - The altitude in meters
>     - `speed` - **number** - The horizontal speed in meters per second
>     - `speed_accuracy` - **number** - The speed accuracy in meters per second
>     - `satellites` - **table** - A table of key-value pairs, present before the first fix too:
>         - `tracked` - **integer** - The number of satellites currently being tracked
>         - `in_fix` - **integer** - The number of satellites currently being used for measurement
>         - `unhealthy` - **integer** - The number of satellites that could not be used for measurement

{: .note-title }

> Example
>
> ```lua
> -- GPS must be enabled before getting a location fix
> location.gps.enable{}
>
> -- Avoid network activity while waiting for a fix. It competes
> -- for the modem hardware and delays acquisition
> device.sleep(60)
>
> local fix = location.gps.get_latest()
>
> if fix.latitude then
>     print(string.format("%.5f, %.5f", fix.latitude, fix.longitude))
> else
>     print("No fix yet. Tracking " .. fix.satellites.tracked .. " satellites")
> end
> ```

---

#### Disable GPS
{: .no_toc}

```lua
location.gps.disable()
```

{: .note-title }

> Returns
>
> - **nil**

{: .warning }

> Disabling GPS alone does **not** restore real-time code updates. Low power mode stays on until `network.low_power_mode(false)` is called or the code ends. After calling it, wait up to 15 minutes for the modem to re-register before code updates arrive in real time.

{: .note-title }

> Example
>
> ```lua
> -- Stop GPS and restore real-time connectivity
> location.gps.disable()
> network.low_power_mode(false)
> ```

---

#### Get the approximate location from the cell
{: .no_toc}

```lua
location.cell.get_latest()
```

The location of the cell tower the S2 is attached to, as the cellular network reports it. It needs no GPS and spends no credit. Its accuracy depends on the cell, so check `accuracy` before relying on it. Superstack sends it to the S2 at each check-in, which happens at least every 15 minutes.

{: .note-title }

> Returns
>
> - **table** - A table of key-value pairs. Every value is `nil` until Superstack has sent a location since the S2 restarted. Superstack sends none while the network has no location for the cell
>     - `latitude` - **number** - The latitude in degrees
>     - `longitude` - **number** - The longitude in degrees
>     - `accuracy` - **integer** - The radius in meters that the S2 is likely within
>     - `time` - **integer** - When the S2 was on that cell, taken at the check-in that brought the location, in Unix milliseconds

{: .note-title }

> Example
>
> ```lua
> local cell = location.cell.get_latest()
>
> if cell.latitude then
>     print(string.format("%.3f, %.3f within %d m", cell.latitude, cell.longitude, cell.accuracy))
> else
>     print("No cell location yet")
> end
> ```

---

## Crypto library

The `crypto` functions hash, sign, encrypt and encode data. Every value they take or return is a Lua string of bytes. A hash, a signature or encrypted data is binary, so [`crypto.to_hex()`](#encode-data-as-hex) or [`crypto.to_base64()`](#encode-data-as-base64) turns it into the text that most web services expect.

A mistake in the code raises an error, such as a key of the wrong length or text that isn't valid hex. Data that fails to decrypt returns `nil` instead, because it comes from outside the code.

### Hashing and signing

#### Hash data with SHA-256
{: .no_toc}

```lua
crypto.sha256(data)
```

{: .note-title }

> Parameters
>
> - `data` - **string** - The data to hash

{: .note-title }

> Returns
>
> - **string** - The 32-byte SHA-256 hash

{: .note-title }

> Example
>
> ```lua
> -- Check a download against the SHA-256 its publisher lists
> local EXPECTED = "<the published SHA-256, in hex>"
>
> local response, err = network.get("https://example.com/calibration.json")
>
> if response and crypto.to_hex(crypto.sha256(response.content)) == EXPECTED then
>     print("Download is intact")
> end
> ```

---

#### Sign data with HMAC-SHA-256
{: .no_toc}

```lua
crypto.hmac_sha256(key, data)
```

{: .note-title }

> Parameters
>
> - `key` - **string** - The signing key, of any length
> - `data` - **string** - The data to sign

{: .note-title }

> Returns
>
> - **string** - The 32-byte signature

{: .note-title }

> Example
>
> ```lua
> -- Sign a webhook, so the receiver knows the data came from code that holds the key
> local SIGNING_KEY = "<your signing key>"
>
> local body = json.encode{ temperature=21.5 }
>
> network.post("https://example.com/webhook", body, {
>     headers={
>         ["Content-Type"]="application/json",
>         ["X-Signature"]=crypto.to_hex(crypto.hmac_sha256(SIGNING_KEY, body)),
>     }
> })
> ```
>
> The receiver signs the body it got with the same key, and compares the two signatures in constant time. In Python:
>
> ```python
> import hashlib, hmac
>
> expected = hmac.new(SIGNING_KEY, body, hashlib.sha256).hexdigest()
> valid = hmac.compare_digest(expected, request.headers["X-Signature"])
> ```

{: .note-title }

> Example
>
> ```lua
> -- Send a reading to Azure IoT Hub, signed with the device's primary key
> local HUB = "<hub name>.azure-devices.net"
> local DEVICE_ID = "<device id>"
> local DEVICE_KEY = "<primary key from the Azure portal>"
>
> local function url_encode(text)
>     return (text:gsub("[^%w%-%._~]", function(character)
>         return string.format("%%%02X", character:byte())
>     end))
> end
>
> -- The token lasts an hour. The clock is known only after the first check-in
> local resource = url_encode(HUB .. "/devices/" .. DEVICE_ID)
> local expiry = time.get_unix_time() // 1000 + 3600
> local signature = crypto.hmac_sha256(crypto.from_base64(DEVICE_KEY), resource .. "\n" .. expiry)
> local token = "SharedAccessSignature sr=" .. resource .. "&sig=" .. url_encode(crypto.to_base64(signature)) .. "&se=" .. expiry
>
> local response, err = network.post(
>     "https://" .. HUB .. "/devices/" .. DEVICE_ID .. "/messages/events?api-version=2021-04-12",
>     json.encode{ temperature=21.5 },
>     { headers={ ["Authorization"]=token, ["Content-Type"]="application/json" } }
> )
> ```

---

### Encryption (AES-GCM)

`crypto.encrypt()` and `crypto.decrypt()` use AES-GCM, which also detects any change to the encrypted data. Superstack relays and queues the encrypted data as it is, between the device and your application.

The encryption key is in the code. Superstack stores the code, and the owner and any member of the fleet can download it, so anyone who can download the code can decrypt the data.

AES-GCM does not stop someone sending an old encrypted message again. If a repeated message would do harm, such as a command to open a lock, put a counter or the time in each message, and have the receiver refuse one it has already seen.

#### Encrypt data
{: .no_toc}

```lua
crypto.encrypt(key, plaintext)
```

{: .note-title }

> Parameters
>
> - `key` - **string** - The encryption key. 16 bytes selects AES-128, and 32 bytes selects AES-256. Any other length raises the error `key must be 16 or 32 bytes`
> - `plaintext` - **string** - The data to encrypt

{: .note-title }

> Returns
>
> - **string** - A 12-byte nonce, then the encrypted data, then a 16-byte tag. It is 28 bytes longer than `plaintext`

{: .note }

> Each call picks a new random nonce, so encrypting the same data twice gives different results. Python's `AESGCM` and Web Crypto read the result once the first 12 bytes are split off as the nonce.
>
> A request body or a message holds at most 4096 bytes, so encrypted data sent either way holds at most 4068 bytes of plaintext.

{: .note-title }

> Example
>
> ```lua
> -- Send an encrypted reading to your own server
> local ENCRYPTION_KEY = crypto.from_hex("<64 hex digits>")
>
> network.post("https://example.com/readings", crypto.encrypt(ENCRYPTION_KEY, json.encode{ temperature=21.5 }), {
>     headers={ ["Content-Type"]="application/octet-stream" }
> })
> ```
>
> The server decrypts it in Python with the [`cryptography`](https://cryptography.io/) package:
>
> ```python
> from cryptography.hazmat.primitives.ciphers.aead import AESGCM
>
> data = request.get_data()
> reading = AESGCM(ENCRYPTION_KEY).decrypt(data[:12], data[12:], None)
> ```

---

#### Decrypt data
{: .no_toc}

```lua
crypto.decrypt(key, ciphertext)
```

{: .note-title }

> Parameters
>
> - `key` - **string** - The encryption key, 16 or 32 bytes. Any other length raises the error `key must be 16 or 32 bytes`
> - `ciphertext` - **string** - A 12-byte nonce, then the encrypted data, then a 16-byte tag, as `crypto.encrypt()` returns it

{: .note-title }

> Returns
>
> - **string** - The decrypted data, or `nil` if the data was changed, is shorter than 28 bytes, or was encrypted with a different key

{: .note-title }

> Example
>
> ```lua
> -- Switch an output from an encrypted message such as {"led":true}
> local ENCRYPTION_KEY = crypto.from_hex("<64 hex digits>")
>
> network.assign_message_event(function(content)
>     local message = crypto.decrypt(ENCRYPTION_KEY, content)
>
>     if message == nil then
>         print("Ignored a message that failed to decrypt")
>         return
>     end
>
>     device.digital.set_output("B1", json.decode(message).led)
> end)
> ```
>
> Your application encrypts the message in Python, then [sends it to the device](/pages/superstack/api):
>
> ```python
> import os, urllib.request
> from cryptography.hazmat.primitives.ciphers.aead import AESGCM
>
> nonce = os.urandom(12)
> message = nonce + AESGCM(ENCRYPTION_KEY).encrypt(nonce, b'{"led":true}', None)
>
> urllib.request.urlopen(urllib.request.Request(
>     f"https://supernext.siliconwitchery.com/fleets/{FLEET_ID}/messages?imei={IMEI}",
>     data=message,
>     headers={"Authorization": f"Bearer {FLEET_KEY}"},
> ))
> ```

---

### Random bytes

#### Get random bytes
{: .no_toc}

```lua
crypto.random(count)
```

{: .note-title }

> Parameters
>
> - `count` - **integer** - How many bytes to return, from `0`. A negative count raises the error `count cannot be negative`

{: .note-title }

> Returns
>
> - **string** - `count` bytes from the hardware random number generator, which nobody can predict

{: .note }

> Use `crypto.random()` for keys and other secrets. [`math.random()`](#standard-libraries) is faster, and suits anything else, such as spreading out retries.

{: .note-title }

> Example
>
> ```lua
> -- Print a new AES-256 key, to copy into the code and your application
> print(crypto.to_hex(crypto.random(32)))
> ```

---

### Hex and base64

#### Encode data as hex
{: .no_toc}

```lua
crypto.to_hex(data)
```

{: .note-title }

> Parameters
>
> - `data` - **string** - The data to encode

{: .note-title }

> Returns
>
> - **string** - Two lowercase hex digits for each byte. E.g. `"\x00\xff"` becomes `"00ff"`

---

#### Decode hex text
{: .no_toc}

```lua
crypto.from_hex(text)
```

{: .note-title }

> Parameters
>
> - `text` - **string** - Two hex digits for each byte, in either case. Text of odd length, or with any other character, raises the error `text is not valid hex`

{: .note-title }

> Returns
>
> - **string** - The decoded bytes

---

#### Encode data as base64
{: .no_toc}

```lua
crypto.to_base64(data, { url=false })
```

{: .note-title }

> Parameters
>
> - `data` - **string** - The data to encode

{: .note-title }

> Optional parameters
>
> - `url` - **boolean** - If `true`, uses the URL-safe alphabet, with `-` and `_` in place of `+` and `/`, and leaves out the `=` padding. JWTs and values in URLs need this. Defaults to `false`. A value other than `true`, `false` or `nil` raises the error `url must be true or false`

{: .note-title }

> Returns
>
> - **string** - The base64 text. E.g. `"\xfb\xff"` becomes `"+/8="`, or `"-_8"` with `url=true`

---

#### Decode base64 text
{: .no_toc}

```lua
crypto.from_base64(text)
```

{: .note-title }

> Parameters
>
> - `text` - **string** - Base64 text in either alphabet, with or without `=` padding. Text with spaces, line breaks or any other character, or with a character after the padding, raises the error `text is not valid base64`

{: .note-title }

> Returns
>
> - **string** - The decoded bytes

---

## System libraries

### Logging

#### Post log to Superstack
{: .no_toc}

```lua
print(...)
```

{: .note-title }

> Parameters
>
> - `...` - **any** - One or more values to print. They are converted to strings and joined with tabs into one log

{: .note-title }

> Returns
>
> - **nil**

{: .note-title }

> Example
>
> ```lua
> -- Simple print
> print("hello world")
>
> -- Print several values in one log, separated by tabs
> print("count", 4 + 3)
>
> -- C printf style formatted prints
> print(string.format("pi = %.4f", math.pi))
> ```

{: .note }

> `print` never waits for the network. Logs wait on the device in a 2048-byte buffer until they are sent, and a log that does not fit is dropped whole. A single `print` of more than 2045 bytes is always dropped. [When a fleet runs out of credit](/pages/superstack/credit#when-a-fleet-runs-out-of-credit), the device discards logs instead of sending them.

---

### Sleep

#### Sleep for a duration
{: .no_toc}

```lua
device.sleep(time)
```

{: .note-title }

> Parameters
>
> - `time` - **number** - The duration to sleep in seconds. E.g. `1.5`

{: .note-title }

> Returns
>
> - **nil**

{: .note }

> Assigned event handlers continue to fire during sleep, once every 100 ms, so an event can wait up to 100 ms for its handler. See [assign an event handler](#assign-an-event-handler-for-a-pin-input-change).

{: .note-title }

> Example
>
> ```lua
> -- Sleep for 1.5 seconds
> device.sleep(1.5)
> ```

---

#### Sleep for a short duration
{: .no_toc}

```lua
device.sleep_ms(time)
```

{: .note-title }

> Parameters
>
> - `time` - **integer** - The duration to sleep in milliseconds. From `0` to `1000`

{: .note-title }

> Returns
>
> - **nil**

{: .note }

> Event handlers do not fire during `device.sleep_ms()`, and stopping the code waits for it to return. Use `device.sleep()` for anything longer.

{: .note-title }

> Example
>
> ```lua
> -- Pulse pin B1 high for 5 milliseconds
> device.digital.set_output("B1", true)
> device.sleep_ms(5)
> device.digital.set_output("B1", false)
> ```

---

### Power

#### Configure the battery charger
{: .no_toc}

```lua
device.power.battery.set_charger_cv_cc(voltage, current)
```

{: .note-title }

> Parameters
>
> - `voltage` - **number** - The termination voltage. Can be `3.50`, `3.55`, `3.60`, `3.65`, `4.00`, `4.05`, `4.10`, `4.15`, `4.20`, `4.25`, `4.30`, `4.35`, `4.40`, or `4.45`
> - `current` - **integer** - The constant charge current in mA. Must be between `32` and `800` in steps of `2`

{: .note-title }

> Returns
>
> - **nil**

{: .note }

> This setting reverts to the firmware default (**3.50V** termination, **32mA** charge current) at reboot. Configure the charger near the top of your code so that it is reapplied whenever the code restarts.

{: .note-title }

> Example
>
> ```lua
> -- Configure the battery charger for a 4.2V 200mAh rated Li-Po cell
> device.power.battery.set_charger_cv_cc(4.2, 200)
> ```

---

#### Get the battery voltage
{: .no_toc}

```lua
device.power.battery.get_voltage()
```

{: .note-title }

> Returns
>
> - **number** - The voltage of the cell in volts

{: .note-title }

> Example
>
> ```lua
> local voltage = device.power.battery.get_voltage()
> print("Battery voltage is "..tostring(voltage).."V")
> ```

---

#### Get the battery current
{: .no_toc}

```lua
device.power.battery.get_current()
```

{: .note-title }

> Returns
>
> - **number** - The current in mA. Positive while the cell charges, negative while it powers the S2, and `0.0` when no current flows

{: .note }

> This is the current at one moment. The radio draws short bursts, so average many readings to estimate how long a battery lasts.
>
> While the cell powers the S2, the current reads in steps of about 0.2mA, or about 1.1mA if [`device.power.battery.set_charger_cv_cc()`](#configure-the-battery-charger) set a charge current above 150mA. A smaller current reads as `0.0`. Current that the S2 takes from USB or external power isn't included. The reading means nothing when no battery is connected, which [`device.power.battery.get_charging_status()`](#get-the-battery-charging-status) returns as `"external_power"`.

{: .note-title }

> Example
>
> ```lua
> -- Average the battery current over a minute
> local total = 0
>
> for reading = 1, 60 do
>     total = total + device.power.battery.get_current()
>     device.sleep(1)
> end
>
> print("Average battery current is "..string.format("%.1f", total / 60).."mA")
> ```

---

#### Get the battery charging status
{: .no_toc}

```lua
device.power.battery.get_charging_status()
```

{: .note-title }

> Returns
>
> - **string** - The charging status: `"charging"`, `"charged"`, or `"discharging"` if a battery is connected, or `"external_power"` if no battery is installed or the battery has a fault

{: .note-title }

> Example
>
> ```lua
> local status = device.power.battery.get_charging_status()
>
> if status ~= "external_power" then
>     print("Battery is "..status)
> else
>     print("Battery not connected. On external power")
> end
> ```

---

#### Set the battery cell
{: .no_toc}

```lua
device.power.battery.set_cell(capacity, { curve=voltages })
```

{: .note-title }

> Parameters
>
> - `capacity` - **integer** - The capacity printed on the cell in mAh. From `10` to `100000`

{: .note-title }

> Optional parameters
>
> - `curve` - **table** - The resting voltage of the cell at 21 levels, from 0% to 100% in steps of 5%. Each must be between `2.3` and `4.45`, and none may be lower than the one before. Defaults to the curve of a 4.2V LiPo cell

{: .note-title }

> Returns
>
> - **nil**

{: .note }

> Call this once near the top of your code, before [`device.power.battery.get_level()`](#get-the-battery-level). The S2 then measures the cell every second, and forgets the cell at reboot.
>
> Leave out `curve` for a LiPo cell that charges to 4.2V. For any other cell, take the curve from the cell's datasheet or [measure it](#measure-the-voltage-curve-of-a-battery-cell). Never estimate the voltages, because a wrong curve gives a wrong level with no error. A discharge graph in a datasheet is usually measured under load, which reads lower than the resting voltage.
>
> A curve that isn't usable raises one of these errors:
>
> - `curve must have 21 voltages, from 0% to 100% in steps of 5%`
> - `curve voltages must be between 2.3 and 4.45`
> - `curve voltages must not fall as the charge rises`

{: .note-title }

> Example
>
> ```lua
> -- A 1000mAh LiPo cell
> device.power.battery.set_charger_cv_cc(4.2, 500)
> device.power.battery.set_cell(1000)
>
> -- The same cell with its own curve. These voltages are the default curve
> device.power.battery.set_cell(1000, { curve={
>     2.701, 3.344, 3.493, 3.544, 3.613, 3.685, 3.735, -- 0% to 30%
>     3.758, 3.773, 3.780, 3.790, 3.808, 3.830, 3.857, -- 35% to 65%
>     3.888, 3.925, 3.974, 4.031, 4.080, 4.131, 4.194  -- 70% to 100%
> } })
> ```

---

#### Get the battery level
{: .no_toc}

```lua
device.power.battery.get_level()
```

{: .note-title }

> Returns
>
> - **integer** - How full the cell is, from `0` to `100` percent

{: .note }

> Calling this before [`device.power.battery.set_cell()`](#set-the-battery-cell) raises the error `call set_cell before get_level`.
>
> The level is an estimate from the cell's voltage and the current in and out of it. It is least accurate just after a boot, while the cell is under a heavy load, and in the middle of the charge, where a cell's voltage barely changes. A LiFePO4 cell has the flattest voltage, so its level is the least accurate.
>
> A cell charged to less than the last voltage of its curve never reaches 100%. The level means nothing when no battery is connected, which [`device.power.battery.get_charging_status()`](#get-the-battery-charging-status) returns as `"external_power"`.

{: .note-title }

> Example
>
> ```lua
> device.power.battery.set_cell(1000)
>
> while true do
>     local level = device.power.battery.get_level()
>     print("Battery level is "..level.."%")
>
>     -- Report less often as the battery runs low
>     device.sleep(level > 20 and 600 or 3600)
> end
> ```

---

#### Measure the voltage curve of a battery cell
{: .no_toc}

Empty a full cell slowly while the S2 logs its voltage, then work out the curve from the log. One run covers every device that uses the same model of cell.

1. Use a cell with a built-in protection circuit, because the run empties it.
1. Connect a steady load to the S2, such as a resistor between a VOUT pin and GND. Choose one that empties the cell in about 20 hours, where `hours = capacity in mAh / battery current in mA`. A faster run reads too low.
1. Charge the cell until [`device.power.battery.get_charging_status()`](#get-the-battery-charging-status) returns `"charged"`.
1. Upload the code below, then unplug the external power.
1. Wait until the log stops, then recharge the cell soon.

```lua
-- Set this to the VOUT that the load needs
device.power.set_vout(3.3)

while true do
    if device.power.battery.get_charging_status() == "discharging" then
        print("cell "..time.get_unix_time().." "..device.power.battery.get_voltage())
    end

    device.sleep(300)
end
```

Each line holds the time in milliseconds and the voltage. The S2 draws a steady power, so its current rises as the voltage falls. Work out the curve in these steps:

1. For each line, divide the time until the next line by the voltage. This is the charge used in that interval.
1. For each line, `level = 100 * charge used after this line / charge used in the whole run`.
1. Read the voltage at 0%, 5% and so on to 100%, and pass the 21 voltages as `curve`.

---

#### Set the IO voltage for all ports
{: .no_toc}

```lua
device.power.set_vout(voltage)
```

{: .note-title }

> Parameters
>
> - `voltage` - **number** - The IO voltage of `PORTA` - `PORTF`. Can be between `1.8` and `3.3` in steps of `0.1`, or `0` to switch the power pins of every port off. Any other value raises `voltage must be between 1.8 and 3.3 in steps of 0.1`

{: .note-title }

> Returns
>
> - **nil**

{: .note }

> At boot, the port rails default to **1.8V**. If a connected sensor requires a higher IO voltage, call this function before communicating with it. The voltage applies to every port at once. It stays set after the code ends, until the code changes it or the S2 restarts.

{: .note-title }

> Example
>
> ```lua
> -- Set the voltage of Vout to 3.3V
> device.power.set_vout(3.3)
> ```

---

### Code files

#### Run another code file
{: .no_toc}

```lua
require(name)
```

{: .note-title }

> Parameters
>
> - `name` - **string** - The path of a code file in the bundle, without `.lua`. E.g. `"sensors"` for `sensors.lua`, or `"lib/sensors"` for `lib/sensors.lua`

{: .note-title }

> Returns
>
> - **any** - The value the file returns, or `true` if it returns nothing

{: .note }

> A file runs once. Later calls with the same name return the value from the first call without running the file again. Files can run other files up to 8 levels deep. Deeper nesting raises `code files are nested too deeply`, and a missing file raises `module not found`.
>
> Unlike desktop Lua, a `.` in the name is not a folder separator, so `require("lib.sensors")` looks for `lib.sensors.lua`. To put `sensors.lua` in a `lib` folder on the device, upload the folder that holds `lib`. See [what an upload sends](/pages/superstack/cli#what-an-upload-sends).

{: .note-title }

> Example
>
> ```lua
> -- sensors.lua returns a table of functions
> local sensors = require("sensors")
> print(sensors.read_temperature())
> ```

---

#### Run a code file without keeping it
{: .no_toc}

```lua
dofile(path)
```

{: .note-title }

> Parameters
>
> - `path` - **string** - The path of a code file in the bundle, including `.lua`. E.g. `"sensors.lua"`, or `"lib/sensors.lua"`

{: .note-title }

> Returns
>
> - **any** - The value the file returns

{: .note }

> The file runs on every call, and nothing keeps its result. Its code and result take memory only while something still refers to the result, so code too large to keep in memory at once can run each part when it needs it and drop the result afterwards. `dofile` counts towards the same 8 levels of nesting as `require`, raises the same errors, and raises `only .lua files can be run` for any other path.

{: .note-title }

> Example
>
> ```lua
> -- calibrate.lua is needed only once, so its memory is freed after this line
> dofile("calibrate.lua").run()
> ```

---

### Timekeeping

The time is not known until the device first checks in to Superstack, which sets its clock to within 2 seconds and corrects it whenever it drifts further. While [GPS](#enable-gps) is enabled, each GPS fix also sets the clock, to the millisecond of the fix.

#### Get the current Unix timestamp
{: .no_toc}

```lua
time.get_unix_time()
```

{: .note-title }

> Returns
>
> - **integer** - The current Unix timestamp (i.e the number of non-leap milliseconds that have elapsed since 00:00:00 UTC on 1 January 1970), or if the time is not yet known, returns the uptime of the device in milliseconds

{: .note-title }

> Example
>
> ```lua
> -- Repeat something for 30 seconds
> local t = time.get_unix_time()
>
> while t + 30000 > time.get_unix_time() do
>     print("waiting")
>     device.sleep(5)
> end
> ```
>
> Note: the returned value is in **milliseconds**, so 30 seconds is `30000`

---

#### Get the current time and date
{: .no_toc}

```lua
time.get_time_date({ unix_epoch=nil, timezone="+00:00" })
```

{: .note-title }

> Optional parameters
>
> - `unix_epoch` - **integer** - A Unix timestamp in milliseconds to convert, as returned by `time.get_unix_time()`. If `nil`, the current time is used, and an error is raised if the time is not yet known
> - `timezone` - **string** - The timezone offset as `"+HH:MM"` or `"-HH:MM"`, from `"-12:59"` to `"+14:59"`. E.g. `"+02:00"` or `"-07:30"`. Defaults to `"+00:00"`

{: .note-title }

> Returns
>
> - **table** - A table of key-value pairs:
>     - `year` - **integer** - The current year
>     - `month` - **integer** - The current month
>     - `day` - **integer** - The current day
>     - `yearday` - **integer** - The day of the year. `1` on 1 January
>     - `weekday` - **integer** - The days since Sunday. `0` on Sunday
>     - `hour` - **integer** - The current hour
>     - `minute` - **integer** - The current minute
>     - `second` - **integer** - The current second

{: .note-title }

> Example
>
> ```lua
> -- Print the current time and date
> local now = time.get_time_date()
>
> print(string.format("The current time is: %02d:%02d", now.hour, now.minute))
> print(string.format("The current date is: %d/%d/%d", now.year, now.month, now.day))
> ```

---

### Device information

#### Hardware version constant
{: .no_toc}

```lua
device.HARDWARE_VERSION
```

{: .note-title }

> Returns
>
> - **string** - Always `"s2-module"`

{: .note-title }

> Example
>
> ```lua
> print(device.HARDWARE_VERSION)
> ```

---

#### Firmware version constant
{: .no_toc}

```lua
device.FIRMWARE_VERSION
```

{: .note-title }

> Returns
>
> - **string** - A string representing the current firmware version. E.g. `"3.0.0"`

{: .note-title }

> Example
>
> ```lua
> print(device.FIRMWARE_VERSION)
> ```

---

#### IMEI constant
{: .no_toc}

```lua
device.IMEI
```

{: .note-title }

> Returns
>
> - **string** - The device's own 15-digit IMEI

{: .note-title }

> Example
>
> ```lua
> -- Tell your server which device a reading came from
> network.post("https://example.com/api/readings", json.encode{ imei=device.IMEI, temperature=21.5 })
> ```

---

### JSON

#### Encode a value as JSON
{: .no_toc}

```lua
json.encode(value)
```

{: .note-title }

> Parameters
>
> - `value` - **any** - A table, string, number, boolean, `nil` or `json.null`. `nil` and `json.null` become `null`. A table whose keys are all whole numbers from 1 up becomes an array, with `null` for each missing key. E.g. `{[1]=1, [3]=3}` becomes `[1,null,3]`. Any other table becomes an object. An empty table becomes `{}`

{: .note-title }

> Returns
>
> - **string** - The JSON text

{: .note }

> Tables can nest up to 16 levels deep. A value that JSON cannot hold, such as a function, raises an error.
>
> An array table whose highest key is above 10 and more than twice its number of keys, such as `{[20]=1}`, raises the error `Cannot serialise table: excessively sparse array`.
>
> An integer is written exactly. Any other number is written to 14 significant digits. A `/` in a string is written as `\/`, so `"https://example.com"` becomes `"https:\/\/example.com"`, which any JSON parser reads back as the same string.

{: .note-title }

> Example
>
> ```lua
> -- Prints {"temperature":21.5,"readings":[1,2,3]}, with the keys in any order
> print(json.encode{ temperature=21.5, readings={1, 2, 3} })
> ```

---

#### Decode JSON text
{: .no_toc}

```lua
json.decode(text)
```

{: .note-title }

> Parameters
>
> - `text` - **string** - The JSON text

{: .note-title }

> Returns
>
> - **any** - The decoded value. Objects and arrays become tables, and `null` becomes `json.null`

{: .note }

> Text that is not valid JSON, or that nests more than 16 levels deep, raises an error. Use `pcall` to handle text that might be invalid.

{: .note-title }

> Example
>
> ```lua
> local ok, message = pcall(json.decode, '{"led":true,"level":null}')
>
> if ok and message.level == json.null then
>     print("No level given")
> end
> ```
