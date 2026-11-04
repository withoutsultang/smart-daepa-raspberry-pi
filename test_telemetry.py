from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from replay import replay
from telemetry import parse_serial, parse_soil


class TelemetryTest(unittest.TestCase):
    def test_standalone_serial_reading(self):
        self.assertEqual(parse_soil("토양 습도(%) : 39\r\n"), 39.0)
        with self.assertRaises(ValueError):
            parse_soil("토양 습도(%) : NaN")

    def test_rejects_truncated_combined_reading(self):
        with self.assertRaises(ValueError):
            parse_serial("jodo 260 ondo 22.0 51.0")

    def test_sample_replay_persists_readings_and_counts_only_below_40(self):
        with TemporaryDirectory() as directory:
            db = Path(directory) / "demo.sqlite3"
            self.assertEqual(replay(Path("samples/serial.txt"), db), (4, 2))
            connection = sqlite3.connect(db)
            try:
                self.assertEqual(connection.execute(
                    "SELECT soil_humidity FROM readings ORDER BY id"
                ).fetchall(), [(42.0,), (40.0,), (39.0,), (35.0,)])
            finally:
                connection.close()
