<div align="center">

# 🕰️ Desky

**A smart clock AI assistant for the ESP32**

Chat with an AI through Telegram and push messages straight onto your ESPTimeCast clock.

![Version](https://img.shields.io/badge/version-1.0-blue)
![Chip](https://img.shields.io/badge/chip-ESP32--C3-informational)
![Flash](https://img.shields.io/badge/flash-%E2%89%A5%204%20MB-lightgrey)
![Based on](https://img.shields.io/badge/based%20on-zclaw-orange)

[Requirements](#-requirements) •
[Quick start](#-quick-start) •
[Clock tool](#-clock-tool) •
[Build from source](#-build-from-source) •
[Credit](#-credit)

</div>

---

## ✨ Overview

Desky runs firmware based on [zclaw](https://github.com/tnm/zclaw). It calls an AI API, talks to you through a Telegram bot, and can push messages onto an ESPTimeCast clock.

## 📋 Requirements

| What | Details |
| --- | --- |
| **Board** | An ESP32 with enough flash for this image. Version 1.0 is built for the **ESP32-C3**. The flash map runs to 3 MB, so use a module with **at least 4 MB** of flash. |
| **AI API key** | From [OpenRouter](https://openrouter.ai) or another AI provider. Setup accepts `openrouter`, `openai`, or `anthropic`. |
| **Telegram** | A bot token from [@BotFather](https://t.me/BotFather) and your chat ID from [@userinfobot](https://t.me/userinfobot). |
| **Network** | A 2.4 GHz Wi-Fi network. |

## 📦 What is in this repo

| File | Purpose |
| --- | --- |
| `zclaw-timecast-c3.bin` | Prebuilt ESP32-C3 flash image (version 1.0) with the clock tool included |
| `esptimecast.patch` | Source patch against zclaw that adds the `display_message` tool |
| `setup_zclaw.py` | Writes Wi-Fi, AI, and Telegram settings onto the board |

## 🚀 Quick start

### 1. Flash the board

`zclaw-timecast-c3.bin` is a full ESP32-C3 image:

| Region | Offset |
| --- | --- |
| Bootloader | `0x0` |
| Partition table | `0x8000` |
| App (`ota_0` slot) | `0x20000` |

Flash the whole file at offset `0x0`:

```bash
pip install esptool
python -m esptool --chip esp32c3 --port COM5 write-flash 0x0 zclaw-timecast-c3.bin
```

> [!NOTE]
> On Linux or macOS, use the serial device instead of `COM5`, for example `/dev/ttyACM0` or `/dev/cu.usbmodem...`.

> [!WARNING]
> Flashing this image **wipes the settings partition**. Run the setup script afterward.

### 2. Configure Wi-Fi, AI, and Telegram

`setup_zclaw.py` asks for your settings and writes them to the NVS partition at `0x9000` (16 KB). Secrets stay in that prompt. They are not stored in the script.

```bash
pip install esptool esp-idf-nvs-partition-gen
python setup_zclaw.py COM5
```

The script asks for:

1. Wi-Fi name (2.4 GHz) and password
2. AI provider: `openrouter`, `openai`, or `anthropic`
3. API key
4. Model name (press Enter for the firmware default)
5. Telegram bot token
6. Your Telegram chat ID

When the script finishes, **unplug the board and plug it back in**.

## 🕒 Clock tool

`esptimecast.patch` adds a `display_message` tool. The assistant POSTs text to:

```
http://<host>/set_custom_message
```

on the clock.

**Host**

- The default host is `esptimecast.local`.
- You can pass another IP or hostname, or store it in zclaw memory under `u_clock_ip`.
- The host must be a bare IP or hostname.

**Messages**

- Short text scrolls on the clock.
- An empty message clears it.
- Messages are limited to **120 characters**.

**Commands the clock understands**

| Command | Effect |
| --- | --- |
| `[TIMER 5M]` | Start a timer (here, 5 minutes) |
| `[TIMER STOP]` | Stop the timer |
| `[ALARM SET 04:00]` | Set an alarm, with optional day digits `0-6` (`0` = Sunday) |
| `[ALARM DISABLE]` | Disable the alarm |
| `[ALARM STOP]` | Stop a ringing alarm |

## 🔧 Build from source

Apply `esptimecast.patch` to a [zclaw](https://github.com/tnm/zclaw) checkout, then build for ESP32-C3 with ESP-IDF the way zclaw documents. `zclaw-timecast-c3.bin` is that build, ready to flash.

## 🙏 Credit

Desky is based on [zclaw](https://github.com/tnm/zclaw) by tnm. The Desky change is the ESPTimeCast display tool in `esptimecast.patch`.
