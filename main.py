import urllib.request
import urllib.error
import json
import random
from typing import Protocol, runtime_checkable


@runtime_checkable
class TemperatureSensor(Protocol):
    def read_temperature(self) -> float: ...
    def get_sensor_id(self) -> str: ...


class WeatherAPISensor:
    def get_sensor_id(self) -> str:
        return "WAS26-Odesa"

    def read_temperature(self) -> float:
        url = "https://api.open-meteo.com/v1/forecast?latitude=46.48&longitude=30.73&current=temperature_2m"
        try:
            with urllib.request.urlopen(url, timeout=5) as response:
                data = json.loads(response.read())
                return data["current"]["temperature_2m"]
        except urllib.error.URLError as e:
            raise RuntimeError(f"Помилка мережі: {e}")
        except (KeyError, json.JSONDecodeError) as e:
            raise RuntimeError(f"Помилка парсингу відповіді: {e}")


class SimulatedSensor:
    def __init__(self, base: float, deviation: float):
        self.base = base
        self.deviation = deviation

    def get_sensor_id(self) -> str:
        return "SIM-001"

    def read_temperature(self) -> float:
        offset = random.uniform(-self.deviation, self.deviation)
        return round(self.base + offset, 1)


class FakeAlways25:
    def get_sensor_id(self) -> str:
        return "Fake-25"

    def read_temperature(self) -> float:
        return 25.0


class BrokenSensor:
    def get_sensor_id(self) -> str:
        return "BROKEN-999"

    def read_temperature(self) -> float:
        raise RuntimeError("Датчик зламаний!")


class RealDHT22:
    def get_sensor_id(self) -> str:
        return "DHT22-001"

    def read_temperature(self) -> float:
        return 22.5


def monitor_room(sensors: list) -> None:
    for sensor in sensors:
        sensor_id = sensor.get_sensor_id()
        try:
            temp = sensor.read_temperature()
            print(f"[{sensor_id}] Температура: {temp} °C")
        except Exception as e:
            print(f"[{sensor_id}] ПОМИЛКА: {e}")


sensors = [
    WeatherAPISensor(),
    SimulatedSensor(base=21.5, deviation=3.0),
    FakeAlways25(),
    BrokenSensor(),
]

monitor_room(sensors)

print()
print(isinstance(RealDHT22(), TemperatureSensor))
print(isinstance({"temp": 22}, TemperatureSensor))