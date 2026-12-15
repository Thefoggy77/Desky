import tempfile
import unittest
from pathlib import Path
from unittest import mock

import settings_backup


class SettingsBackupTests(unittest.TestCase):
    def test_backup_reads_the_expected_partition_without_overwriting(self):
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / "settings.nvs.bin"

            def read_partition(_port, *arguments):
                Path(arguments[-1]).write_bytes(b"\xff" * settings_backup.PARTITION_SIZE)

            with mock.patch.object(settings_backup, "run_esptool", side_effect=read_partition) as run:
                settings_backup.backup("COM5", destination)
                run.assert_called_once_with(
                    "COM5", "read_flash", "0x9000", "0x4000", str(destination)
                )
                with self.assertRaises(FileExistsError):
                    settings_backup.backup("COM5", destination)
                self.assertEqual(run.call_count, 1)

    def test_restore_requires_confirmation_and_valid_partition_size(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "settings.nvs.bin"
            source.write_bytes(b"\xff" * settings_backup.PARTITION_SIZE)

            with mock.patch("builtins.input", return_value="no"), \
                    mock.patch.object(settings_backup, "run_esptool") as run:
                settings_backup.restore("COM5", source)
                run.assert_not_called()

            with mock.patch("builtins.input", return_value="RESTORE"), \
                    mock.patch.object(settings_backup, "run_esptool") as run:
                settings_backup.restore("COM5", source)
                run.assert_called_once_with("COM5", "write_flash", "0x9000", str(source))

            source.write_bytes(b"short")
            with mock.patch("builtins.input") as prompt, \
                    mock.patch.object(settings_backup, "run_esptool") as run:
                with self.assertRaises(ValueError):
                    settings_backup.restore("COM5", source)
                prompt.assert_not_called()
                run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
