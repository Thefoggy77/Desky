"""Store Wi-Fi, AI and Telegram settings on the flashed C3.
Usage:  pip install esptool esp-idf-nvs-partition-gen
        python setup_zclaw.py COM5        (Linux/macOS: /dev/ttyACM0, /dev/cu.usbmodem...)
"""
import csv, os, subprocess, sys, tempfile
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
}
cfg["tg_chat_ids"] = cfg["tg_chat_id"]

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
                    "write-flash", "0x9000", out], check=True)
print("Done. Unplug and replug the board.")
