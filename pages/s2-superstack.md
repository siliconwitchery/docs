---
title: "S2 & Superstack"
description: Set up your first S2 Module from Claude, ChatGPT or the Superstack CLI. Pair the S2 with a fleet and run print("hello world") over cellular.
image: /assets/images/s2-module-annotated-masthead.png
nav_order: 2
has_children: true
has_toc: false
redirect_from:
  - /pages/superstack/
  - /pages/superstack
  - /pages/blog/getting-started-with-s2-superstack/
  - /pages/blog/build-a-5g-connected-air-quality-monitor-in-minutes/
  - /pages/blog/easy-air-quality-monitoring-with-superstack/
---

# Get started with the S2 Module
{: .no_toc }

---

![Silicon Witchery S2 Module](/assets/images/s2-module-annotated-masthead.png)

This guide takes a new S2 Module from the box to running its first line of Lua over cellular. It takes about ten minutes. You can do it all from an AI app, such as Claude or ChatGPT on your phone or computer, or from the `superstack` CLI on your computer.

[Examples](/pages/superstack/examples){: .btn .btn-purple}
[Lua reference](/pages/superstack/lua){: .btn .btn-purple}
[CLI reference](/pages/superstack/cli){: .btn}

---

## Contents
{: .no_toc}

1. TOC
{:toc}

---

## What you need

- An S2 Module.
- A USB-C cable, and a computer or USB phone charger to plug it into.
- Claude, ChatGPT, Claude Code or Codex. To work without AI, a computer running macOS, Windows or Linux.
- A GitHub or GitLab account, to log in to Superstack.

You don't need a SIM card or a data plan. Every S2 has both built in, with [starter credit](/pages/superstack/credit) for its first fleet.

---

## Step 1: Add Superstack to your AI app

The Superstack connector lets your AI app read these docs, set up your S2, write its Lua and read its log. Add it once, with this URL:

```
https://supernext.siliconwitchery.com/mcp
```

