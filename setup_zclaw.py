"""Store Wi-Fi, AI, Telegram and Desky settings on the flashed C3.
Usage:  pip install esptool esp-idf-nvs-partition-gen
        python setup_zclaw.py COM5        (Linux/macOS: /dev/ttyACM0, /dev/cu.usbmodem...)
Back up the NVS partition with settings_backup.py before replacing it.
"""
import csv
import os
import subprocess
import sys
import tempfile
from getpass import getpass

if len(sys.argv) != 2:
    sys.exit(__doc__)

cfg = {
    "wifi_ssid": input("Wi-Fi name (2.4 GHz): "),
    "wifi_pass": getpass("Wi-Fi password: "),
    "llm_backend": input("AI provider (anthropic / openai / openrouter): ").strip().lower(),
    "api_key": getpass("API key: ").strip(),
    "llm_model": input("Model (Enter for default): ").strip(),
    "tg_token": getpass("Telegram bot token from @BotFather: ").strip(),
    "tg_chat_id": input("Your Telegram chat ID (from @userinfobot): ").strip(),
    "search_key": getpass("LangSearch API key (Enter to skip): ").strip(),
    "maps_api_key": getpass("Google Routes API key (Enter to skip): ").strip(),
    "u_clock_ip": input("Clock IP address, e.g. 192.168.1.50 (Enter to skip): ").strip(),
}
cfg["timezone"] = input("Timezone, POSIX style (Enter for WAT-1 = Lagos): ").strip() or "WAT-1"
cfg["tg_chat_ids"] = cfg["tg_chat_id"]

print(
    "\nThis replaces the entire 16-KiB settings partition, including saved "
    "schedules and memories. Back it up first with settings_backup.py if needed."
)
if input("Continue? [y/N]: ").strip().lower() not in ("y", "yes"):
    sys.exit("Cancelled. The board was not changed.")

with tempfile.TemporaryDirectory() as d:
    src, out = os.path.join(d, "nvs.csv"), os.path.join(d, "nvs.bin")
    with open(src, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["key", "type", "encoding", "value"])
        w.writerow(["zclaw", "namespace", "", ""])
        for k, v in cfg.items():
            if v:
                w.writerow([k, "data", "string", v])
    subprocess.run([sys.executable, "-m", "esp_idf_nvs_partition_gen", "generate", src, out, "0x4000"], check=True)
    subprocess.run([sys.executable, "-m", "esptool", "--chip", "esp32c3", "--port", sys.argv[1],
                    "write_flash", "0x9000", out], check=True)
print("Done. Unplug and replug the board.")
