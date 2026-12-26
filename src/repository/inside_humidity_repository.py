from threading import Lock #så att mätningen inte skrivs över vid ogiltiga anrop eller krockar vid samtidiga requests

from src.models.inside_humidity_measurements import InsideHumidityMeasurements

class InMemoryInsideHumidityRepository:
    def __init__(self) -> None:
        self._lock = Lock()
        self._latest_measurement: InsideHumidityMeasurements | None = None

    def save(self, measurement: InsideHumidityMeasurements) -> None:
        with self._lock:
            self._latest_measurement = measurement

    def get_latest(self) -> InsideHumidityMeasurements | None:
        with self._lock:
            return self._latest_measurement