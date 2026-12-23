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

The price covers the network overhead around your data, except on a [stream](#what-a-stream-costs). Superstack counts only your data and a few bytes that label it, such as the field names around each log, so you can estimate the cost from the size of your own data:

```
cost per day = bytes per day / 1,000,000 × €1
```

Code that sends 200 bytes a minute sends 288,000 bytes a day, which costs about €0.29 a day.

---

## What spends credit

These spend credit, in both directions:

- **Code uploads.** An upload sends each device the whole bundle, which is every code file, not only the ones that changed. Each save during `superstack dev` therefore spends the bundle's size. A fleet upload sends the bundle to every device in the fleet. An upload of identical files sends nothing.
- **Logs.** The output of `print()`, and the logs that say code started, ended, stopped or crashed.
- **Messages to a device**, from your application or from another device's Lua. A message between devices spends credit when it leaves the sender, and again as it reaches each device.
- **Web requests from Lua.** A request counts its URL, headers and body, and the response counts its status and body, or its error.
- **Streams.** An open stream spends credit even when nothing is sent, and each message counts 69 bytes more than its size. See [what a stream costs](#what-a-stream-costs).

Data that the network resends on its own spends nothing, and a device that is offline spends nothing. An upload or a message that fails partway, such as over a weak connection, spends credit for the part that arrived, and each retry spends again.

These are free:

- Check-ins between the S2 and Superstack.
- Pairing and unpairing.
- Starting, stopping and restarting code.
- Firmware updates.

---

## What a stream costs

A [stream](/pages/superstack/api#stream-to-and-from-a-device) can send many small messages a second, so its network overhead can be larger than the data itself. Superstack therefore counts that overhead:

- **While the stream is open**, about 145 bytes every 10 seconds keep it open, whether or not anything is sent. That is about €0.05 an hour, or €1.25 a day, for each device.
- **Each message**, in either direction, counts its size plus 69 bytes.

```
cost per hour = €0.05 + messages per hour × (bytes per message + 69) / 1,000,000 × €1
```

Sending without a pause adds up quickly. These are the costs of the messages from one device, on top of the €0.05 an hour:

| What the device sends | An hour | A day without a break |
| --- | --- | --- |
| Nothing | €0 | €0 |
| 100 bytes every 10 seconds | €0.06 | €1.46 |
| 100 bytes every second | €0.61 | €14.60 |
| 100 bytes, 10 times a second | €6.08 | €146 |
| The same readings, 10 in each 1000-byte message | €3.85 | €92 |
| Speech in ADPCM at 6.3 KB a second, in 1024-byte messages | €24 | €578 |
| Uncompressed speech at 25 KB a second, in 1000-byte messages | €96 | €2,309 |
| As much as the radio carries, 32 KB a second | €118 | €2,831 |

The €10 of starter credit lasts about 8 days on a stream that sends nothing, about 25 minutes on speech in ADPCM, and about 6 minutes on uncompressed speech.

To spend less:

- Open the stream only while someone uses it. A page in a forgotten browser tab, or a server that never disconnects, spends credit day and night. The [example page](/pages/superstack/api#example-a-live-web-page) closes the stream while its tab is hidden.
- Send only as often as someone can use the data. A number on a dashboard rarely needs more than one update a second.
- Put several readings in one message.
- Send only when a value changes, or while a button is pressed.
- Record audio in [ADPCM](/pages/superstack/lua#assign-an-event-handler-for-microphone-audio), which takes a quarter of the data. A separate chip can compress it further.
- Use [`network.post()`](/pages/superstack/lua#send-a-post-put-or-patch-request-to-a-web-service) for readings that nobody watches live. It spends nothing between requests.

Several applications can watch the same device for the cost of one, because Superstack makes the copies. A message to the device that is lost on the way still spends credit.

---

## When a fleet runs out of credit

A fleet has no credit when its balance is zero or less. Its code keeps running, but no data that spends credit leaves the S2 or Superstack:

- Superstack refuses uploads to the fleet. `superstack upload` says that the fleet has no credit.
- Superstack refuses messages to the fleet with `402 Payment Required`.
- Superstack closes the fleet's streams with the code `4402`, and refuses new ones.
- The S2 discards its logs instead of sending them.
- A web request from Lua, or a message to another device, returns the error `no credit` straight away.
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
