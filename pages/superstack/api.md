---
title: Superstack API
parent: "S2 & Superstack"
description: API reference for sending messages to S2 Modules, streaming live data to and from them, and answering their requests, through Superstack.
image: /assets/images/superstack-annotated-masthead.png
nav_order: 4
---

# Superstack API reference
{: .no_toc }

---

Your application sends data to S2 Modules with an HTTP `POST` to Superstack. Each request carries one message, such as a command, a setting or a JSON document. Superstack holds the message until each device collects it, and the Lua on the device receives it through [`network.assign_message_event`](/pages/superstack/lua#assign-an-event-handler-for-messages).

Lua on the device sends data to your application with an HTTP request, which Superstack makes on the device's behalf. [Receive requests from a device](#receive-requests-from-a-device) describes what your application receives and how it must answer.

For live data, such as a dashboard, a remote control or speech, your application opens a stream to a device over a WebSocket. Data then flows in both directions with no queue. [Stream to and from a device](#stream-to-and-from-a-device) describes it.

Devices in a fleet can also message each other from Lua, with [`network.send_message`](/pages/superstack/lua#send-a-message-to-other-devices). Those messages wait in the same queue and arrive in the same handler as yours.

To manage fleets, devices and code, use the [Superstack CLI](/pages/superstack/cli).

---

## Contents
{: .no_toc}

1. TOC
{:toc}

---

## Create a fleet key

A fleet key lets your application send messages to the devices in one fleet, and open streams to them. The owner and any member of the fleet can create one.

1. Find the id of your fleet:

    ```sh
    superstack fleet list
    ```

1. Create a fleet key, with a label that names the application that will use it:

    ```sh
    superstack key create <fleet_id> greenhouse-controller
    ```

    The CLI prints the fleet key once. Store it where your application can read it, because anyone who holds it can send messages to every device in the fleet, and stream from them.

A fleet key starts with `ssf_` and reaches only its own fleet. It works until you revoke it or delete the fleet, even after the member who created it leaves the fleet. The owner and any member can revoke one: find its id with `superstack key list`, then run `superstack key revoke <key_id>`.

A fleet can have at most 100 fleet keys, and a label is at most 100 characters.

---

## Send a message

```
POST https://supernext.siliconwitchery.com/fleets/{fleet_id}/messages
```

{: .note-title }
> Authentication
> - Send the fleet key in the `Authorization` header as `Bearer <fleet_key>`
> - The fleet key must belong to the fleet in the path

{: .note-title }
> Query parameters
> - `imei` - optional - The 15-digit IMEI of a device paired with the fleet. Repeat it to send the message to several devices. Leave it out to send the message to every device paired with the fleet, except any that already have 100 messages queued
> - `expires_in` - optional - How many seconds Superstack keeps the message for a device that has not collected it. From `30` to `1209600` (14 days). Defaults to `3600` (1 hour)

{: .note-title }
> Request body
>
> The message, at most 4096 bytes. It can be text or binary, such as JSON or a packed struct. Lua receives exactly these bytes as a string. Superstack ignores `Content-Type`.

{: .note-title }
> Response (202 Accepted)
>
> The body is empty. Superstack has queued the message for every device the request names, but no device has received it yet. A request without `imei` also gets `202 Accepted` when it skips a device with 100 messages queued, or when the fleet has credit but no paired devices.

Send settings to one device:

```sh
curl -X POST "https://supernext.siliconwitchery.com/fleets/<fleet_id>/messages?imei=<imei>" \
    -H "Authorization: Bearer <fleet_key>" \
    --data-binary '{"interval":60,"led":true}'
```

Send the same settings to two devices, and keep them for a day:

```sh
curl -X POST "https://supernext.siliconwitchery.com/fleets/<fleet_id>/messages?imei=<imei>&imei=<imei>&expires_in=86400" \
    -H "Authorization: Bearer <fleet_key>" \
    --data-binary '{"interval":60,"led":true}'
```

Send a settings file to every device in the fleet:

```sh
curl -X POST "https://supernext.siliconwitchery.com/fleets/<fleet_id>/messages" \
    -H "Authorization: Bearer <fleet_key>" \
    --data-binary @settings.json
```

A web page on any site can send this request with `fetch`, and read the answer.

Use `--data-binary` rather than `--data`, because `--data` removes the newlines from a file.

---

## How a message reaches a device

When Superstack accepts a request, it queues one copy of the message for each device the request names. A device paired with the fleet later does not receive it.

Superstack then asks each device to collect its messages straight away. A device in [low power mode](/pages/superstack/lua#set-low-power-mode) collects them at its next check-in.

Each device receives its messages in the order Superstack queued them. Superstack removes a message from the queue when the device confirms that it received it. A message the device does not confirm stays queued, and Superstack tries again at the next check-in.

The device confirms a message even when nothing receives it in Lua:

- If the code is stopped, the device discards the message.
- If the code has not assigned a handler with `network.assign_message_event`, the device discards the message.
- If the code ends, stops or restarts before its handler runs, the device discards the message.

If the device's confirmation is lost on the network, Superstack sends the message again, so Lua can receive the same message twice. Write a message that has the same effect when it arrives twice, such as `{"led":true}` rather than `toggle`.

The device has room for one 4096-byte message, or several shorter ones, that Lua has not handled yet. Each message takes 17 bytes more than its length. The device runs one handler at a time, so messages wait on the device while a handler, such as one that makes a web request, is still running. When a message does not fit, the device refuses it. That message and every later one wait in Superstack for a later check-in.

While the fleet has no [credit](/pages/superstack/credit), Superstack delivers no messages. Messages already queued wait until a top-up or until they expire.

Superstack discards a message without delivering it in these cases:

- The device has not confirmed it before `expires_in` runs out.
- The device has refused it, or stopped answering partway through it, three times.
- The device is unpaired from the fleet. Its queued messages are discarded, so a device paired with another fleet never receives them.

---

## Receive a message in Lua

Assign a handler before the messages arrive, and keep the code running, because the device discards messages while the code is stopped:

```lua
network.assign_message_event(function(content)
    local settings = json.decode(content)
    device.digital.set_output("B1", settings.led)
    print("Interval is now " .. settings.interval)
end)

while true do
    device.sleep(1)
end
```

The [Lua reference](/pages/superstack/lua#assign-an-event-handler-for-messages) describes `network.assign_message_event` and `network.unassign_message_event`.

---

## Message errors

Superstack refuses the whole request when any part of it fails, and queues nothing. The response body is a plain-text sentence that says what went wrong. Superstack checks the fleet key first, so a request without a valid fleet key gets `401 Unauthorized` whatever else is wrong. The exception is an address that has sent 20 invalid fleet keys. Superstack then refuses its requests with `429 Too Many Requests` before checking the key, and allows one more every 10 seconds.

| Status | Response body | Cause |
| --- | --- | --- |
| `400 Bad Request` | `enter the 15-digit IMEI of each device` | An `imei` is not 15 digits |
| `400 Bad Request` | `device <imei> is not paired with this fleet` | An `imei` names a device that is not paired with the fleet |
| `400 Bad Request` | `expires_in is a whole number of seconds from 30 to 1209600 (14 days)` | `expires_in` is out of range or not a whole number |
| `400 Bad Request` | `the server could not read the message` | The request body could not be read |
| `401 Unauthorized` | `send a fleet key with the request` | The request has no fleet key |
| `401 Unauthorized` | `the fleet key is not valid, create a new one` | The fleet key has been revoked, its fleet has been deleted, or it was never valid |
| `402 Payment Required` | `the fleet has no credit, top it up to send messages` | The fleet has no [credit](/pages/superstack/credit). Top it up, then send the message again |
| `403 Forbidden` | `the fleet key belongs to another fleet` | The fleet key is for another fleet than the one in the path |
| `404 Not Found` | `no such fleet` | The fleet id in the path is not a whole number above 0 |
| `413 Content Too Large` | `the message can be at most 4096 bytes` | The message is longer than 4096 bytes |
| `429 Too Many Requests` | `device <imei> already has 100 queued messages, try again after it receives some` | A device the request names already has 100 messages queued |
| `429 Too Many Requests` | `too many requests, try again in <seconds>s` | The fleet sent more than 100 requests at once, or more than 20 a second, across all of its fleet keys. Wait the number of seconds in the `Retry-After` header, then send again. Only this refusal has a `Retry-After` header |
| `503 Service Unavailable` | `the server could not check the fleet key` or `the server could not queue the message` | Superstack could not reach its database. Try again |

---

## Stream to and from a device

A stream carries live data between your application and one device, in both directions. Your application opens it over a WebSocket, so a web page needs no server of its own. Choose between a stream and the other ways to move data:

| | Stream | Message or web request |
| --- | --- | --- |
| **Suits** | Live dashboards, remote controls, telemetry and speech | Commands, settings, and readings you keep |
| **Speed** | About a tenth of a second each way once open | A few seconds |
| **Can data be lost?** | Yes. Nothing is stored or sent again | A message is stored until the device confirms it. A web request reports an error |
| **Longest message** | 1024 bytes | 4096 bytes |
| **Spends credit** | For as long as it is open, and for each message | For each message or request |

{: .warning }
> **An open stream spends credit until it closes, even when nothing is sent.** That costs about €0.05 an hour, or €1.25 a day, for each device. Data costs more: a 100-byte reading sent 10 times a second costs about €6.08 an hour, or €146 a day. A page left open in a forgotten browser tab keeps spending. Close the stream when nobody is watching, as the [example page](#example-a-live-web-page) does, and read [what a stream costs](/pages/superstack/credit#what-a-stream-costs) before you choose how often to send.

### Open a stream

```
wss://supernext.siliconwitchery.com/fleets/{fleet_id}/devices/{imei}/stream
```

{: .note-title }
> Query parameters
> - `format` - optional - How your application receives the device's messages. `text` gives WebSocket text messages, with each byte that is not valid UTF-8 replaced by `�`. `binary` gives binary messages with the exact bytes, such as for audio. Defaults to `text`

{: .note-title }
> First message
>
> Send the fleet key, by itself, as the first message, within 10 seconds of connecting. The fleet key must belong to the fleet in the path, and the device must be paired with that fleet.

After the fleet key, every message in either direction is exactly the bytes that the other side sent. Your application can send text or binary messages, and Lua receives both as a string.

Superstack then wakes the device. The first message usually arrives 1 to 5 seconds later, or within a second if the device closed a stream in the last 10 seconds. A device in [low power mode](/pages/superstack/lua#set-low-power-mode) can take up to 15 minutes. The stream works only while the code on the device is running and uses the [stream functions](/pages/superstack/lua#check-if-a-stream-is-open).

Superstack does not say when the device has joined. A message your application sends before then is lost, so wait until the device has sent its first message.

### Example: a live web page

This page shows a voltage from the device and switches an LED. Save it as a file and open it in a browser. It needs no server. It asks for the fleet key once, and the browser remembers it.

```html
<!DOCTYPE html>
<meta charset="utf-8">
<title>Live voltage</title>

<p>D0 is at <output id="volts">?</output> V</p>
<button id="on">LED on</button>
<button id="off">LED off</button>
<p id="state"></p>

<script>
    const address = "wss://supernext.siliconwitchery.com/fleets/<fleet_id>/devices/<imei>/stream"
    const state = document.getElementById("state")
    let stream

    function connect() {
        stream?.close()
        localStorage.fleetKey ||= prompt("Fleet key") || ""
        state.textContent = "Waiting for the device"

        const opened = new WebSocket(address)
        stream = opened
        opened.onopen = () => opened.send(localStorage.fleetKey)

        opened.onmessage = (event) => {
            state.textContent = "Live"
            document.getElementById("volts").textContent = JSON.parse(event.data).volts.toFixed(3)
        }

        opened.onclose = (event) => {
            if (opened !== stream) return
            state.textContent = event.reason || "Disconnected"
            if (event.code === 4401) localStorage.removeItem("fleetKey")

            // A code from 4400 needs a fix first, so only a lost connection opens again
            if (event.code < 4400) setTimeout(connectIfVisible, 2000)
        }
    }

    // An open stream spends credit, so it stays closed while nobody looks at the page
    function connectIfVisible() {
        if (!document.hidden) connect()
    }

    document.addEventListener("visibilitychange", () => {
        if (document.hidden) stream?.close()
        else connect()
    })

    document.getElementById("on").onclick = () => stream.send("on")
    document.getElementById("off").onclick = () => stream.send("off")
    connectIfVisible()
</script>
```

The code on the device sends a reading each second while someone is watching:

```lua
network.assign_stream_event(function(content)
    device.digital.set_output("B1", content == "on")
end)

while true do
    if network.stream_open() then
        network.send_stream(json.encode{ volts=device.analog.get_input("D0") })
    end

    device.sleep(1)
end
```

{: .warning }
> A fleet key reaches every device in the fleet, and anyone who can open the browser's storage can read it. Use a page like this for your own dashboard. Never put a fleet key in a page that other people can open.

### Example: a server

A server connects in the same way. This Python program uses the [`websockets`](https://pypi.org/project/websockets/) package, prints each message from the device for a minute, and then closes the stream:

```python
import asyncio, websockets

ADDRESS = "wss://supernext.siliconwitchery.com/fleets/<fleet_id>/devices/<imei>/stream"
FLEET_KEY = "<fleet_key>"

async def main():
    async with websockets.connect(ADDRESS) as stream:
        await stream.send(FLEET_KEY)

        try:
            async with asyncio.timeout(60):
                async for content in stream:
                    print(content)
        except TimeoutError:
            pass

asyncio.run(main())
```

The [voice journal](/pages/superstack/examples/voice-journal) is a complete project that streams speech from a microphone to a Python program.

### Stream limits

- **1024 bytes.** The longest message in either direction. Superstack closes the stream when your application sends a longer one.
- **From the device: about 32 KB a second** in good signal, and less in weak signal. `network.send_stream()` returns `busy` above that.
- **To the device: about 22 KB a second.** Superstack drops messages that your application sends faster, and does not charge for them. At 16 KB a second, about 3 in 100 messages were lost in a test with good signal.
- **32 applications.** The most that can connect to one device's stream at once. Each receives every message from the device. The device receives messages from all of them.
- **One device for each WebSocket.** Open one for each device you want to stream with.

These rates include the 69 bytes that the network adds to each message. An application that reads too slowly loses messages.

### When a stream closes

Superstack checks the stream every 10 seconds. It closes the stream when the fleet key is revoked, the fleet runs out of credit, the device is unpaired, or your application stops answering. A stream stays open while the device is out of reach, and data flows again when the device returns.

The WebSocket's close code and reason say why it closed. A code of 4400 or above is 4000 plus the HTTP status that means the same.

| Code | Reason | Cause |
| --- | --- | --- |
| `4400` | `enter the 15-digit IMEI of the device` | The IMEI in the path is not 15 digits |
| `4400` | `format is text or binary` | `format` has another value |
| `4401` | `send a fleet key as the first message` | No message arrived within 10 seconds of connecting |
| `4401` | `the fleet key is not valid, create a new one` | The first message was not a fleet key, or the fleet key has been revoked |
| `4402` | `the fleet has no credit, top it up to use a stream` | The fleet has no [credit](/pages/superstack/credit) |
| `4403` | `the fleet key belongs to another fleet` | The fleet key is for another fleet than the one in the path |
| `4404` | `the device is not paired with this fleet` | The device is not paired with the fleet in the path |
| `4429` | `the device already has 32 applications connected` | Close one of the others first |
| `4501` | `the device's firmware does not support streams yet, it updates itself` | Try again after the device has updated |
| `4503` | `the server could not check the fleet key` or `the server could not check the device` | Superstack could not reach its database. Try again |
| `1008` | `the application stopped answering` or `the application stopped reading` | The network failed, or your application froze |
| `1009` | `a message can be at most 1024 bytes` | Your application sent a longer message |
| `1006` | None | The connection was lost, or Superstack restarted. Connect again |

An address that opens more than 100 streams at once, or more than 10 a second, gets `429 Too Many Requests` instead of a WebSocket. A browser reports this as `1006`.

---

## Receive requests from a device

Lua on the device calls a function such as [`network.post()`](/pages/superstack/lua#send-a-post-put-or-patch-request-to-a-web-service), and Superstack makes the request to your application. Your application receives the method, URL, headers and body that the Lua code set.

Your application must meet these limits, or Lua receives an error in place of the response:

- **Public address.** Superstack connects only to public addresses, including after a redirect. It never connects to `localhost` or a private network. Lua receives `connection failed`.
- **8 seconds.** Superstack waits 8 seconds for the whole response, including any redirects. Lua receives `timeout`.
- **4096 bytes.** The response body is at most 4096 bytes. Lua receives `too large`.

Unless the Lua code sets them, Superstack adds `User-Agent: Go-http-client/2.0`, or `Go-http-client/1.1` for a web service that does not use HTTP/2, and `Accept-Encoding: gzip`. When Superstack adds `Accept-Encoding`, it unzips a gzip response before Lua receives it, and the 4096-byte limit applies to the unzipped body. Superstack sets the `Host` header from the URL, and ignores one that the Lua code sets.

Superstack follows up to 9 redirects. A request that needs more fails, and Lua receives `connection failed`. Lua receives the status code and body of the final response, but not its headers. A response with any status code, such as `404` or `500`, reaches Lua as a response, not as an error.

{: .note }
A `301`, `302` or `303` redirect turns the request into a `GET` without a body, and a redirect to a host other than the original or one of its subdomains drops the `Authorization` and `Cookie` headers. A `307` or `308` redirect keeps the method and body. To keep the method, body and headers, have Lua call the final URL.

A request that fails is not retried.
