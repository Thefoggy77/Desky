<div align="center">

# 🕰️ Desky

**A smart clock AI assistant for the ESP32**

Chat with an AI through Telegram and push messages straight onto your ESPTimeCast clock.

<img src="assets/desky-clock-assistant.jpeg" alt="Illustration of Desky, a smiling clock assistant" width="320" />

![Version](https://img.shields.io/badge/version-1.4-blue)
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

Desky v1.4 is a source update based on [zclaw 2.13.0](https://github.com/tnm/zclaw). It adds traffic-aware Google Routes driving estimates alongside keyless current weather, web search, scheduled clock briefings, alarm-state reads, Telegram typing feedback, and a restricted HTTPS OTA updater.

## 📋 Requirements

| What | Details |
| --- | --- |
| **Board** | An ESP32 with enough flash for this image. Version 1.0 is built for the **ESP32-C3**. The flash map runs to 3 MB, so use a module with **at least 4 MB** of flash. |
| **AI API key** | From [OpenRouter](https://openrouter.ai) or another AI provider. Setup accepts `openrouter`, `openai`, or `anthropic`. |
| **Search API key** | Required for current web results and news briefings; weather uses Open-Meteo and does not need this key. |
| **Traffic ETA (optional)** | A Google Routes API key with Routes API enabled and billing configured. Calls may be billable; without a key, the bot returns a Google Maps directions link. |
| **Telegram** | A bot token from [@BotFather](https://t.me/BotFather) and your chat ID from [@userinfobot](https://t.me/userinfobot). |
| **Network** | A 2.4 GHz Wi-Fi network. |

## 📦 What is in this repo

| File | Purpose |
| --- | --- |
| `zclaw-timecast-c3.bin` | Existing prebuilt full-flash image (version 1.0); it does not contain the v1.3 features |
| `esptimecast.patch` | Source patch against zclaw 2.13.0 for the v1.3 firmware features |
| `setup_zclaw.py` | Writes Wi-Fi, AI, Telegram, search, Maps API, clock-host and timezone settings |
| `settings_backup.py` | Reads or restores the complete 16-KiB NVS settings partition |

> [!WARNING]
> The checked-in binary is still v1.0. Do not treat it as a v1.4 build. Use the separately built v1.4 files in the Desktop `desky\\1.4` folder.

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
> Flashing this full image overwrites the settings partition. Back it up first if you need to retain existing settings, schedules and memories. The checked-in image is v1.0, not v1.4.

### 2. Configure Wi-Fi, AI, and Telegram

`setup_zclaw.py` asks for your settings and writes them to the NVS partition at `0x9000` (16 KB). Passwords, API keys and the Telegram token are entered with hidden prompts; they are not stored in the script.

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
7. LangSearch API key (optional; hidden)
8. Google Routes API key (optional; hidden)
9. Clock IP or hostname (optional)
10. POSIX timezone (default `WAT-1`, Lagos)

The script asks for confirmation because it replaces the full NVS partition, including schedules and memories. When it finishes, **unplug the board and plug it back in**.

### Preserve settings across a cable flash

Back up the complete NVS partition before flashing:

```bash
python settings_backup.py backup COM5
```

Restore it after flashing with the generated file path:

```bash
python settings_backup.py restore COM5 desky-settings-YYYYMMDD-HHMMSS.nvs.bin
```

The restore command requires typing `RESTORE` and replaces the entire NVS partition, including credentials. Backups contain secrets; keep them private and restore them only to the same board. If you run `setup_zclaw.py` after restoring, its new NVS image will replace the restored schedules and memories again.

## 🕒 Clock tool

`esptimecast.patch` adds `display_message` and `read_clock` tools. The assistant POSTs text to:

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

`read_clock` requests `GET /get_alarm` and `GET /status` and reports enabled alarms, their days, and any active countdown timer. The clock must run firmware that implements both endpoints; older builds may only support sending messages.

### Current weather

Ask for conditions in a named place, for example:

> What's the current weather in Lagos, Nigeria?

The `weather` tool resolves the place with Open-Meteo geocoding and fetches current temperature, feels-like temperature, humidity, wind, precipitation, and conditions over HTTPS. It does not need a weather API key or the LangSearch key. Specify a city or location when asked; weather is not based on the board's physical location.

### Traffic-aware driving time

Ask a route question with both places, for example:

> How long will it take to drive from Ikeja to Victoria Island right now?

With a Google Routes API key, `traffic_route` requests a `TRAFFIC_AWARE` driving route and reports its estimated duration, the no-traffic baseline when available, and distance. It also includes a Google Maps directions link. Without a key, it returns the Maps link so the user can see live traffic and ETA in the Maps app instead of inventing an estimate.

Create a key in [Google Cloud Console](https://console.cloud.google.com/), enable the Routes API, and configure billing. Calls may be billable. Restrict the key to the Routes API and set a usage quota. Enter it as the optional Google Routes API key when running `setup_zclaw.py`; the key is stored in the device's NVS settings and is not sent to Telegram.

### Daily news briefing

After configuring a LangSearch key and timezone, ask the bot:

> Every day at 7:00, search the latest top news in Nigeria and electronics and show the first headline on the clock.

The scheduler uses the configured local timezone. The scheduled action runs `web_search` with one-day freshness and displays the first result's title. Use `cron_list` to confirm it was saved and `cron_delete` to remove it.

### Telegram and OTA

Telegram conversations show a `typing…` action while the agent makes an LLM request; replies are kept to one or two short sentences unless you ask for detail.

From Telegram, ask to **update to the latest Desky release** or **install/roll back to version 1.2**. The `ota_update` tool accepts only a release version (or `latest`) and constructs a fixed HTTPS URL under the official Desky GitHub repository; it never accepts arbitrary firmware URLs. `latest` checks GitHub's latest tag and refuses to install it if it is not newer than the running firmware; pass a specific version to request an intentional downgrade. Each selectable release must contain the app-only asset `zclaw-timecast-c3-ota.bin`, not the full-flash image. TLS certificate validation, ESP-IDF image verification, and boot rollback protection remain enabled. The currently published v1.1 release is older and contains no OTA firmware asset, so bot-driven OTA requires publishing the app-only image for each version first. An explicit downgrade changes only the app partition and preserves NVS settings; automatic boot rollback remains enabled if the new app fails its startup verification.

## 🔧 Build from source

Apply `esptimecast.patch` to an exact [zclaw 2.13.0](https://github.com/tnm/zclaw) checkout with `git apply --unidiff-zero /path/to/esptimecast.patch`, then build for ESP32-C3 with ESP-IDF the way zclaw documents. The v1.4 image builds with ESP-IDF 5.4.5. A full-flash image and an app-only OTA image are separate artifacts; the checked-in full-flash image remains the older v1.0 build.

For OTA, attach the app-only `build/zclaw.bin` to each Desky GitHub release using the exact asset name `zclaw-timecast-c3-ota.bin` (for example, tag `v1.4`). A requested version such as `1.2` maps to release tag `v1.2`; `latest` resolves the latest release tag and rejects older or equal versions. Do not upload or use a merged full-flash image for OTA.

## 🙏 Credit

Desky is based on [zclaw](https://github.com/tnm/zclaw) by tnm. The Desky clock, search, weather, traffic and OTA additions are in `esptimecast.patch`. Weather data is provided by [Open-Meteo](https://open-meteo.com/); traffic-aware route estimates use [Google Maps Platform Routes API](https://developers.google.com/maps/documentation/routes).
