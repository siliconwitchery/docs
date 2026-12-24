---
title: Credit
parent: "S2 & Superstack"
description: How Superstack credit pays for S2 Module data. Prices, what spends credit, what stops when a fleet runs out, and how to check and top up a balance.
image: /assets/images/superstack-annotated-masthead.png
nav_order: 5
---

# Credit
{: .no_toc }

---

Every S2 Module has a SIM and a data plan built in. You pay for the data that your code and your application send, with credit that you add to a fleet in advance. Connecting, check-ins, firmware updates and resends are on us. There is no subscription or contract.

---

## Contents
{: .no_toc}

1. TOC
{:toc}

---

## Prices

| Item | Price |
|------|-------|
| Starter credit | €10, included with every new S2 |
| Data | €1 per MB, where 1 MB is 1,000,000 bytes |
| Top-up | From €1 to €1,000 at a time, before tax |

Superstack counts your data at its full size on the cellular network: every packet that carries it and every packet that confirms it, with their network headers. A message therefore costs more than its content alone.

To estimate what a project will cost from how much data it sends and how often, use the [cost calculator](https://www.siliconwitchery.com/pricing#calculator).

---

## What spends credit

These spend credit, in both directions:

- **Code uploads.** An upload sends each device the whole bundle, which is every code file, not only the ones that changed. Each save during `superstack dev` therefore spends credit for the whole bundle. A fleet upload sends the bundle to every device in the fleet. An upload of identical files sends nothing.
- **Logs.** The output of `print()`, and the logs that say code started, ended, stopped or crashed.
- **Messages to a device**, from your application or from another device's Lua. A message between devices spends credit when it leaves the sender, and again as it reaches each device.
- **Messages to your application** from Lua.
- **Web requests from Lua.** A request counts its URL, headers and body, and the response counts its status and body, or its error.

A device that is offline spends nothing. An upload or a message that fails partway, such as over a weak connection, spends credit for the part that arrived, and trying it again from the start spends again.

These are free:

- Connecting the S2 to Superstack.
- Check-ins between the S2 and Superstack, and waking an idle S2 for one.
- Packets sent again because the network lost them.
- Pairing and unpairing.
- Starting, stopping and restarting code.
- Firmware updates.
- A WebSocket that waits for messages.

---

## What messages cost

Devices and applications can exchange many messages a second, so the cost adds up. These spend credit:

- Messages from Lua to your application, with [`network.send_message(content)`](/pages/superstack/lua#send-a-message-to-your-application).
- Messages from your application to a device, with a [`POST`](/pages/superstack/api#send-a-message) or [over a WebSocket](/pages/superstack/api#send-and-receive-over-a-websocket).
- Messages from Lua to [other devices](/pages/superstack/lua#send-a-message-to-other-devices), once as they leave the sender and once as they reach each device.

The IMEIs in front of a message on the WebSocket count nothing.

Every message, web request and log also carries network headers and a confirmation, however short it is. Many small messages therefore cost much more than one message with the same content. A message after a pause costs the same as one sent while the device is in use, because connecting is free.

To spend less:

- Combine readings, which saves the most. Keep them in a Lua table, and send them together in one message or web request of up to 4096 bytes.
- Send only while someone uses the data. The [telemetry dashboard](/pages/superstack/examples/telemetry-dashboard) stops its devices when the page closes, and [voice notes](/pages/superstack/examples/voice-notes) sends only while a button is held.
- Stop when `network.send_message()` returns `"no application"`. A message that finds no application spends credit too.
- Send only as often as someone can use the data. A number on a dashboard rarely needs more than one update a second.
- Record speech in [ADPCM](/pages/superstack/lua#assign-an-event-handler-for-microphone-audio), which takes a quarter of the data.

Several applications can receive the same message for the cost of one, because Superstack makes the copies. A message to several devices spends credit for each device it reaches.

---

## When a fleet runs out of credit

A fleet has no credit when its balance is zero or less. Its code keeps running, but no data that spends credit leaves the S2 or Superstack:

- Superstack refuses uploads to the fleet. `superstack upload` says that the fleet has no credit.
- Superstack refuses messages to the fleet with `402 Payment Required`, and closes the fleet's WebSockets with the code `4402`.
- The S2 discards its logs instead of sending them.
- A web request from Lua, or a message to your application or another device, returns the error `no credit`.
- Superstack holds the messages already queued for the fleet, and delivers them after a top-up unless they expire first.
- `superstack device list` shows `no credit` for a device whose code is waiting to be sent.

You can still pair and unpair the S2, and start, stop and restart its code. The S2 still installs firmware updates.

Data already on its way when the credit runs out is still charged, whether Superstack delivers it or refuses it, so the balance can go below zero. The next top-up pays that first.

---

## Check the balance

```sh
superstack account balance
```

The CLI lists each fleet you can reach with its balance:

```
ID  NAME            BALANCE
12  My first fleet  €9.71
```

Add a fleet id to show one fleet. The owner and every member of a fleet can see its balance and top it up.

---

## Top up a fleet

1. Run:

    ```sh
    superstack account topup <fleet_id>
    ```

1. The CLI prints the address of the payment page:

    ```
    Open this page to choose an amount and pay:

      https://checkout.stripe.com/c/pay/...

    The credit appears on the balance once the top-up completes.
    Press enter to open the browser.
    ```

1. Press Enter. Your browser opens the payment page. You can also open the address in any browser, such as on your phone.
1. Choose an amount, and pay.

The credit shows in `superstack account balance` once the payment completes. Superstack tells each S2 in the fleet straight away, and it starts sending data again. An S2 in [low power mode](/pages/superstack/lua#set-low-power-mode) waits for its next check-in.

---

## Credit belongs to a fleet

Credit belongs to a fleet, never to a device:

- A new S2 gives its starter credit to the first fleet it is paired with, and that fleet keeps it.
- Unpairing an S2, or giving it to someone else, moves no credit.
- A second-hand S2 brings no starter credit. Top up its new fleet before you upload code to it.
- Transferring a fleet to a new owner moves its credit with it.
- Deleting a fleet forfeits its remaining credit.

Swedish bookkeeping law requires Silicon Witchery to keep each fleet's record of top-ups and spending, so the record stays after you delete the fleet or your account. It names the fleet, not you.
