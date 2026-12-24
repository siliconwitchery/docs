---
title: Superstack API
parent: "S2 & Superstack"
description: API reference for exchanging messages between your application and S2 Modules, over REST or a WebSocket, and for answering their requests, through Superstack.
image: /assets/images/superstack-annotated-masthead.png
nav_order: 4
---

# Superstack API reference
{: .no_toc }

---

Your application and your S2 Modules exchange messages through Superstack. A message is any text or bytes, such as a command, a setting, a JSON document or a block of audio. Choose how your application connects:

| | `POST` | WebSocket | Web request from Lua |
| --- | --- | --- | --- |
| **Direction** | To devices | To and from devices | From a device, with your answer back |
| **Suits** | A script or server that sends now and then | Dashboards, remote controls, telemetry and audio | A server that stores readings |
| **Your application needs** | Nothing | Nothing. A static web page works, and so does a computer behind a router | A public address |
| **When your application is away** | Not affected | Messages from devices are lost | Lua gets an error |

Lua receives a message from either of the first two through [`network.assign_message_event`](/pages/superstack/lua#assign-an-event-handler-for-messages). It sends one to your application with [`network.send_message`](/pages/superstack/lua#send-a-message-to-your-application).

Devices in a fleet can also message each other from Lua, with [`network.send_message`](/pages/superstack/lua#send-a-message-to-other-devices). Those messages wait in the same queue and arrive in the same handler as yours.

To manage fleets, devices and code, use the [Superstack CLI](/pages/superstack/cli).

---

## Contents
{: .no_toc}

1. TOC
{:toc}

---

## Create a fleet key

A fleet key lets your application exchange messages with the devices in one fleet. The owner and any member of the fleet can create one.

1. Find the id of your fleet:

    ```sh
    superstack fleet list
    ```

1. Create a fleet key, with a label that names the application that will use it:

    ```sh
    superstack key create <fleet_id> greenhouse-controller
    ```

    The CLI prints the fleet key once. Store it where your application can read it, because anyone who holds it can send messages to every device in the fleet, and read the messages they send.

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
> The body is empty. Superstack has accepted the message for every device the request names, but a device may not have received it yet. A request without `imei` also gets `202 Accepted` when it skips a device with 100 messages queued, or when the fleet has credit but no paired devices.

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

Use `--data-binary` rather than `--data`, because `--data` removes the newlines from a file.

---

## Send and receive over a WebSocket

```
wss://supernext.siliconwitchery.com/fleets/{fleet_id}/messages
```

One WebSocket reaches every device in the fleet, in both directions. Your application connects out to Superstack, so it needs no public address.

{: .note-title }
> Query parameters
> - `format` - optional - How your application receives messages. `text` gives WebSocket text messages, with each byte that is not valid UTF-8 replaced by `�`. `binary` gives binary messages with the exact bytes, such as for audio. Defaults to `text`

{: .note-title }
> First message
>
> Send the fleet key, by itself, within 10 seconds of connecting. A web page can't set a header on a WebSocket, so the key goes here. The fleet key must belong to the fleet in the path.

{: .note-title }
> Messages to devices
>
> Start with the devices the message is for, then a space, then the content:
> - `359404230000001 on` - One device, by its IMEI
> - `359404230000001,359404230000002 on` - Several devices, with commas and no spaces between them
> - `all on` - Every device paired with the fleet, except any that already have 100 messages queued
>
> The content is at most 4096 bytes. Lua receives only the content. Send a text or a binary WebSocket message, because Lua receives both as a string. Superstack keeps the message for 1 hour for a device that has not collected it. To choose another time, send it with a [`POST`](#send-a-message) and `expires_in`.

{: .note-title }
> Messages from devices
>
> Each one is the 15-digit IMEI of the device that sent it, then a space, then the content exactly as Lua sent it. The content always starts at index 16.

{: .note-title }
> Errors
>
> When Superstack can't send one of your messages, you receive `error`, a space, then the reason, such as `error device 359404230000001 is not paired with this fleet`. The WebSocket stays open, and your other messages are not affected. [Message errors](#message-errors) lists every reason, and those that close the WebSocket.

This page prints every message from the fleet, and sends one to all of it:

```html
<script>
    const socket = new WebSocket("wss://supernext.siliconwitchery.com/fleets/<fleet_id>/messages")

    socket.onopen = () => {
        socket.send("<fleet_key>")
        socket.send("all hello")
    }

    socket.onmessage = (event) => {
        if (event.data.startsWith("error ")) {
            console.log(event.data)
            return
        }

        const imei = event.data.slice(0, 15)
        const content = event.data.slice(16)
        console.log(imei, content)
    }

    socket.onclose = (event) => console.log(event.code, event.reason)
</script>
```

The code on each device answers:

```lua
network.assign_message_event(function(content)
    print(content)
    network.send_message("hello from Lua")
end)

while true do
    device.sleep(1)
end
```

{: .warning }
> A fleet key reaches every device in the fleet. Never put one in a page that other people can open. Ask for it when the page opens, as the [telemetry dashboard](/pages/superstack/examples/telemetry-dashboard) does.

Keep these in mind:

- **Connecting wakes no device.** A device sends when its code decides to. To start devices that wait, send them a message.
- **Nothing is stored for your application.** A message that a device sends while no application is connected is lost, and Lua receives `no application`.
- **Each application receives every message.** Up to 32 can connect to one fleet at once.
- **Speed.** In good signal, a device sends about 20 KB a second and receives about 15 KB a second. A slow device does not hold up the others.
- **Rate.** A fleet's WebSockets together send up to 100 messages at once, then 100 a second. Superstack holds any extra messages until their turn.
- **Credit.** Messages in both directions spend credit. A WebSocket with no messages costs nothing. See [What messages cost](/pages/superstack/credit#what-messages-cost).

Two examples use the WebSocket: the [telemetry dashboard](/pages/superstack/examples/telemetry-dashboard), a web page for a whole fleet, and [voice notes](/pages/superstack/examples/voice-notes), a program that records speech from a device.

---

## How a message reaches a device

When Superstack accepts a message, from a `POST` or a WebSocket, it takes one copy for each device the message names. A device paired with the fleet later does not receive it.

How soon a device receives it depends on when it last used the network:

- **In the last 8 seconds.** The message goes straight over. A device that keeps sending or receiving stays this fast.
- **Longer ago.** Superstack queues the message and wakes the device, which takes a few seconds. Superstack wakes at most 10 devices a second, so a message to an idle fleet of 100 takes 10 seconds or more to reach them all.
- **In [low power mode](/pages/superstack/lua#set-low-power-mode).** The message stays queued until the device's next check-in, up to 15 minutes later.

Each device receives its messages once, and in the order Superstack accepted them. Superstack removes a message from the queue when the device confirms that it received it. A message the device does not confirm stays queued, and Superstack tries again at the next check-in.

The device confirms a message even when nothing receives it in Lua:

- If the code is stopped, the device discards the message.
- If the code has not assigned a handler with `network.assign_message_event`, the device discards the message.
- If the code ends, stops or restarts before its handler runs, the device discards the message.

A device that restarts, such as after a power loss, before it confirms a message can receive that message again. Write a message that has the same effect when it arrives twice, such as `{"led":true}` rather than `toggle`.

The device has 8192 bytes of room for messages that Lua has not handled yet. Each message takes 6 bytes more than its length, or 21 bytes more when another device sent it. The device runs one handler at a time, so messages wait on the device while a handler, such as one that makes a web request, is still running. When the device has no room, later messages wait in Superstack, which sends them as soon as Lua has handled enough of the earlier ones. Waiting for room does not count as a failed delivery.

While the fleet has no [credit](/pages/superstack/credit), Superstack delivers no messages. Messages already queued wait until a top-up or until they expire.

Superstack discards a message without delivering it in these cases:

- The device has not confirmed it before `expires_in` runs out, or within 1 hour for a message from a WebSocket.
- The device has stopped answering partway through it three times.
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

Superstack refuses the whole message when any part of it fails, and sends it to no device. A `POST` gets the status below, with a plain-text sentence in the body that says what went wrong.

A WebSocket stays open when only that message is at fault, and your application receives `error`, a space, then the same sentence. When the cause stops every message, such as a fleet without credit, the WebSocket closes. Its code is 4000 plus the status, such as `4402`, and its reason is the same sentence. Connect again once you have fixed the cause.

Superstack checks the fleet key first, so a request without a valid fleet key gets `401 Unauthorized` whatever else is wrong. The exception is an address that has sent 20 invalid fleet keys. Superstack then refuses its requests with `429 Too Many Requests` before checking the key, and allows one more every 10 seconds.

| Status | Sentence | WebSocket | Cause |
| --- | --- | --- | --- |
| `400 Bad Request` | `enter the 15-digit IMEI of each device` | Stays open | An `imei` is not 15 digits |
| `400 Bad Request` | `device <imei> is not paired with this fleet` | Stays open | An `imei` names a device that is not paired with the fleet |
| `400 Bad Request` | `format is text or binary` | Closes, `4400` | The WebSocket's `format` has another value |
| `400 Bad Request` | `start each message with the devices it is for, then a space` | Stays open | A WebSocket message has no space, or nothing before it |
| `400 Bad Request` | `expires_in is a whole number of seconds from 30 to 1209600 (14 days)` | `POST` only | `expires_in` is out of range or not a whole number |
| `400 Bad Request` | `the server could not read the message` | `POST` only | The request body of a `POST` could not be read |
| `401 Unauthorized` | `send a fleet key with the request` | `POST` only | The `POST` has no fleet key |
| `401 Unauthorized` | `send a fleet key as the first message` | Closes, `4401` | The WebSocket received no message within 10 seconds of connecting |
| `401 Unauthorized` | `the fleet key is not valid, create a new one` | Closes, `4401` | The fleet key has been revoked, its fleet has been deleted, or it was never valid |
| `402 Payment Required` | `the fleet has no credit, top it up to send messages` | Closes, `4402` | The fleet has no [credit](/pages/superstack/credit). Top it up, then send the message again |
| `403 Forbidden` | `the fleet key belongs to another fleet` | Closes, `4403` | The fleet key is for another fleet than the one in the path |
| `404 Not Found` | `no such fleet` | Closes, `4404` | The fleet id in the path is not a whole number above 0 |
| `413 Content Too Large` | `the message can be at most 4096 bytes` | Stays open | The message is longer than 4096 bytes |
| `429 Too Many Requests` | `device <imei> already has 100 queued messages, try again after it receives some` | Stays open | A device the request names already has 100 messages queued |
| `429 Too Many Requests` | `the fleet already has 32 applications connected` | Closes, `4429` | Close one of the other WebSockets first |
| `429 Too Many Requests` | `too many requests, try again in <seconds>s` | `POST` only | The fleet sent more than 100 requests at once, or more than 20 a second, across all of its fleet keys. Wait the number of seconds in the `Retry-After` header, then send again. Only this refusal has a `Retry-After` header. It does not apply to messages on a WebSocket |
| `503 Service Unavailable` | `the server could not check the fleet key` | Closes, `4503` | Superstack could not reach its database. Try again |
| `503 Service Unavailable` | `the server could not queue the message` | Stays open | Superstack could not reach its database. Try again |

Superstack checks a connected WebSocket every 10 seconds, and closes it when the fleet key is revoked or the fleet runs out of credit. A WebSocket also closes with one of these codes:

| Code | Reason | Cause |
| --- | --- | --- |
| `1008` | `the application stopped answering` or `the application stopped reading` | The network failed, or your application froze |
| `1006` | None | The connection was lost, or Superstack restarted. Connect again |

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
