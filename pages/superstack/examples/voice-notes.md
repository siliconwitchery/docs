---
title: Voice notes
parent: S2 examples
grand_parent: "S2 & Superstack"
description: Build a push-to-talk voice recorder on the S2 Module that sends speech from a PDM microphone to a Node program, which saves each note as a WAV file.
image: /assets/images/s2-module-annotated-masthead.png
nav_order: 15
---

# Record voice notes with a microphone and a button
{: .no_toc }

---

This example is a push-to-talk recorder. Hold the button and speak, and the S2 sends your voice to a program on your computer as you talk. When you release the button, the program saves the note as a WAV file, and an LED on the S2 lights to say that it's saved.

The S2 needs only cellular coverage, so it can be in your pocket or on another continent from the computer. The same code suits a voice logbook for a boat, a site inspection or a field survey.

---

## Contents
{: .no_toc}

1. TOC
{:toc}

---

## What you need

- An S2 Module paired with a fleet. [Get started](/pages/s2-superstack) pairs one.
- An [Adafruit PDM Microphone Breakout with JST SH Connector](https://www.digikey.com/en/products/detail/adafruit-industries-llc/4346/10447003). Adafruit's [PDM microphone guide](https://learn.adafruit.com/adafruit-pdm-microphone-breakout) describes its pins.
- An [Adafruit 16mm Panel Mount Momentary Pushbutton](https://www.digikey.com/en/products/detail/adafruit-industries-llc/1505/26744537), or any other button that connects its two terminals while you hold it.
- A [Lite-On LTL-307EE red LED](https://www.digikey.com/en/products/detail/liteon/LTL-307EE/140833), or any other red LED.
- A [Stackpole CF14JT330R 330Ω resistor](https://www.digikey.com/en/products/detail/stackpole-electronics-inc/CF14JT330R/1741399).
- A [Stemma QT or Qwiic cable](https://www.digikey.com/en/products/detail/adafruit-industries-llc/4210/10230021), for the microphone.
- An [Adafruit STEMMA QT / Qwiic JST SH 4-pin to Premium Male Headers Cable](https://www.digikey.com/en/products/detail/adafruit-industries-llc/4209/10230003), for the button and the LED.
- A soldering iron.
- A computer with [Node.js](https://nodejs.org) 22 or later. It needs no public address, because the program connects out to Superstack.

---

## Connect the microphone, the button and the LED

1. Plug the Stemma QT cable into **PORTA** on the S2 and into the microphone's connector.
1. Solder the male headers cable's red wire's pin to one terminal of the button, and its blue wire's pin to the other. Either way round works.
1. Solder the resistor to the LED's longer lead, and the yellow wire's pin to the resistor's other end.
1. Solder the black wire's pin to the LED's shorter lead.
1. Plug the male headers cable into **PORTB** on the S2.

{% include diagrams/s2-examples-voice-notes-wiring.svg title="Voice notes wiring. A Stemma QT cable connects S2 PORTA pin 1 GND to the PDM microphone's GND, pin 2 VOUT1 to 3V, pin 3 A0 to DAT and pin 4 A1 to CLK. A Stemma QT to male headers cable in S2 PORTB connects pin 1 GND, black, to the LED's shorter lead, pin 2 VOUT1, red, to one terminal of the button, pin 3 B0, blue, to the button's other terminal, and pin 4 B1, yellow, through a 330 ohm resistor to the LED's longer lead." %}

| S2 port | S2 pin | S2 signal | Connects to |
| --- | --- | --- | --- |
| PORTA | 1 | GND | Microphone GND |
| PORTA | 2 | V<sub>OUT1</sub> | Microphone 3V |
| PORTA | 3 | A0, PDM data | Microphone DAT |
| PORTA | 4 | A1, PDM clock | Microphone CLK |
| PORTB | 1 | GND | LED's shorter lead, black wire |
| PORTB | 2 | V<sub>OUT1</sub> | Button, red wire |
| PORTB | 3 | B0, button input | Button, blue wire |
| PORTB | 4 | B1, LED output | Resistor, then the LED's longer lead, yellow wire |

---

## Upload the code

Save this code as `main.lua` and upload it with `superstack dev <imei> main.lua`.

```lua
-- Voice notes. Sends speech from a PDM microphone on PORTA while the button on B0 is held.
-- The LED on B1 lights once the note is saved

device.power.set_vout(3.3)

local recording = false

network.assign_message_event(function(content)
    device.digital.set_output("B1", content == "saved")
end)

-- 2041 samples are 163 ms of audio, and ADPCM compresses them to 1024 bytes
device.pdm.assign_read_event(2041, function(block)
    if device.digital.get_input("B0") then
        device.digital.set_output("B1", false)
        network.send_message(block)
        recording = true
    elseif recording then
        recording = network.send_message("end") == "busy" -- Try again after the next block
    end
end, { sample_rate = 12500, format = "adpcm" })

while true do
    device.sleep(1)
end
```

The code prints nothing. It sends audio only while the button is held.

---

## Run the recorder on your computer

1. Find the id of your fleet, then create a fleet key for the program. The CLI prints the fleet key once:

    ```sh
    superstack fleet list
    superstack key create <fleet_id> voice-notes
    ```

1. Save this program as `recorder.mjs`, and fill in the fleet id and the fleet key:

    ```js
    import { writeFileSync } from "node:fs"

    const socket = new WebSocket("wss://supernext.siliconwitchery.com/fleets/<fleet_id>/messages?format=binary")
    socket.binaryType = "arraybuffer"
    socket.onopen = () => socket.send("<fleet_key>")
    socket.onclose = (event) => console.log("Closed:", event.reason)

    const notes = {}

    socket.onmessage = (event) => {
        // Each message is the device's IMEI, a space, then what Lua sent
        const message = Buffer.from(event.data)

        if (message.toString("latin1", 0, 6) === "error ") {
            console.log(message.toString())
            return
        }

        const imei = message.toString("latin1", 0, 15)
        const content = message.subarray(16)

        if (content.toString() !== "end") {
            notes[imei] ??= []
            notes[imei].push(content)
            return
        }

        const audio = Buffer.concat(notes[imei] ?? [])
        delete notes[imei]

        const file = `${imei}-${Date.now()}.wav`
        writeFileSync(file, Buffer.concat([wavHeader(audio.length), audio]))
        console.log("Saved", file)
        socket.send(`${imei} saved`)
    }

    // ADPCM, 1 channel, 12500 samples a second, 2041 samples in each 1024 bytes
    function wavHeader(length) {
        const header = Buffer.alloc(48)
        header.write("RIFF", 0)
        header.writeUInt32LE(40 + length, 4)
        header.write("WAVEfmt ", 8)
        header.writeUInt32LE(20, 16)
        header.writeUInt16LE(17, 20)
        header.writeUInt16LE(1, 22)
        header.writeUInt32LE(12500, 24)
        header.writeUInt32LE(Math.floor(12500 * 1024 / 2041), 28)
        header.writeUInt16LE(1024, 32)
        header.writeUInt16LE(4, 34)
        header.writeUInt16LE(2, 36)
        header.writeUInt16LE(2041, 38)
        header.write("data", 40)
        header.writeUInt32LE(length, 44)
        return header
    }
    ```

1. Run it, and leave it running:

    ```sh
    node recorder.mjs
    ```

1. Hold the button, speak, and release it. The program saves the note in the same folder, prints its name, and the LED lights:

    ```
    Saved 359404230000001-1798051941689.wav
    ```

Every S2 in the fleet that runs this code can record at the same time. Each note's file name starts with the IMEI of the S2 that recorded it.

A minute of speech is about 0.38 MB, which costs about €0.38 plus the network overhead. The program costs nothing while it waits. [What messages cost](/pages/superstack/credit#what-messages-cost) explains the price.

---

## How the code works

1. **Power.** [`device.power.set_vout(3.3)`](/pages/superstack/lua#set-the-io-voltage-for-all-ports) raises the port supply from its 1.8V default to 3.3V, for the microphone, the button and the LED.
1. **Record.** [`device.pdm.assign_read_event(2041, ...)`](/pages/superstack/lua#assign-an-event-handler-for-microphone-audio) records the microphone without a break, so the start of a sentence isn't lost while the microphone starts up. `12500` is the lowest sample rate the S2 records at, and is enough for speech. `format = "adpcm"` compresses the audio to about a quarter of its size.
1. **Check the button.** [`device.digital.get_input("B0")`](/pages/superstack/lua#get-the-digital-value-on-a-pin) pulls B0 low by default. The button connects B0 to 3.3V, so B0 reads `true` while it is held. The handler checks it once per block, every 163 ms.
1. **Send.** [`network.send_message(block)`](/pages/superstack/lua#send-a-message-to-your-application) sends each block to the program and returns at once. Speech makes 6.3 KB a second, well below the 25 KB a second that a device sends in good signal.
1. **End the note.** The first block after the button is released sends `end` instead of audio. Messages arrive in order, so the program has the whole note by then.
1. **Save it.** `recorder.mjs` connects to the [WebSocket](/pages/superstack/api#send-and-receive-over-a-websocket) once and waits. It collects the blocks from each S2 by IMEI, puts a WAV header in front of them, and writes the file. `format=binary` in the address keeps the audio's exact bytes.
1. **Answer.** The program sends `saved` back to the S2 that recorded the note, and [`network.assign_message_event`](/pages/superstack/lua#assign-an-event-handler-for-messages) lights the LED. The next note turns it off.

---

## Errors

The program stops when the WebSocket closes. The last line it prints gives the reason, such as `Closed: the fleet key is not valid, create a new one`. [Message errors](/pages/superstack/api#message-errors) lists every reason. A line with no reason means that the connection was lost, so run the program again.

| What you see | Cause |
| --- | --- |
| Nothing is saved | The S2's code isn't running, or B0 stays low. Check that `superstack device list` shows the code running, and check the button's solder joints. |
| A note is silent | Check that the microphone's cable is in PORTA, and that its L/R jumper selects the left channel. |
| Parts of a note are missing | The audio was recorded faster than the network carried it. Move the S2 to where its [signal](/pages/superstack/cli#device-states) is better. |
| Notes are saved when nobody presses the button | B0 is connected to 3.3V all the time. Check that the button's terminals and wires don't touch. |
| The LED never lights, but notes are saved | The LED is the wrong way round. Its longer lead goes to the resistor. |
