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

Every S2 Module has a SIM and a data plan built in. You pay for the data that your code and your application send, with credit that you add to a fleet in advance. There is no subscription or contract.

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

You can estimate what a project will cost from how much data it sends and how often:

```
cost per day = bytes per day / 1,000,000 × €1
```

What counts depends on how the data travels:

- **Messages** count their content plus the network overhead of sending it, so many small messages cost more than a few large ones. A 100-byte message between a device and your application counts 238 bytes. Sent once a minute, it costs about €0.34 a day. [What messages cost](#what-messages-cost) explains the overhead.
- **Code uploads, logs and web requests** count only their content and a few bytes that label it, such as the field names around each log. The price covers their network overhead. A web request that counts 200 bytes with its response, sent once a minute, costs about €0.29 a day.

---

## What spends credit

These spend credit, in both directions:

- **Code uploads.** An upload sends each device the whole bundle, which is every code file, not only the ones that changed. Each save during `superstack dev` therefore spends the bundle's size. A fleet upload sends the bundle to every device in the fleet. An upload of identical files sends nothing.
- **Logs.** The output of `print()`, and the logs that say code started, ended, stopped or crashed.
- **Messages to a device**, from your application or from another device's Lua. A message between devices spends credit when it leaves the sender, and again as it reaches each device.
- **Messages to your application** from Lua.
- **Web requests from Lua.** A request counts its URL, headers and body, and the response counts its status and body, or its error.

Data that the network resends on its own spends nothing, and a device that is offline spends nothing. An upload or a message that fails partway, such as over a weak connection, spends credit for the part that arrived, and each retry spends again.

These are free:

- Check-ins between the S2 and Superstack.
- Pairing and unpairing.
- Starting, stopping and restarting code.
- Firmware updates.
- A WebSocket that waits for messages.

---

## What messages cost

Devices and applications can exchange many small messages a second, so the network overhead can be larger than the data itself. Superstack therefore counts that overhead for every message:

- Messages from Lua to your application, with [`network.send_message(content)`](/pages/superstack/lua#send-a-message-to-your-application).
- Messages from your application to a device, with a [`POST`](/pages/superstack/api#send-a-message) or [over a WebSocket](/pages/superstack/api#send-and-receive-over-a-websocket).
- Messages from Lua to [other devices](/pages/superstack/lua#send-a-message-to-other-devices), once as they leave the sender and once as they reach each device.

Each message travels in packets of up to 1024 bytes, and each packet counts 138 bytes more than its content: 69 for the packet and 69 for its confirmation. The IMEIs in front of a message on the WebSocket count nothing.

```
cost per hour = messages per hour × (bytes per message + 138 × packets per message) / 1,000,000 × €1
```

A 2-byte command, such as `on`, counts 140 bytes, so 1,000 of them from your application to one device cost €0.14. Sent from another device, they cost €0.28.

These are the costs of sending without a pause:

| What the device sends | An hour | A day without a break |
| --- | --- | --- |
| Nothing | €0 | €0 |
| 100 bytes every 10 seconds | €0.09 | €2.06 |
| 100 bytes every second | €0.86 | €20.56 |
| 100 bytes, 10 times a second | €8.57 | €206 |
| The same readings, 10 in each 1000-byte message | €4.10 | €98 |
| Speech in ADPCM, in 1024-byte messages | €26 | €615 |

The €10 of starter credit lasts about 23 minutes on speech in ADPCM.

To spend less:

- Send only while someone uses the data. The [telemetry dashboard](/pages/superstack/examples/telemetry-dashboard) stops its devices when the page closes, and [voice notes](/pages/superstack/examples/voice-notes) sends only while a button is held.
- Stop when `network.send_message()` returns `"no application"`. A message that finds no application spends credit too.
- Send only as often as someone can use the data. A number on a dashboard rarely needs more than one update a second.
- Put several readings in one message.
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
