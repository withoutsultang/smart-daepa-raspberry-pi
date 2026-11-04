from telemetry import parse_soil


def soil(port="/dev/ttyACM0"):
    import serial

    from database.function_savedata import savedata

    with serial.Serial(port, baudrate=9600, timeout=2) as device:
        while True:
            raw = device.readline()
            if not raw.endswith(b"\n"):
                continue
            try:
                humidity = parse_soil(raw.decode("utf-8"))
            except ValueError as error:
                print(f"Invalid soil reading: {error}")
                continue
            savedata("soil", "soil_humi", humidity)


if __name__ == "__main__":
    soil()
