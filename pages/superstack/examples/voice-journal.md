---
title: Voice journal
parent: S2 examples
grand_parent: "S2 & Superstack"
description: Build a push-to-talk voice journal on the S2 Module that streams speech from a PDM microphone to a Python program, which writes it down as text.
image: /assets/images/s2-module-annotated-masthead.png
nav_order: 15
---

# Build a voice journal with a microphone and a button
{: .no_toc }

---

This example is a push-to-talk journal. Hold the button and speak, and the S2 streams your voice to a Python program on your computer as you talk. When you release the button, the program turns the recording into text and adds it to a journal file with the date and time.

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
- A [Stemma QT or Qwiic cable](https://www.digikey.com/en/products/detail/adafruit-industries-llc/4210/10230021), for the microphone.
- An [Adafruit STEMMA QT / Qwiic JST SH 4-pin to Premium Male Headers Cable](https://www.digikey.com/en/products/detail/adafruit-industries-llc/4209/10230003), for the button.
- A soldering iron.
- A computer with Python 3.11 or later. It needs no public address, because the program connects out to Superstack.

---

## Connect the microphone and the button

1. Plug the Stemma QT cable into **PORTA** on the S2 and into the microphone's connector.
1. Solder the male headers cable's red wire's pin to one terminal of the button, and its blue wire's pin to the other. Either way round works.
1. Cover the pins of the black and yellow wires with tape, so that they can't touch anything.
1. Plug the male headers cable into **PORTB** on the S2.

{% include diagrams/s2-examples-voice-journal-wiring.svg title="Voice journal wiring. A Stemma QT cable connects S2 PORTA pin 1 GND to the PDM microphone's GND, pin 2 VOUT1 to 3V, pin 3 A0 to DAT and pin 4 A1 to CLK. A Stemma QT to male headers cable in S2 PORTB connects pin 2 VOUT1, red, to one terminal of the button, and pin 3 B0, blue, to the other. Its black wire, pin 1 GND, and its yellow wire, pin 4 B1, are unconnected." %}

| S2 port | S2 pin | S2 signal | Connects to |
| --- | --- | --- | --- |
| PORTA | 1 | GND | Microphone GND |
| PORTA | 2 | V<sub>OUT1</sub> | Microphone 3V |
| PORTA | 3 | A0, PDM data | Microphone DAT |
| PORTA | 4 | A1, PDM clock | Microphone CLK |
| PORTB | 1 | GND | Unconnected, black wire |
| PORTB | 2 | V<sub>OUT1</sub> | Button, red wire |
| PORTB | 3 | B0, button input | Button, blue wire |
| PORTB | 4 | B1 | Unconnected, yellow wire |

---

## Upload the code

Save this code as `main.lua` and upload it with `superstack dev <imei> main.lua`.

```lua
-- Voice journal. Streams a PDM microphone on PORTA while the button on B0 is held

device.power.set_vout(3.3)

-- 1017 samples are 81 ms of audio, and ADPCM compresses them to one 512-byte message
device.pdm.assign_read_event(1017, function(block)
    if device.digital.get_input("B0") then
        network.send_stream(block)
    end
end, { sample_rate = 12500, format = "adpcm" })

-- device.sleep() hands over events only every 100 ms, which drops blocks
while true do
    device.sleep_ms(1)
end
```

The code prints nothing. It sends audio only while the button is held and the Python program is connected.

---

## Run the journal on your computer

1. Find the id of your fleet, then create a fleet key for the program. The CLI prints the fleet key once:

    ```sh
    superstack fleet list
    superstack key create <fleet_id> voice-journal
    ```

1. Install [`websockets`](https://pypi.org/project/websockets/), which opens the stream, and [`faster-whisper`](https://pypi.org/project/faster-whisper/), which turns speech into text on your own computer:

    ```sh
    pip install websockets faster-whisper
    ```

1. Save this program as `journal.py`, and fill in the fleet id, the IMEI and the fleet key:

    ```python
    import io
    import struct
    from datetime import datetime

    from faster_whisper import WhisperModel
    from websockets.sync.client import connect

    ADDRESS = "wss://supernext.siliconwitchery.com/fleets/<fleet_id>/devices/<imei>/stream?format=binary"
    FLEET_KEY = "<fleet_key>"

    model = WhisperModel("base", device="cpu", compute_type="int8")

    with connect(ADDRESS, max_queue=None) as stream:
        stream.send(FLEET_KEY)
        print("Listening. Press Ctrl-C to stop")

        while True:
            audio = stream.recv()

            # A second without audio means the button was released
            try:
                while True:
                    audio += stream.recv(timeout=1)
            except TimeoutError:
                pass

            # A WAV header for ADPCM: 1 channel, 12500 samples a second, 1017 samples in each 512 bytes
            header = struct.pack(
                "<4sI4s4sIHHIIHHHH4sI",
                b"RIFF", 40 + len(audio), b"WAVE",
                b"fmt ", 20, 17, 1, 12500, 12500 * 512 // 1017, 512, 4, 2, 1017,
                b"data", len(audio),
            )

            segments, _ = model.transcribe(io.BytesIO(header + audio))
            text = " ".join(segment.text.strip() for segment in segments)
            entry = f"{datetime.now():%Y-%m-%d %H:%M} {text}"
            print(entry)

            with open("journal.txt", "a") as journal:
                journal.write(entry + "\n")
    ```

1. Run it:

    ```sh
    python journal.py
    ```

    The first run downloads the speech model, about 145 MB, and can warn that the download is unauthenticated. That does no harm.

1. Wait about 5 seconds after `Listening` for the S2 to join the stream. Then hold the button, speak, and release it. The program prints each entry and adds it to `journal.txt`:

    ```
    2026-12-23 15:32 Remember to order more bolts for the workshop on Monday.
    ```

{: .warning }
> **The stream spends credit until you stop the program.** That costs about €0.05 an hour while nobody speaks. Speech costs about €0.43 a minute, so a 10-second entry costs about €0.07. Press Ctrl-C when you finish. [What a stream costs](/pages/superstack/credit#what-a-stream-costs) explains the price.

---

## How the code works

1. **Power.** [`device.power.set_vout(3.3)`](/pages/superstack/lua#set-the-io-voltage-for-all-ports) raises the port supply from its 1.8V default to 3.3V, for the microphone and the button.
1. **Record.** [`device.pdm.assign_read_event(1017, ...)`](/pages/superstack/lua#assign-an-event-handler-for-microphone-audio) records the microphone without a break, so the start of a sentence isn't lost while the microphone starts up. `12500` is the lowest sample rate the S2 records at, and is enough for speech. `format = "adpcm"` compresses the audio to about a quarter of its size.
1. **Check the button.** [`device.digital.get_input("B0")`](/pages/superstack/lua#get-the-digital-value-on-a-pin) pulls B0 low by default. The button connects B0 to 3.3V, so B0 reads `true` while it is held. The handler checks it once per block, every 81 ms.
1. **Stream.** [`network.send_stream(block)`](/pages/superstack/lua#send-a-message-on-the-stream) sends the block's 512 bytes as one message. That makes 6.3 KB a second, well below the 32 KB a second that a stream carries in good signal. When no program is connected, it sends nothing and spends nothing.
1. **Connect.** `journal.py` opens the [stream](/pages/superstack/api#stream-to-and-from-a-device) and sends the fleet key as its first message. `format=binary` in the address keeps the audio's exact bytes. `max_queue=None` lets the program keep receiving while it turns the last recording into text.
1. **Find the end.** The program collects messages until none arrives for a second. It needs no message that says the button was released, which could be lost like any other message on a stream.
1. **Write it down.** The program puts a WAV header in front of the audio, and Whisper decodes the ADPCM. It detects the language and returns the text. For better accuracy, change `"base"` to `"small"`, which is a larger download and takes longer for each entry.

---

## Errors

`journal.py` stops when the stream closes. The last line it prints ends with the reason, such as `the fleet key is not valid, create a new one`. [When a stream closes](/pages/superstack/api#when-a-stream-closes) lists every reason. If the connection was lost, run the program again.

| What you see | Cause |
| --- | --- |
| No entry appears | The S2 hasn't joined the stream yet, its code isn't running, or B0 stays low. Wait a few seconds and try again. Check that `superstack device list` shows the code running, and check the button's solder joints. |
| An entry has no text, or only a stray word such as `You` | Whisper heard no speech. Check that the microphone's cable is in PORTA, and that its L/R jumper selects the left channel. Speak closer to the microphone. |
| Words are missing, or one recording becomes two entries | Messages were lost on the way. Move the S2 to where its [signal](/pages/superstack/cli#device-states) is better. |
| Entries appear when nobody presses the button | B0 is connected to 3.3V all the time. Check that the button's terminals and wires don't touch. |