To work without AI, skip to [set up with the CLI](#set-up-with-the-cli).

### Add Superstack to Claude

1. On claude.ai or in the Claude desktop app, open **Customize**, then **Connectors**.
1. Choose **Add custom connector**.
1. Enter `Superstack` as the name and the URL above, then choose **Add**.

Superstack then works in the Claude mobile app too. On the Free plan, Claude allows one custom connector. On a Team or Enterprise plan, an owner of your organisation adds the connector under **Organization settings**, then **Connectors**.

### Add Superstack to ChatGPT

1. On chatgpt.com, open **Plugins**, choose **+**, then **Add custom MCP server**.
1. Enter `Superstack` as the name and the URL above as the **Server URL**, and choose **OAuth** for authentication.
1. Select **I understand and want to continue**, then choose **Create as a plugin**.
1. Install the plugin, then choose **Connect**.

Superstack then works in the ChatGPT desktop and mobile apps too. In a chat, type `@` and choose Superstack.

### Add Superstack to Claude Code

In a terminal, run:

```sh
claude mcp add --transport http --scope user superstack https://supernext.siliconwitchery.com/mcp
```

### Add Superstack to Codex

1. In a terminal, run:

    ```sh
    codex mcp add superstack --url https://supernext.siliconwitchery.com/mcp
    ```

1. Log in to Superstack:

    ```sh
    codex mcp login superstack
    ```

    Codex opens a page titled **Log in to Superstack**. Choose **Log in with GitHub** or **Log in with GitLab**, and approve the login.

---

## Step 2: Find the IMEI

The IMEI is the 15-digit number that identifies your S2. Turn the S2 over. The IMEI is printed on the label on the back, as text and as a QR code. From a phone, you can show your AI app a photo of the label instead of typing it.

{% include diagrams/s2-module-labeling.svg title="S2 Module labelling: the IMEI label, with the IMEI digits and a QR code, sits on the back of the board below the S2 Module marking." %}

---

## Step 3: Power on the S2

1. Plug the USB-C cable into the USB-C power port on the S2.
1. Plug the other end into your computer or a USB phone charger.
1. Watch the network status LED, next to the pairing button.

{% include diagrams/s2-superstack-power-and-pairing.svg title="S2 Module power and pairing: the USB-C power port sits in the middle of the bottom edge. The pairing button sits above it, and the network status LED sits right of the pairing button." %}

The network status LED comes on while the S2 starts, then blinks slowly while it searches for a cellular network. Wait until it has blinked and then stays on. The S2 is then connected and ready to pair.

| Network status LED | Meaning | What to do |
|--------------------|---------|------------|
| Slow blinking <br> ▇▇▇▇▁▁▁▁▇▇▇▇▁▁ | Searching for a cellular network | Wait |
| On <br> ▇▇▇▇▇▇▇▇▇▇▇▇▇▇ | Connected and ready to pair | Go to step 4 |
| Strobe <br> ▁▇▁▇▁▇▁▇▁▇▁▇▁▇ | Updating its firmware | Wait, and keep it powered |

{: .note }
**A new S2 often updates its firmware the first time it connects.** The network status LED strobes while the S2 downloads an update, then the S2 restarts to install it, and may repeat this a few times. Keep the S2 powered, and wait until the LED blinks slowly and then stays on. [Automatic firmware updates](/pages/s2-module#automatic-firmware-updates) describes what the S2 does during an update.

If the LED keeps blinking for more than a few minutes, move the S2 closer to a window. Check that your country is in the [S2 coverage list](/pages/s2-module#lte--gnss-connectivity).

---

## Step 4: Ask your AI app to set up the S2

1. Ask your AI app, with your own IMEI:

    > Log me in to Superstack with GitHub, create a fleet called "My first fleet", pair my S2 with IMEI 350457790012345, and make it print hello world.

1. Log in when your AI app asks. A page titled **Log in to Superstack** opens. Choose **Log in with GitHub** or **Log in with GitLab**, and approve the login.
1. When your AI app asks, press the pairing button on the S2 once, within 60 seconds. The network status LED blinks fast, then turns off once the S2 is paired. From then on, it flashes briefly whenever the S2 sends or receives data. If the S2 is new, pairing gave your fleet its [starter credit](/pages/superstack/credit).

Your AI app does the rest. It uploads the code, which reaches the S2 within seconds, then reads the S2's log to check that it printed `hello world`.

Your AI app cannot log in or press the pairing button for you. It asks you to confirm in the chat before it does anything that cannot be undone, such as unpairing a device or deleting a fleet.

You can now unplug the S2, power it from a battery, and ask your AI app to change its code from anywhere with cellular coverage.

### What your AI app does

For the request above, your AI app calls these Superstack tools in order. Superstack answers each one with the line shown:

| Tool | What it does | Superstack answers |
| --- | --- | --- |
| `log_in` | Logs you in | `You are logged in to Superstack as you@example.com.` |
| `create_fleet` | Creates the fleet | `Created the fleet My first fleet with id 12.` |
| `pair_device` | Pairs the S2 once you press its pairing button | `Paired device 350457790012345 with fleet 12.` |
| `upload_code` | Uploads a `main.lua` that holds `print("hello world")` | `Uploaded the code to device 350457790012345. It usually picks up the code within seconds.` |
| `read_log` | Reads the fleet's log | The log shows `Code started`, `hello world` and `Code ended` |

Your AI app also calls `list_docs` and `read_docs` to read these docs before it writes code. If pairing fails, your AI app shows one of the messages in the table under [CLI step 4](#cli-step-4-pair-the-s2-with-your-fleet), without the `superstack:` prefix.

---

## Set up with the CLI

These steps set up the S2 with the `superstack` CLI alone, with no AI app. Find the IMEI and power on the S2 as in [step 2](#step-2-find-the-imei) and [step 3](#step-3-power-on-the-s2).

### CLI step 1: Install the Superstack CLI

You set up and program the S2 with `superstack`, a command line tool. Open a terminal and install it.

On macOS:

```sh
brew install --cask siliconwitchery/tap/superstack
```

On Windows, with [Scoop](https://scoop.sh) and Git installed:

```sh
scoop bucket add siliconwitchery https://github.com/siliconwitchery/scoop-bucket
scoop install superstack
```

On Linux, follow the [CLI install instructions](https://github.com/siliconwitchery/superstack-cli#install).

Check that it installed:

```sh
superstack version
```

The CLI prints its version number.

### CLI step 2: Log in

1. Run:

    ```sh
    superstack login github
    ```

    Use `gitlab` instead of `github` to log in with GitLab.

1. The CLI prints a one-time code:

    ```
    Copy your one-time code: WDJB-MJHT
    Then enter it at https://github.com/login/device
    Press enter to open the browser.
    ```

1. Press Enter. Your browser opens the login page.
1. Enter the code in the browser, and approve the login.
1. Return to the terminal. The CLI prints `Logged in as` and your email address.

### CLI step 3: Create a fleet

A fleet is a group of devices with its own members, fleet keys and credit. Your S2 must belong to a fleet before it can run code.

```sh
superstack fleet create "My first fleet"
```

The CLI prints the fleet's id:

```
Created fleet "My first fleet" with id 12.
```

Write down the id. The next steps call it `<fleet_id>`, and call the IMEI from [step 2](#step-2-find-the-imei) `<imei>`.

### CLI step 4: Pair the S2 with your fleet

Pairing puts your S2 in your fleet. You press the pairing button on the S2, so only someone holding the S2 can pair it.

1. Check that the network status LED is on and not blinking, as in [step 3](#step-3-power-on-the-s2).
1. Run this command, with your IMEI and fleet id. The last word names the device. This guide calls it `bench`.

    ```sh
    superstack device pair <imei> <fleet_id> bench
    ```

1. The CLI prints:

    ```
    Press the pairing button on device "bench".
    ```

1. Press the pairing button on the S2 once, within 60 seconds. The network status LED blinks fast, then stays on while the S2 confirms the pairing.
1. Wait for the CLI to print:

    ```
    Paired device "bench" with fleet 12.
    ```

The network status LED now turns off, and flashes briefly whenever the S2 sends or receives data. If the S2 is new, pairing gave your fleet its [starter credit](/pages/superstack/credit).

Press the pairing button only after the CLI asks you to. A press before that makes the LED blink fast for a moment, but doesn't pair the S2.

The CLI asks you to press the button before it checks the IMEI and the fleet, so a failure can follow the request. If pairing fails, the CLI prints why:

| The CLI prints | Meaning | What to do |
|----------------|---------|------------|
| `superstack: pairing timed out, start pairing again and press the pairing button within 60 seconds` | The S2 didn't report a button press within 60 seconds | Check that the LED is on and not strobing, then run the command again and press the button sooner |
| `superstack: no such device` | No S2 has that IMEI | Check the IMEI on the label |
| `superstack: no such fleet` | The fleet id is wrong, or you are not its owner or a member | Check the id with `superstack fleet list` |
| `superstack: the device is already paired` | The S2 belongs to a fleet. A second-hand S2 may still belong to its last owner's fleet | Ask the person who paired it to run `superstack device unpair <imei>` |
| `superstack: the device is not ready to pair yet` | The S2 hasn't finished unpairing from its last fleet | Keep it powered, wait a minute, then run the command again |
| `superstack: someone is already pairing that device` | Another `superstack device pair` is waiting for the same S2 | Wait 60 seconds for it to time out, then run the command again |
| `superstack: the device can no longer be paired, start pairing again` | The S2 or the fleet changed while the command waited | Run the command again |

### CLI step 5: Run hello world

1. Create a file named `main.lua` that contains one line:

    ```lua
    print("hello world")
    ```

1. In the same folder, run:

    ```sh
    superstack dev <imei> main.lua
    ```

    `superstack dev` uploads `main.lua` to the S2, then prints the S2's log as it arrives. It first prints:

    ```
    Uploaded 1 file to device 350457790012345. It arrives, usually within seconds.
    ```

1. After a short wait, the log shows:

    ```
    2026-10-27T14:02:11+01:00 350457790012345 state [bench] Code started
    2026-10-27T14:02:11+01:00 350457790012345 print [bench] hello world
    2026-10-27T14:02:11+01:00 350457790012345 state [bench] Code ended
    ```

Your S2 is set up. The code ends after its one line, so the log shows `Code ended`. While `superstack dev` runs, it uploads `main.lua` again every time you save it, and the S2 runs the new code. Press Ctrl-C to stop `superstack dev`. Code that keeps running, such as a loop, carries on after you stop it.

You can now unplug the S2, power it from a battery, and update its code from anywhere with cellular coverage.

---

## Post a temperature to your server

The S2 can make HTTP requests from Lua. Superstack makes each request on the S2's behalf and returns the response to Lua. This example reads an MCP9808 temperature sensor every minute and posts the reading to your server as JSON.

From an AI app, connect the sensor as in the first step below, then ask:

> Read the MCP9808 on PORTA every minute, and post the temperature to https://example.com/temperature as JSON.

With the CLI:

1. Connect an [Adafruit MCP9808 breakout](https://www.digikey.com/en/products/detail/adafruit-industries-llc/5027/14291401) to **PORTA** with a Stemma QT or Qwiic cable.

1. Replace `main.lua` with this code, and set `SERVER_URL` to an endpoint on your server:

    ```lua
    local SERVER_URL = "https://example.com/temperature"
    local MCP9808_ADDRESS = 0x18

    -- Power the sensor at 3.3V, then let the supply settle
    device.power.set_vout(3.3)
    device.sleep(0.1)

    while true do
        local result = device.i2c.write_read(MCP9808_ADDRESS, "\x05", 2) -- ambient temperature register

        if result.success then
            local value = string.unpack(">I2", result.data)
            local temperature = (value & 0x0FFF) / 16

            if value & 0x1000 ~= 0 then -- sign bit
                temperature = temperature - 256
            end

            local response, err = network.post(SERVER_URL, json.encode({ temperature = temperature }), {
                headers = { ["Content-Type"] = "application/json" }
            })

            if err then
                print("Post failed: " .. err)
            else
                print(string.format("Posted %.2f C, server answered %d", temperature, response.status))
            end
        else
            print("No answer from the MCP9808. Check that it is on PORTA")
        end

        device.sleep(60)
    end
    ```

1. Upload it:

    ```sh
    superstack dev <imei> main.lua
    ```

Your server receives a `POST` with a body such as `{"temperature":21.5}`. The server must have a public address, because Superstack does not connect to `localhost` or a private network.

`network.post` waits for the response and returns it as `response.status` and `response.content`. The [API reference](/pages/superstack/api#receive-requests-from-a-device) lists what your server must do to answer. When no response arrives, `err` says why, such as `timeout` or `no credit`. Each request and its response [spend credit](/pages/superstack/credit#what-spends-credit).

---

## Turn on a motor from your project

Your own project can send a message to an S2 with an HTTP `POST` to Superstack. This example turns a motor on and off when the S2 receives the message `on` or `off`.

From an AI app, connect the motor as in the first step below, then ask:

> Turn the motor on pin B0 on when my S2 receives "on", and off when it receives "off". Then create a fleet key called motor for my project.

Your AI app shows the fleet key once. Send the message from your project as in the last step below. Your AI app does not send messages to the S2 itself.

With the CLI:

1. Connect a motor driver board, or a logic-level MOSFET, to **PORTB**. Connect its input to pin **B0**, which is PORTB pin 3, and its ground to PORTB pin 1. Power the motor from its own supply. An S2 IO pin cannot power a motor directly.

1. Replace `main.lua` with this code:

    ```lua
    device.digital.set_output("B0", false)

    network.assign_message_event(function(message)
        if message == "on" then
            device.digital.set_output("B0", true)
        elseif message == "off" then
            device.digital.set_output("B0", false)
        end

        print("Motor " .. message)
    end)

    -- Messages arrive only while the code runs, so keep it running
    while true do
        device.sleep(1)
    end
    ```

1. Upload it:

    ```sh
    superstack dev <imei> main.lua
    ```

1. In another terminal, create a fleet key for your project:

    ```sh
    superstack key create <fleet_id> motor
    ```

    The CLI prints the fleet key once. Store it where your project can read it, because anyone who holds it can send messages to the fleet and read the messages its devices send.

1. Send `on` to the S2:

    ```sh
    curl -X POST "https://supernext.siliconwitchery.com/fleets/<fleet_id>/messages?imei=<imei>" \
        -H "Authorization: Bearer <fleet_key>" \
        --data-binary "on"
    ```

    Superstack answers `202 Accepted` and holds the message until the S2 collects it. The S2 turns on the motor and logs `Motor on`. Send `off` to stop the motor.

Leave out `imei` to send the message to every device in the fleet. A message can be any text or binary, such as JSON. [Send a message](/pages/superstack/api#send-a-message) lists its size limit and how long Superstack keeps it. For live data in both directions, such as a dashboard, [use a WebSocket](/pages/superstack/api#send-and-receive-over-a-websocket).

---

## Next steps

- Ask your AI app anything about the S2 and Superstack. It reads these docs through the connector.
- Read the [Lua reference](/pages/superstack/lua) for every function the S2 can run.
- Read the [CLI reference](/pages/superstack/cli) to manage fleets, members and fleet keys.
- Read how [credit](/pages/superstack/credit) pays for data, and how to top up.
- Browse the [examples](/pages/superstack/examples) for sensors, displays and complete projects, each with its wiring.
- Read the [S2 Module datasheet](/pages/s2-module) for the pinout, power and network coverage.
