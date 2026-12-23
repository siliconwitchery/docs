---
title: Telemetry dashboard
parent: S2 examples
grand_parent: "S2 & Superstack"
description: Build a live web dashboard for a fleet of S2 Modules that shows a reading from each one every second and switches its LED, with no server of your own.
image: /assets/images/s2-module-annotated-masthead.png
nav_order: 16
---

# Build a live telemetry dashboard for a fleet
{: .no_toc }

---

This example is a web page that shows a live reading from every S2 in a fleet, once a second, with buttons that switch an LED on each one. The page is a single file with no server behind it. Open it, enter a fleet key, and each S2 adds itself to the table.

The S2s send only while a page is open. A potentiometer stands in for the sensor, so replace it with whatever you want to watch, such as a tank level, a battery bank or a machine's temperature. Replace the LED with a relay to switch real equipment.

---

## Contents
{: .no_toc}

1. TOC
{:toc}

---

## What you need

- One or more S2 Modules paired with the same fleet. [Get started](/pages/s2-superstack) pairs one.
- A web browser.

For each S2:

- A [Bourns PDB181-E420K-103B 10K potentiometer](https://www.digikey.com/en/products/detail/bourns-inc/PDB181-E420K-103B/3780676), or any other 10K potentiometer. The [PDB18 datasheet](https://www.bourns.com/docs/product-datasheets/pdb18.pdf) shows its terminals.
- A [JST SHR-07V-S-B housing](https://www.digikey.com/en/products/detail/jst-sales-america-inc/SHR-07V-S-B/759871) and three [JST ASSHSSH28K152 pre-crimped leads](https://www.digikey.com/en/products/detail/jst-sales-america-inc/ASSHSSH28K152/6009452), for the potentiometer.
- A [Lite-On LTL-307EE red LED](https://www.digikey.com/en/products/detail/liteon/LTL-307EE/140833), or any other red LED.
- A [Stackpole CF14JT330R 330Ω resistor](https://www.digikey.com/en/products/detail/stackpole-electronics-inc/CF14JT330R/1741399).
- An [Adafruit STEMMA QT / Qwiic JST SH 4-pin to Premium Male Headers Cable](https://www.digikey.com/en/products/detail/adafruit-industries-llc/4209/10230003), for the LED.
- A soldering iron.

---

## Connect the potentiometer and the LED

1. Push one end of each JST lead into positions 1, 2 and 3 of the housing.
1. Cut the contacts off the other ends and strip the wires. Solder the lead from position 3 to the potentiometer's middle terminal, and the leads from positions 1 and 2 to its two outer terminals. Swapping the outer two reverses the direction the voltage rises in.
1. Plug the housing into **PORTD** on the S2.
1. Solder the resistor to the LED's longer lead, and the male headers cable's yellow wire's pin to the resistor's other end.
1. Solder the black wire's pin to the LED's shorter lead.
1. Cover the pins of the red and blue wires with tape, so that they can't touch anything.
1. Plug the male headers cable into **PORTB** on the S2.

{% include diagrams/s2-examples-telemetry-dashboard-wiring.svg title="Telemetry dashboard wiring. Three JST leads connect S2 PORTD to the potentiometer: pin 1 GND to one outer terminal, pin 2 VOUT2 to the other outer terminal, and pin 3 D0 to the middle terminal. The diagram draws them in black, red and blue to tell them apart. A Stemma QT to male headers cable in S2 PORTB connects pin 1 GND, black, to the LED's shorter lead, and pin 4 B1, yellow, through a 330 ohm resistor to the LED's longer lead. Its red wire, pin 2 VOUT1, and its blue wire, pin 3 B0, are unconnected." %}

| S2 port | S2 pin | S2 signal | Connects to |
| --- | --- | --- | --- |
| PORTD | 1 | GND | Potentiometer, an outer terminal |
| PORTD | 2 | V<sub>OUT2</sub> | Potentiometer, the other outer terminal |
| PORTD | 3 | D0, analog input | Potentiometer, the middle terminal |
| PORTB | 1 | GND | LED's shorter lead, black wire |
| PORTB | 2 | V<sub>OUT1</sub> | Unconnected, red wire |
| PORTB | 3 | B0 | Unconnected, blue wire |
| PORTB | 4 | B1, LED output | Resistor, then the LED's longer lead, yellow wire |

---

## Upload the code

Save this code as `main.lua`, and upload it to every device in the fleet with `superstack upload <fleet_id> main.lua`.

```lua
-- Telemetry dashboard. Sends the voltage on D0 every second while a dashboard is open,
-- and switches the LED on B1 from it

device.power.set_vout(3.3)

local watched = true

network.assign_message_event(function(content)
    if content == "watch" then
        watched = true
    else
        device.digital.set_output("B1", content == "on")
    end
end)

while true do
    if watched then
        local err = network.send_message(json.encode{ volts=device.analog.get_input("D0") })
        watched = err ~= "no application"
    end

    device.sleep(1)
end
```

---

## Open the dashboard

1. Find the id of your fleet, then create a fleet key for the dashboard. The CLI prints the fleet key once:

    ```sh
    superstack fleet list
    superstack key create <fleet_id> dashboard
    ```

1. Save this page as `dashboard.html`:

    ```html
    <!DOCTYPE html>
    <meta charset="utf-8">
    <title>Telemetry</title>

    <input id="fleet" placeholder="Fleet id">
    <input id="key" type="password" placeholder="Fleet key">
    <button id="connect">Connect</button>
    <table id="devices"></table>

    <script>
        const find = (id) => document.getElementById(id)

        find("connect").onclick = () => {
            const socket = new WebSocket(`wss://supernext.siliconwitchery.com/fleets/${find("fleet").value}/messages`)
            const rows = {}
            find("devices").replaceChildren()
            find("connect").disabled = true

            socket.onopen = () => {
                socket.send(find("key").value)
                socket.send("all watch")
            }

            socket.onmessage = (event) => {
                if (event.data.startsWith("error ")) {
                    console.log(event.data)
                    return
                }

                // Each message is the device's IMEI, a space, then what Lua sent
                const imei = event.data.slice(0, 15)
                const reading = JSON.parse(event.data.slice(16))

                if (!rows[imei]) {
                    rows[imei] = find("devices").insertRow()
                    rows[imei].innerHTML = `<td>${imei}</td><td></td><td><button>On</button><button>Off</button></td>`
                    const [on, off] = rows[imei].querySelectorAll("button")
                    on.onclick = () => socket.send(`${imei} on`)
                    off.onclick = () => socket.send(`${imei} off`)
                }

                rows[imei].cells[1].textContent = `${reading.volts.toFixed(2)} V`
            }

            socket.onclose = (event) => {
                find("connect").disabled = false
                alert(event.reason || "Disconnected")
            }
        }
    </script>
    ```

1. Open the file in a browser, enter the fleet id and the fleet key, and press **Connect**. Each S2 appears within a few seconds, or longer in a fleet of more than about 30. One in [low power mode](/pages/superstack/lua#set-low-power-mode) can take up to 15 minutes.
1. Turn a potentiometer, and its voltage changes on the page. Press **On** to light that S2's LED.

The page works the same from a file, from GitHub Pages or from any other web host. The browser forgets the fleet key when you close the page.

{: .warning }
> **Every S2 spends credit while a dashboard is open.** Each reading is small, so most of the cost is network overhead. Close the page when you finish, and the S2s stop within a few seconds. Several open pages cost no more than one. [What messages cost](/pages/superstack/credit#what-messages-cost) explains the price.

---

## How the code works

1. **Connect.** The page opens one [WebSocket](/pages/superstack/api#send-and-receive-over-a-websocket) for the whole fleet, and sends the fleet key as its first message.
1. **Wake the fleet.** `all watch` sends the message `watch` to every S2 in the fleet. It wakes the ones that are idle, and [`network.assign_message_event`](/pages/superstack/lua#assign-an-event-handler-for-messages) sets `watched`.
1. **Measure and send.** Every second, [`device.analog.get_input("D0")`](/pages/superstack/lua#read-the-analog-value-on-a-pin) reads the voltage, and [`network.send_message()`](/pages/superstack/lua#send-a-message-to-your-application) sends it to every open dashboard as JSON.
1. **Show it.** Each message starts with the IMEI of the S2 that sent it. The page adds a row the first time it sees an IMEI, and updates that row afterwards.
1. **Switch the LED.** The buttons send `on` or `off` to one IMEI, so only that S2 changes. To switch the whole fleet, send `all on`.
1. **Stop.** Once the last page closes, `network.send_message()` returns `"no application"`, and the S2 sends nothing more until the next `watch`. An S2 that restarts tries once, in case a page is open.

---

## Errors

The page shows a message when the WebSocket closes, such as `the fleet key is not valid, create a new one`. [Message errors](/pages/superstack/api#message-errors) lists every reason. `Disconnected` means that the connection was lost, so press **Connect** again.

| What you see | Cause |
| --- | --- |
| An S2 never appears | Its code isn't running, or it isn't paired with this fleet. Check it with `superstack device list`. |
| The voltage stays at 0 or 3.3 V | The lead from PORTD pin 3 isn't on the potentiometer's middle terminal. |
| The LED never lights | The LED is the wrong way round. Its longer lead goes to the resistor. |
