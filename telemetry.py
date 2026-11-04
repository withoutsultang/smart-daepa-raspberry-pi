from dataclasses import dataclass
import math


@dataclass(frozen=True)
class Reading:
    light: int
    temperature_c: float
    air_humidity: float
    soil_humidity: float


def percent(value):
    number = float(value)
    if not 0 <= number <= 100:
        raise ValueError("Humidity must be between 0 and 100")
    return number


def parse_soil(line):
    label, separator, value = line.partition(":")
    if not separator or label.strip() != "토양 습도(%)":
        raise ValueError("Expected a standalone soil reading")
    return percent(value)


def parse_serial(line):
    parts = line.split()
    if len(parts) != 7 or [parts[i] for i in (0, 2, 5)] != ["jodo", "ondo", "soil_moisture"]:
        raise ValueError("Expected a complete jodo/ondo/soil_moisture frame")
    light = int(parts[1])
    temperature = float(parts[3])
    if not 0 <= light <= 1023 or not math.isfinite(temperature):
        raise ValueError("Invalid light or temperature reading")
    return Reading(light, temperature, percent(parts[4]), percent(parts[6]))
