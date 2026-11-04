import argparse
from dataclasses import astuple
from pathlib import Path
import sqlite3
from contextlib import closing

from telemetry import parse_serial


def replay(source, destination):
    readings = []
    with source.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            if line.strip():
                try:
                    readings.append(parse_serial(line))
                except ValueError as error:
                    raise ValueError(f"{source.name}:{line_number}: {error}") from error
    if not readings:
        raise ValueError("Sample contains no readings")

    with closing(sqlite3.connect(destination)) as db, db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS readings (
                id INTEGER PRIMARY KEY, light INTEGER NOT NULL,
                temperature_c REAL NOT NULL, air_humidity REAL NOT NULL,
                soil_humidity REAL NOT NULL
            )
        """)
        db.executemany(
            "INSERT INTO readings (light, temperature_c, air_humidity, soil_humidity) VALUES (?, ?, ?, ?)",
            [astuple(reading) for reading in readings],
        )
        return db.execute("""
            SELECT COUNT(*), SUM(CASE WHEN soil_humidity < 40 THEN 1 ELSE 0 END)
            FROM readings
        """).fetchone()


def main():
    parser = argparse.ArgumentParser(description="Replay sample Smart Daepa serial readings to SQLite")
    parser.add_argument("--input", type=Path, default=Path(__file__).parent / "samples" / "serial.txt")
    parser.add_argument("--db", type=Path, default=Path("demo.sqlite3"))
    args = parser.parse_args()
    try:
        total, dry = replay(args.input, args.db)
    except (OSError, ValueError, sqlite3.Error) as error:
        parser.exit(1, f"{error}\n")
    print(f"SQLite total: {total} readings; below 40%: {dry}")


if __name__ == "__main__":
    main()
