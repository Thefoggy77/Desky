"""Back up or restore Desky's raw 16-KiB NVS settings partition.

Usage:
  python settings_backup.py backup COM5 [backup-file]
  python settings_backup.py restore COM5 backup-file

Backups contain credentials and memories. Keep them private.
"""
import argparse
from datetime import datetime
from pathlib import Path
import subprocess
import sys

FLASH_ADDRESS = "0x9000"
PARTITION_SIZE = 0x4000


def run_esptool(port, *arguments):
    subprocess.run(
        [
            sys.executable,
            "-m",
            "esptool",
            "--chip",
            "esp32c3",
            "--port",
            port,
            *arguments,
        ],
        check=True,
    )


def backup(port, destination):
    if destination.exists():
        raise FileExistsError(f"Refusing to overwrite existing backup: {destination}")
    run_esptool(
        port,
        "read_flash",
        FLASH_ADDRESS,
        hex(PARTITION_SIZE),
        str(destination),
    )
    if destination.stat().st_size != PARTITION_SIZE:
        raise ValueError(
            f"Backup has {destination.stat().st_size} bytes; expected {PARTITION_SIZE}"
        )
    print(f"Settings backed up to {destination}. Protect this file like a password.")


def restore(port, source):
    if not source.is_file():
        raise FileNotFoundError(f"Backup not found: {source}")
    if source.stat().st_size != PARTITION_SIZE:
        raise ValueError(
            f"Backup has {source.stat().st_size} bytes; expected {PARTITION_SIZE}"
        )
    print("Restore replaces all current settings, including credentials, schedules and memories.")
    if input("Type RESTORE to continue: ").strip() != "RESTORE":
        print("Cancelled. The board was not changed.")
        return
    run_esptool(port, "write_flash", FLASH_ADDRESS, str(source))
    print("Settings restored. Unplug and replug the board.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="action", required=True)

    backup_parser = subparsers.add_parser("backup", help="read the current NVS partition")
    backup_parser.add_argument("port")
    backup_parser.add_argument(
        "file",
        nargs="?",
        type=Path,
        default=Path(f"desky-settings-{datetime.now():%Y%m%d-%H%M%S}.nvs.bin"),
    )

    restore_parser = subparsers.add_parser("restore", help="write a saved NVS partition")
    restore_parser.add_argument("port")
    restore_parser.add_argument("file", type=Path)

    args = parser.parse_args()
    if args.action == "backup":
        backup(args.port, args.file)
    else:
        restore(args.port, args.file)


if __name__ == "__main__":
    main()
